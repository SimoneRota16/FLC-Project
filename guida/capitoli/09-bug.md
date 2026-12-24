# I due bug trovati in ASPIS {#bug}

::: {.breve}
- **Bug di EDDI**: dopo una chiamata a `printf`, EDDI scrive 8 byte dentro la
  stringa appena stampata. Se è una stringa costante, il programma va in
  crash. L'hanno trovato i **test**. L'abbiamo aggirato, e il bug report per gli
  autori è pronto.
- **Bug di RASM**: nei blocchi creati da EDDI, RASM non controllava la firma, la
  riscriveva. Nessun programma falliva. L'ha trovato la **fault injection**.
  L'abbiamo corretto con una riga.
- Insieme mostrano perché servono tutti e due i tipi di prova.
:::

## Il bug di EDDI: una copia che non andava fatta {#bug-eddi}

**Il sintomo.** Con EDDI, le nostre quattro applicazioni andavano in crash
senza nessun guasto. gdb mostrava ogni volta la stessa cosa: una scrittura di 8
byte (`mov %rcx,(%rax)`) subito dopo una `printf`, dentro la stringa appena
stampata.

**Ridurlo.** Il passo successivo è trovare il programma più piccolo che dà lo
stesso problema, il **riproduttore**. È
`aspis-integration/reproducers/string_literal.c`:

```c
static void show(const char *label) { printf("%s\n", label); }
int main(void) { show("hello"); return 0; }
```

Con `--eddi` stampa `hello` e poi va in crash.

**La causa.** Nella sezione [[eddi-aspis]] abbiamo visto che, dopo la chiamata
a una funzione esterna, EDDI ricopia il contenuto puntato dagli argomenti
dall'originale alla copia, perché la funzione potrebbe averlo cambiato. Lo fa
così (`fixFuncValsPassedByReference`, semplificato):

```cpp
Instruction *TmpLoad  = B.CreateLoad(Original->getType(), Original);  // leggi 8 byte
Instruction *TmpStore = B.CreateStore(TmpLoad, Copy);                 // scrivili nella copia
```

![A sinistra il caso per cui la copia è stata pensata; a destra il nostro.](figure/bug-eddi.svg)

Con una stringa letterale le due copie del puntatore contengono **lo stesso
indirizzo**: `"hello"` esiste una volta sola, in una zona di memoria di sola
lettura (`.rodata`). La scrittura finisce lì, e il sistema operativo uccide il
programma.

C'è poi un difetto più generale: si copiano sempre 8 byte, la dimensione di un
*puntatore*, qualunque sia la cosa puntata. Per un array di 100 byte sono troppo
pochi; per un `int`, che ne occupa 4, sono troppi: la copia sborda sulla
variabile accanto. Dopo `sscanf("12", "%d", &n)`, per esempio, EDDI ferma il
programma per un guasto che non c'è mai stato.

**Perché alcune `printf` funzionano?** `printf("SUCCESS\n")` riceve la stringa
come costante, e EDDI le costanti le salta. Il problema nasce quando la stringa
arriva da un'istruzione: un parametro (`label`) oppure una scelta
(`ok ? "OK" : "MISMATCH"`).

**Cosa abbiamo fatto.** Correggerlo bene vuol dire riscrivere quella funzione:
capire quanto è grande la cosa puntata, evitare la memoria di sola lettura. È
un intervento complesso nel cuore di EDDI. Abbiamo scelto due cose più
semplici:

1. **aggirarlo**: le applicazioni stampano solo stringhe scritte direttamente
   nella `printf`. Stesso output, e passano tutti i test;
2. **descriverlo**: `aspis-integration/bug_report.md` contiene il riproduttore,
   la causa e una possibile correzione, pronto da inviare agli autori.

Gli autori ci stanno già lavorando: nel ramo `fix-eddi` quella funzione è stata
riscritta, e lì il riproduttore e la prima versione delle nostre applicazioni
funzionano con tutte le 55 combinazioni.

## Il bug di RASM: un controllo che mancava {#bug-rasm}

**Il sintomo.** EDDI e RASM insieme dovrebbero proteggere almeno quanto RASM da
solo. Invece, sui salti invertiti:

| | SDC sui salti invertiti |
|---|---:|
| RASM da solo | 0,70% |
| EDDI + RASM | **9,70%** |

Aggiungere una protezione peggiorava il risultato. Non poteva essere un caso, e
nessun test se ne era accorto: tutti i programmi davano il risultato giusto.

**Trovarlo.** I risultati della campagna dicono, per ogni esperimento, quale
istruzione è stata colpita. Lo script `sdc_sites.py` prende gli esperimenti
finiti in SDC e mostra dove portavano i salti invertiti:

