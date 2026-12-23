# Parte II. Il lavoro fatto {.parte .unnumbered}

# ASPIS in pratica {#aspis}

::: {.breve}
- `aspis.sh` è uno script che trasforma un programma C in un eseguibile
  protetto: chiama `clang`, poi una serie di pass con `opt`, poi di nuovo
  `clang`.
- Prima viene protetto il flusso dei dati (EDDI), poi il flusso di controllo
  (CFCSS o RASM). L'ordine conta.
- EDDI crea dei blocchi chiamati **`VerificationBB`**, uno per ogni controllo.
  Ricordatevi questo nome: è la chiave del bug di RASM.
:::

## Cos'è e com'è fatto

ASPIS (*Automatic Software-based Protection and Integrity Suite*) è sviluppato
dal gruppo HEAPLab del Politecnico, quello dei vostri supervisori. L'articolo
di riferimento è di Baroffio, Reghenzani e Fornaciari (ACM TODAES, 2024) e il
codice è su GitHub in `HEAPLab/ASPIS`. Noi abbiamo lavorato sulla versione
`b66a090`, l'ultima del branch principale.

| Percorso in ASPIS | Contenuto |
|---|---|
| `aspis.sh` | lo script che compila e protegge un programma |
| `passes/EDDI.cpp` | EDDI e le sue varianti: circa 2400 righe di C++ |
| `passes/CFCSS.cpp`, `RASM.cpp`, `RACFED.cpp` | le tecniche con le firme |
| `passes/FuncRetToRef.cpp`, `DuplicateGlobals.cpp` | due pass di supporto a EDDI |
| `testing/` | il sistema di test (capitolo [[test]]) |

## Usarlo

```bash
./aspis.sh --llvm-bin <llvm>/bin --eddi --rasm programma.c -o programma
```

Si sceglie una tecnica per i dati e una per il flusso:

| | Opzioni | Se non si scrive niente |
|---|---|---|
| dati | `--eddi`, `--seddi`, `--fdsc`, `--reddi`, `--no-dup` (nessuna) | EDDI |
| flusso | `--cfcss`, `--rasm`, `--inter-rasm`, `--racfed`, `--no-cfc` (nessuna) | CFCSS |

Con `--no-cleanup` lo script non cancella i file intermedi: in `out.ll` resta
l'IR finale, il file da guardare quando qualcosa non va.

Il programma da proteggere deve contenere due funzioni, che ASPIS chiama quando
un controllo fallisce. Le nostre sono queste:

```c
void DataCorruption_Handler(void) {     /* le due copie dei dati sono diverse */
    fprintf(stderr, "FAULT_DETECTED: DataCorruption\n");
    exit(2);
}
void SigMismatch_Handler(void) {        /* la firma non torna */
    fprintf(stderr, "FAULT_DETECTED: SigMismatch\n");
    exit(3);
}
```

In un sistema vero, al posto di `exit`, ci sarebbe la reazione al guasto:
ripetere il calcolo, riavviare, passare a uno stato sicuro.

## La catena di trasformazioni {#pipeline}

