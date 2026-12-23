# Compilatori e LLVM: il minimo indispensabile {#llvm}

::: {.breve}
- Un compilatore ha tre parti: il *front-end* capisce il C, il *middle-end*
  trasforma il programma, il *back-end* scrive le istruzioni del processore.
- In mezzo il programma è scritto in un linguaggio intermedio, l'**IR**.
  ASPIS è un insieme di trasformazioni dell'IR (i **pass**).
- Un programma in IR è fatto di **basic block**, sequenze di istruzioni senza
  salti in mezzo. I blocchi e i salti fra loro formano il **grafo di
  controllo del flusso** (CFG).
- I guasti, invece, si provocano nel programma già compilato: serve saper
  riconoscere poche istruzioni x86-64.
:::

## Cosa fa un compilatore

Un compilatore traduce un programma da un linguaggio sorgente (per noi il C)
in istruzioni del processore. Lo fa in tre grandi passi.

![Le tre parti di un compilatore e i programmi di LLVM che le svolgono.](figure/compilatore.svg)

1. Il **front-end** legge il sorgente. L'*analisi lessicale* spezza il testo
   in parole (*token*): qui servono espressioni regolari e automi. L'*analisi
   sintattica* raggruppa i token in un albero secondo una grammatica.
   L'*analisi semantica* controlla tipi e dichiarazioni. È la parte più
   vicina ai linguaggi formali del corso.
2. Il **middle-end** lavora su una versione del programma scritta in un
   linguaggio intermedio, più semplice del C e indipendente dal processore:
   l'**IR** (*intermediate representation*). Qui si fanno le ottimizzazioni.
3. Il **back-end** traduce l'IR nelle istruzioni di un processore preciso (per
   noi x86-64) e decide quali valori tenere nei registri.

Il vantaggio dell'IR è che una trasformazione si scrive una volta sola e vale
per ogni linguaggio e ogni processore. **ASPIS sta nel middle-end**: prende un
programma in IR e restituisce lo stesso programma, in IR, con le protezioni.
Non tocca né la lettura del C né la generazione del codice x86.

## LLVM

LLVM è una raccolta di programmi e librerie per costruire compilatori, usata
fra gli altri da Clang, Rust e Swift. Quelli che ci servono:

| Programma | Cosa fa |
|---|---|
| `clang` | compila il C: può fermarsi all'IR (con `-S -emit-llvm`) oppure arrivare all'eseguibile |
| `llvm-link` | unisce più file IR in uno solo |
| `opt` | applica dei pass a un file IR e scrive l'IR trasformato |

I file IR leggibili finiscono in `.ll`. Il progetto usa **LLVM 21.1.8**, la
versione che ASPIS richiede.

## L'IR su un esempio {#ir}

Ci accompagnerà per tutta la guida un programma minuscolo,
`guida/laboratorio/somma.c`, che somma gli elementi di un array:

```c
int dati[8] = {3, 1, 4, 1, 5, 9, 2, 6};

int main(void) {
    int s = 0;
    for (int i = 0; i < 8; i++)
        s += dati[i];
    printf("somma = %d\n", s);
    return 0;
}
```

Con `clang -S -emit-llvm -O0 -fno-discard-value-names somma.c` si ottiene l'IR
riportato qui sotto (senza alcuni attributi e senza la cella per il valore di
ritorno). A prima vista sembra lungo, ma le regole sono poche:

- ogni riga è **una istruzione molto semplice**: leggi, scrivi, somma,
  confronta, salta;
- i nomi con `%` sono valori locali, quelli con `@` sono globali (variabili e
  funzioni);
- ogni `%nome` riceve un valore **una volta sola**. Si chiama forma **SSA**
  (*static single assignment*). Le variabili del C che cambiano, come `s` e
  `i`, non sono valori SSA ma celle di memoria: `alloca` le crea, `load` le
  legge, `store` le scrive;
- ogni operazione dice il tipo su cui lavora: `i32` è un intero di 32 bit,
  `i1` un booleano, `float` e `double` i numeri con la virgola, `ptr` un
  puntatore.

`-O0` significa "senza ottimizzazioni": ogni variabile sta in memoria e viene
riletta ogni volta. È lento, ma ASPIS lavora così apposta (sezione
[[pipeline]]).