```text
$ python3 fault_injection/sdc_sites.py results/fault_injection/before_fix/raw.csv.gz \
      <cartella della campagna> huffman EDDI+RASM
huffman EDDI+RASM branch: 64 SDC at 16 instructions
    18 x  bdc3  fn_4_ret_dup         jne    bdca <fn_4_ret_dup+0x19a>
            not taken -> jmp    bfe7 <fn_4_ret_dup+0x3b7>
            taken     -> mov    DWORD PTR [rbp-0x4],0x4d8
    ...
```

`mov DWORD PTR [rbp-0x4],0x4d8` scrive una **costante** nella variabile della
firma. Cioè il programma, arrivando nel blocco, non *controlla* la firma: la
**reimposta**. Era così per tutte le 194 SDC.

**La causa.** In `RASM.cpp`, all'ingresso di ogni blocco, c'era questa scelta:

```cpp
if (isa<LandingPadInst>(BB.getFirstNonPHI()) ||
    BB.getName().contains_insensitive("verification")) {
  // reimposta la firma, senza controllarla
} else {
  // crea il blocco RASM_Verification_BB, che la controlla
}
```

L'eccezione era stata messa apposta per i blocchi **`VerificationBB`** di EDDI:
il commit che l'ha aggiunta, nell'aprile 2025, si intitola *"removed checks for
EDDI verification BBs"*. Il motivo non è scritto; probabilmente si voleva
risparmiare qualche controllo. E l'idea sembra ragionevole: in un blocco di EDDI
si entra sempre da un blocco del programma, che RASM controlla già.

Però fra EDDI e RASM passa `simplifycfg`, che **fonde** i blocchi di EDDI con
quelli del programma (sezione [[rasm-aspis]]). Dopo la fusione si chiamano
`VerificationBB` anche i blocchi a cui portano i bivi del programma: in `clamp`,
tutti e due i rami. Proprio dove il controllo serve, non c'era.

![Lo stesso salto invertito prima e dopo la correzione, nella funzione `clamp` della sezione [[rasm-aspis]].](figure/bug-rasm.svg)

Un salto sbagliato arrivava quindi in un blocco che, per prima cosa, scriveva
nella firma il valore giusto. L'errore veniva **cancellato** prima che
qualcuno potesse controllarlo. È l'esperimento 10 del laboratorio.

**La correzione** è una riga:

```cpp
    BB.getName().starts_with("RASM_")        // non più i blocchi di EDDI
```

Adesso i `VerificationBB` vengono controllati come tutti gli altri blocchi. Lo
stesso errore c'era in `RACFED.cpp`, e la patch corregge anche quello.

**La verifica.** Abbiamo fatto gli stessi 4000 esperimenti su EDDI+RASM
compilato senza e con la correzione. Le SDC sui salti invertiti passano da 194
a **0**, su 2000. E i test che ASPIS aveva già danno gli stessi risultati di
prima. Il prezzo sono i controlli in più: EDDI+RASM esegue 5,95 volte le
istruzioni della baseline, invece di 5,25 (+13%).

::: {.approfondire}
**Una domanda che potrebbero farvi.** Che cosa resta escluso dal controllo? I
*landing pad*, cioè i blocchi in cui si arriva quando il C++ lancia
un'eccezione (nei nostri programmi in C non ce ne sono), e i blocchi il cui
nome comincia con `RASM_`. Questa seconda parte in pratica non serve: RASM
prepara l'elenco dei blocchi prima di crearne di nuovi, quindi non visita mai i
suoi. L'abbiamo provato: togliendola, il codice prodotto è lo stesso per tutti i
51 programmi di prova che si compilano.
:::

## Cosa si impara dai due bug

| | Bug di EDDI | Bug di RASM |
|---|---|---|
| Come si manifesta | il programma va in crash | la protezione non protegge, in silenzio |
| Chi l'ha trovato | i test di compatibilità | la fault injection |
| Cosa abbiamo fatto | aggirato; bug report pronto | corretto (una riga) |

I test rispondono alla domanda "il programma funziona ancora?", la fault
injection a "il programma è davvero protetto?". Un programma può superare tutti
i test e non essere protetto: il bug di RASM era proprio questo.

::: {.approfondire}
**Il metodo, in cinque passi.** (1) *Riprodurre* il problema, sempre allo stesso
modo. (2) *Localizzarlo*: gdb per un crash, i risultati della campagna per una
SDC. (3) *Ridurlo* al programma più piccolo che lo mostra. (4) *Leggere* il
codice del pass che ha prodotto quel punto. (5) *Decidere*: correggere e
controllare di non rompere altro, oppure segnalare.
:::

::: {.domande}
1. Perché `printf("SUCCESS\n")` non fa andare in crash EDDI e
   `printf("%s\n", ok ? "SUCCESS" : "FAIL")` sì?
2. Perché nessuno dei test di ASPIS poteva trovare il bug di RASM?
3. Che cosa ci ha fatto sospettare che ci fosse un bug in RASM?
4. L'eccezione per i blocchi di EDDI era stata messa apposta. Perché allora era
   un errore?
:::