![I passi eseguiti da `aspis.sh`, nell'ordine.](figure/pipeline.svg)

1. `clang -O0` traduce ogni sorgente in IR, senza ottimizzazioni.
2. `llvm-link` unisce tutto in un solo modulo.
3. `strip` toglie i simboli (per questo le funzioni `static` perdono il nome),
   `lower-switch` trasforma gli `switch` in bivi.
4. `func-ret-to-ref` prepara le funzioni che restituiscono un valore (sezione
   [[funcret]]).
5. `eddi-verify` duplica dati e istruzioni e inserisce i controlli.
6. `simplifycfg`, un pass standard di LLVM, fonde i blocchi che si seguono
   sempre uno dopo l'altro.
7. `cfcss-verify`, `rasm-verify` o `racfed-verify` aggiunge le firme.
8. `duplicate-globals` tiene coerenti le variabili globali duplicate.
9. `clang` traduce l'IR finale in un eseguibile.

Con `--no-dup` si saltano i passi 4, 5 e 8; con `--no-cfc` il passo 7. Il
programma **baseline**, il nostro termine di paragone, si ottiene con
`--no-dup --no-cfc`: stessi passi, nessuna protezione.

Tre cose da ricordare:

- **niente ottimizzazioni dopo EDDI**. Un ottimizzatore vedrebbe che le due
  copie calcolano la stessa cosa e ne cancellerebbe una, e con lei la
  protezione. L'unica eccezione è `simplifycfg`, che semplifica blocchi e
  salti ma non va a cercare i conti ripetuti. Il prezzo è un codice lento: a
  `-O0` ogni variabile passa dalla memoria;
- **RASM viene dopo EDDI**, quindi mette una firma anche ai blocchi creati da
  EDDI;
- **quello che fa il back-end** (passo 9) arriva dopo tutte le protezioni, e
  nessuno lo controlla. Nei risultati lo vedremo succedere davvero.

## FuncRetToRef: restituire due risultati {#funcret}

Una funzione duplicata dovrebbe restituire due valori, uno per copia, ma in C
si restituisce un valore solo. `FuncRetToRef` risolve il problema prima di
EDDI: trasforma ogni funzione `int f(int x)` in
`void f_ret(int x, int *ret)`, che scrive il risultato attraverso un
puntatore. EDDI poi duplica anche il puntatore, e i due risultati finiscono in
due posti diversi.

## Cosa fa EDDI al codice {#eddi-aspis}

Per ogni funzione `f`, EDDI crea `f_dup`, che riceve **ogni parametro due
volte** ed esegue ogni istruzione due volte. Fa eccezione `main`, che deve
restare unica perché la chiama il sistema: viene protetta sul posto. Ogni
variabile globale `g` ottiene una copia `g_dup`.

Prima di ogni store, di ogni salto condizionale e di ogni chiamata EDDI
aggiunge un controllo: chiude il blocco in quel punto e crea un blocco nuovo,
**`VerificationBB`**, che confronta le due copie. Se sono uguali si prosegue,
altrimenti si va in **`ErrBB`**, che chiama `DataCorruption_Handler`.

![Il controllo di EDDI prima di una store, dopo che `simplifycfg` ha unito i blocchi.](figure/blocco.svg)

Ecco l'esempio usato nel report: `int scale(int v) { return v * g; }`, dove `g`
è una variabile globale, compilato con `--eddi`.
Leggetelo cercando: il nome (`scale` è diventata `scale_ret` per FuncRetToRef e
poi `scale_ret_dup` per EDDI), i quattro parametri (`v` e il puntatore di
ritorno, due volte ciascuno), la moltiplicazione doppia, il confronto, il
blocco d'errore.

```llvm
define void @scale_ret_dup(i32 %0, ptr %1, i32 %2, ptr %3) {
VerificationBB:
  %4 = alloca i32                       ; la cella di v
  %5 = alloca i32                       ; la cella della copia di v
  store i32 %2, ptr %4
  store i32 %0, ptr %5
  %6 = load i32, ptr %4
  %7 = load i32, ptr %5
  %8 = load i32, ptr @g
  %9 = load i32, ptr @g_dup             ; la copia della globale
  %10 = mul nsw i32 %6, %8              ; il conto...
  %11 = mul nsw i32 %7, %9              ; ...e di nuovo, sulle copie
  %12 = icmp eq i32 %10, %11            ; sono uguali?
  br i1 %12, label %13, label %ErrBB
13:
  store volatile i32 %10, ptr %3        ; "restituisce" le due copie
  store volatile i32 %11, ptr %1
  ret void
ErrBB:
  call void @DataCorruption_Handler()
  unreachable
}
```

**Le funzioni esterne.** `printf` o `sin` stanno nella libreria C, che ASPIS
non compila: non esiste una `printf_dup`. EDDI controlla gli argomenti e la
chiama una volta sola. Ma una funzione esterna può *scrivere* attraverso i
puntatori che riceve (pensate a `scanf`), e aggiornerebbe solo l'originale.
Perciò dopo la chiamata EDDI **ricopia** il contenuto puntato dall'originale
alla copia. La funzione che lo fa si chiama `fixFuncValsPassedByReference`, e
ha un bug: è quello della sezione [[bug-eddi]].

::: {.approfondire}
**I puntatori.** Le due copie di un puntatore possono essere diverse senza che
ci sia un errore: se `p` punta a `x`, la copia di `p` punta a `x_dup`. Quindi
EDDI non confronta gli indirizzi, ma i valori puntati. Per farlo deve sapere di
che tipo sono, e nelle versioni recenti di LLVM il tipo `ptr` non lo dice: ASPIS
lo ricostruisce con una libreria, TypeDeductionAnalysis (TDA).

**Prima di una store** EDDI confronta il valore da scrivere, non l'indirizzo.
**Prima di un `ret`** non c'è un controllo, ma di solito non serve: dopo
FuncRetToRef le funzioni (tranne `main`) non restituiscono più niente, e il
risultato esce con una store, che è controllata.

**Le annotazioni.** Scrivendo `__attribute__((annotate("exclude")))` davanti a
una funzione si dice ad ASPIS di non proteggerla; con `to_harden` si sceglie
cosa protegge REDDI. Noi non le usiamo: proteggiamo tutto.

**Quanti controlli.** Alla fine EDDI stampa `Comparison Counter: N`, il numero
di confronti inseriti. Nelle nostre quattro applicazioni sono 1283 in tutto.
:::

## Come si riconosce RASM nel codice {#rasm-aspis}

RASM tiene la firma in una variabile sullo stack, letta e scritta con accessi
`volatile` (così il compilatore non li elimina). Davanti a ogni blocco mette un
blocco nuovo, **`RASM_Verification_BB`**, che aggiorna e controlla la firma.

Questa è `void clamp(int v) { if (v > 10) g = 10; else g = v; }` compilata con
`--eddi --rasm`:

```llvm
14:
  %15 = select i1 %8, i32 -3, i32 -5          ; correttivo scelto con la condizione
  %16 = load volatile i32, ptr %2             ; S
  %17 = sub i32 %16, %15
  store volatile i32 %17, ptr %2              ; S = S - (c ? -3 : -5)
  br i1 %8, label %RASM_Verification_BB2, label %RASM_Verification_BB3

RASM_Verification_BB2:                        ; ingresso del ramo "vero"
  %18 = load volatile i32, ptr %2
  %19 = sub i32 %18, 1                        ; S = S - sub
  store volatile i32 %19, ptr %2
  %20 = icmp eq i32 %19, 24                   ; S == firma del blocco?
  br i1 %20, label %VerificationBB2, label %ErrBB1

VerificationBB2:                              ; blocco di EDDI, fuso con il programma
  store i32 10, ptr @g
  store i32 10, ptr @g_dup
  ...
```

È lo stesso schema della sezione [[rasm]]: `%8` è la condizione, e viene usata
due volte, prima dalla `select` e poi dal `br`. Il salto arriva prima al
controllo di RASM e solo dopo a `VerificationBB2`.

Guardate che cosa c'è dentro `VerificationBB2`: non un confronto di EDDI, ma
`g = 10`, cioè il programma. È l'effetto di `simplifycfg`: il blocco di EDDI
non aveva niente da confrontare (10 è una costante) ed è stato fuso con quello
del programma, che ne ha preso il nome. Tenetelo a mente: è la chiave del bug
di RASM (sezione [[bug-rasm]]).

::: {.domande}
1. Perché dopo EDDI non si può ottimizzare il programma con `-O2`?
2. Come si ottiene il programma *baseline*, e perché non basta compilare con
   `clang`?
3. Chi crea i blocchi `VerificationBB` e chi i blocchi `RASM_Verification_BB`?
4. Che cosa deve fare EDDI dopo una chiamata a `scanf`, e perché?
:::