```llvm
@dati = global [8 x i32] [i32 3, i32 1, i32 4, i32 1, i32 5, i32 9, i32 2, i32 6]

define i32 @main() {
entry:
  %s = alloca i32                     ; una cella di memoria sullo stack per s
  %i = alloca i32                     ; e una per i
  store i32 0, ptr %s                 ; s = 0
  store i32 0, ptr %i                 ; i = 0
  br label %for.cond                  ; vai a for.cond

for.cond:
  %0 = load i32, ptr %i               ; leggi i
  %cmp = icmp slt i32 %0, 8           ; i < 8 ?  (slt = signed less than)
  br i1 %cmp, label %for.body, label %for.end      ; il bivio

for.body:
  %1 = load i32, ptr %i
  %idxprom = sext i32 %1 to i64       ; i, allargato a 64 bit
  %arrayidx = getelementptr inbounds [8 x i32], ptr @dati, i64 0, i64 %idxprom
  %2 = load i32, ptr %arrayidx        ; leggi dati[i]
  %3 = load i32, ptr %s
  %add = add nsw i32 %3, %2           ; s + dati[i]
  store i32 %add, ptr %s              ; s = ...
  br label %for.inc

for.inc:
  %4 = load i32, ptr %i
  %inc = add nsw i32 %4, 1
  store i32 %inc, ptr %i              ; i = i + 1
  br label %for.cond

for.end:
  %5 = load i32, ptr %s
  %call = call i32 (ptr, ...) @printf(ptr @.str, i32 %5)
  ret i32 0
}
```

Le istruzioni da riconoscere:

| Istruzione | Significato |
|---|---|
| `alloca T` | riserva sullo stack una cella di tipo `T` e ne dà l'indirizzo |
| `load T, ptr p` | legge un `T` all'indirizzo `p` |
| `store T v, ptr p` | scrive `v` all'indirizzo `p` |
| `getelementptr` | calcola un indirizzo (l'elemento di un array, il campo di una struct), senza leggere la memoria |
| `add`, `sub`, `mul`, `xor`, `fadd`, `fmul`... | aritmetica; quelle con `f` sono per i numeri con la virgola |
| `icmp`, `fcmp` | un confronto: danno un `i1`, vero o falso |
| `br i1 c, label A, label B` | **salto condizionale**: va in `A` se `c` è vero, altrimenti in `B` |
| `br label A` | salto incondizionato |
| `select i1 c, T x, T y` | `c ? x : y`, **senza saltare** |
| `call`, `ret` | chiamata di funzione e ritorno |

Tenete a mente la differenza fra `br` e `select`: tornerà due volte, nel
funzionamento di RASM e nella spiegazione dei suoi 14 errori.

## Blocchi e grafo di controllo del flusso {#cfg}

Un **basic block** (blocco di base) è una sequenza di istruzioni che si esegue
sempre tutta, dalla prima all'ultima: si entra solo dall'inizio e si esce solo
dalla fine. L'ultima istruzione (`br`, `ret`...) dice dove si va dopo.

I blocchi, uniti da una freccia per ogni salto possibile, formano il **grafo
di controllo del flusso** (CFG, *control-flow graph*).

![Il CFG di `somma.c`: cinque blocchi e, in fondo a `for.cond`, l'unico bivio.](figure/cfg.svg)

Un'esecuzione senza guasti cammina sempre lungo le frecce. Due domande
torneranno in tutta la guida:

- il programma sta seguendo **una freccia che esiste**?
- sta seguendo **la freccia giusta**, quella decisa dalla condizione?

CFCSS controlla solo la prima cosa, RASM anche la seconda.

## I pass

Un **pass** è un pezzo di codice che analizza o trasforma l'IR. Si applica con
`opt`. Per esempio `lower-switch` trasforma ogni `switch` in una catena di
bivi, e `simplifycfg` toglie i blocchi inutili:

```bash
opt -S --passes="lower-switch" in.ll -o out.ll
```

Un pass può anche stare fuori da LLVM, in una libreria caricata al momento (un
*plugin*). Le protezioni di ASPIS sono fatte così:

```bash
opt -S -load-pass-plugin=build/passes/libEDDI.so --passes="eddi-verify" in.ll -o out.ll
```

I pass di ASPIS sono scritti in C++ con le classi di LLVM: `Module` (tutto il
programma), `Function`, `BasicBlock`, `Instruction`, e `IRBuilder` per creare
istruzioni nuove. Non dovete saper scrivere un pass; dovete sapere cosa fanno
quelli di ASPIS.

## Quanto basta di x86-64 {#x86}

I guasti si provocano nel programma già compilato, quindi serve riconoscere
qualche istruzione del processore.

- I **registri** sono le celle di memoria più veloci, dentro il processore.
  Quelli generali sono 16, da 64 bit: `rax`, `rbx`, `rcx`, `rdx`, `rsi`,
  `rdi`, `rbp`, `rsp` e da `r8` a `r15`. `eax` è la metà bassa di `rax`, e
  così via.
- **`rsp`** punta alla cima dello stack e **`rbp`** alla zona della funzione
  corrente. A `-O0` ogni variabile si raggiunge attraverso `rbp`: `i` è "la
  cella a `rbp` meno 12". Se `rbp` si rovina, il programma non trova più
  nessuna delle sue variabili.
- **`rip`** contiene l'indirizzo della prossima istruzione. gdb lo chiama
  anche `$pc`.
- I **flag** sono bit che ricordano com'è andato l'ultimo confronto. I **salti
  condizionali** (`je`, `jne`, `jl`, `jge`...) li guardano per decidere se
  saltare o proseguire con l'istruzione dopo.
- I primi sei argomenti di una chiamata (interi e puntatori) viaggiano nei
  registri, in quest'ordine: `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`.

Ecco il ciclo di `somma.c`, come lo mostra gdb:

```text
<+29>:  cmpl   $0x8,-0xc(%rbp)       confronta i con 8
<+33>:  jge    <main+73>             se i >= 8 esci dal ciclo
<+39>:  movslq -0xc(%rbp),%rcx       rcx = i
<+43>:  lea    0x2eae(%rip),%rax     rax = indirizzo di dati
<+50>:  mov    (%rax,%rcx,4),%eax    eax = dati[i]
<+53>:  add    -0x8(%rbp),%eax       eax = eax + s
<+56>:  mov    %eax,-0x8(%rbp)       s = eax
<+59>:  mov    -0xc(%rbp),%eax       eax = i
<+62>:  add    $0x1,%eax             eax = eax + 1
<+65>:  mov    %eax,-0xc(%rbp)       i = eax
<+68>:  jmp    <main+29>             di nuovo al confronto
```

Come si legge: `-0xc(%rbp)` è la memoria all'indirizzo `rbp - 12`; `$0x8` è il
numero 8; `mov A,B` copia **da A a B** (prima la sorgente, poi la
destinazione). `<+33>` è la distanza in byte dall'inizio di `main`: la useremo
per dire a gdb dove fermarsi.

::: {.attenzione}
Ci sono due modi di scrivere l'assembly x86. gdb e `objdump` usano il primo
(*AT&T*), dove la destinazione è a destra: `mov %eax,-0x8(%rbp)`. Il secondo
(*Intel*) la mette a sinistra: `mov DWORD PTR [rbp-0x8],eax`. È la stessa
istruzione. Li incontrerete entrambi: nei messaggi di gdb il primo, nelle
stampe di `sdc_sites.py` il secondo.
:::

Due guasti su questo codice, che faremo davvero nel capitolo [[lab]]: cambiare
un bit di `eax` subito prima di `<+56>` fa salvare una somma sbagliata; far
andare `jge` dalla parte sbagliata fa uscire dal ciclo prima del tempo.

::: {.approfondire}
**I puntatori opachi.** Nelle versioni recenti di LLVM il tipo `ptr` non dice
a cosa punta. È un problema per ASPIS, che a volte deve confrontare i valori
*puntati* e quindi deve sapere di che tipo sono. Per questo usa una libreria,
TypeDeductionAnalysis (TDA), che ricostruisce il tipo guardando come il
puntatore viene usato.
:::

::: {.domande}
1. In quale delle tre parti del compilatore lavora ASPIS, e che vantaggio c'è
   a lavorare lì?
2. Quanti blocchi ha `somma.c`, e in quale c'è un salto condizionale?
3. Che differenza c'è fra `br i1 %c, label %A, label %B` e `select i1 %c, ...`?
4. In `mov %eax,-0x8(%rbp)`, chi viene letto e chi viene scritto?
:::
