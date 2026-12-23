# Il laboratorio: provate con le vostre mani {#lab}

::: {.breve}
- In un'ora, con tre programmi che si installano con un comando, rifate in
  piccolo tutto il progetto: guasti, EDDI, CFCSS, RASM e i due bug.
- **Non serve ASPIS**: le protezioni qui sono scritte a mano in C, poche righe
  ciascuna, così si vede tutto.
- Sono 11 esperimenti. Fatene almeno quattro: il 2, il 5, il 6 e il 9.
:::

## Cosa serve

Un Linux su processore Intel o AMD (x86-64). Su Windows va bene WSL2. Un Mac con
chip Apple ha un processore diverso: vi serve un altro computer o una macchina
in rete, per esempio un GitHub Codespace aperto sul vostro repository (non
l'abbiamo provato, ma è un normale Linux x86-64).

```bash
sudo apt install clang gdb valgrind
cd guida/laboratorio
clang -O0 -o somma somma.c
./somma
```

Deve stampare `somma = 31` (3+1+4+1+5+9+2+6).

## Guardare dentro il programma {#lab-dentro}

Aprite il programma con il debugger e chiedetegli le istruzioni di `main`:

```bash
gdb ./somma
```

```text
(gdb) disassemble main
```

Troverete il codice commentato nella sezione [[x86]]. Due istruzioni ci
interessano:

- `<+56>: mov %eax,-0x8(%rbp)`, che salva in `s` la somma appena calcolata;
- `<+33>: jge ...`, il salto che decide se uscire dal ciclo.

::: {.attenzione}
I numeri `+56` e `+33` sono quelli di clang 18. Con un'altra versione possono
cambiare: cercate le stesse istruzioni e usate i vostri numeri. Oppure fate
fare tutto allo script `esperimenti.py`: trova da solo le istruzioni, stampa i
comandi per la vostra macchina, li esegue e controlla l'esito
(`python3 esperimenti.py 2` per il solo esperimento 2).
:::

**Quante volte viene eseguita un'istruzione?** Ce lo dice valgrind, che esegue
il programma su un processore simulato:

```bash
valgrind --tool=callgrind --dump-instr=yes --dump-line=no --compress-pos=no \
    --callgrind-out-file=conteggi.out ./somma
grep "^0x1178 " conteggi.out
```

`0x1178` è l'indirizzo di `<+56>` nel file (lo mostra `disassemble` prima di
far partire il programma). La risposta è `0x1178 8`: otto volte, una per ogni
elemento dell'array. La campagna vera comincia esattamente così.

## Esperimenti 1-4: un programma senza protezioni {#lab-1}

Il guasto arriva alla **quarta** esecuzione di `<+56>`, cioè quando `i` vale 3
e in `eax` c'è 3+1+4+1 = 9. Ogni esperimento è una sessione di gdb nuova:
uscite con `quit` e rientrate.

**Esperimento 2, il più importante.** Invertiamo il bit 4 di `eax`:

```text
(gdb) break *main+56                  fermati su questa istruzione...
(gdb) ignore 1 3                      ...ma ignora i primi 3 passaggi
(gdb) run                             parti: si ferma al quarto
(gdb) print $eax                      $1 = 9
(gdb) set $eax = $eax ^ (1 << 4)      IL GUASTO: inverti il bit 4
(gdb) print $eax                      $2 = 25
(gdb) delete                          togli il breakpoint
(gdb) continue                        lascia finire il programma
somma = 47
```

Il programma stampa 47 invece di 31 e termina normalmente: è una **SDC**. Un
bit, sedici di differenza, nessun messaggio d'errore. (`1 << 4` è 16, cioè il
numero con acceso solo il bit 4; `^` è lo XOR, che inverte quel bit.)

Gli altri tre cambiano solo la riga del guasto:

| N. | Guasto | Comando | Risultato | Esito |
|---|---|---|---|---|
| 1 | un bit di `rbx`, che `main` non usa | `set $rbx = $rbx ^ (1 << 4)` | `somma = 31` | **masked** |
| 2 | un bit di `eax`, la somma | `set $eax = $eax ^ (1 << 4)` | `somma = 47` | **SDC** |
| 3 | un bit di `rbp`, da cui si raggiungono le variabili | `set $rbp = (long) $rbp ^ (1L << 40)` | `SIGSEGV` | **crash** |

**Esperimento 4: il salto invertito.** Ci fermiamo sul salto, lo eseguiamo,
guardiamo dove è andato e spostiamo il programma dall'altra parte:

```text
(gdb) break *main+33                  il jge che controlla la fine del ciclo
(gdb) ignore 1 3
(gdb) run
(gdb) x/i $pc                         jge 0x...189 <main+73>
(gdb) stepi                           esegui solo questa istruzione
(gdb) print $pc                       <main+39>: non ha saltato, si resta nel ciclo
(gdb) set $pc = main+73               IL GUASTO: vai invece a main+73
(gdb) delete
(gdb) continue
somma = 8
```

Il ciclo finisce dopo tre elementi: 3+1+4 = 8. Un'altra **SDC**.

## Esperimenti 5-7: lo stesso programma con EDDI {#lab-2}

`somma_eddi.c` è `somma.c` con ogni variabile e ogni conto raddoppiati e i
controlli scritti a mano (sezione [[eddi]]).

```bash
clang -O0 -o somma_eddi somma_eddi.c
```

| N. | Guasto | Dove (clang 18) | Risultato | Esito |
|---|---|---|---|---|
| 5 | come il 2: un bit di `eax`, la somma | `*main+92`, quarto passaggio | `FAULT_DETECTED: DataCorruption`, codice 2 | **detected** |
| 6 | come il 4: il salto del ciclo invertito | `*main+64`, quarto passaggio, poi `set $pc = main+70` | `somma = 8` | **SDC** |
| 7 | un bit di `esi`, dopo l'ultimo controllo | `*main+187`, primo passaggio | `somma = 15` | **SDC** |

- Il **5** è il lavoro per cui EDDI è nato: una copia vale 25, l'altra 9, e il
  confronto prima della store se ne accorge.
- Il **6** è il suo limite principale. Il salto è uno solo per le due copie:
  escono tutte e due dal ciclo troppo presto, `s` e `s_dup` valgono entrambe 8
  e i controlli non trovano niente di strano.
- Il **7** colpisce il valore quando è già stato controllato ed è in `esi`, in
  viaggio verso `printf`. EDDI riduce moltissimo le SDC, ma non le elimina.

## Esperimenti 8-10: le firme {#lab-3}

`firme.c` è un solo `if`: se `v > 10` allora `r = 100`, altrimenti `r = 200`.
`v` vale 42, quindi il risultato giusto è 100. Lo stesso file si compila in tre
modi:

```bash
clang -O0 -DCFCSS       -o firme_cfcss firme.c
clang -O0 -DRASM        -o firme_rasm  firme.c
clang -O0 -DRASM -DBUG  -o firme_bug   firme.c
```

In tutti e tre invertiamo il salto dell'`if` (il primo salto condizionale di
`main`), come nell'esperimento 4.

| N. | Protezione | Risultato | Esito |
|---|---|---|---|
| 8 | CFCSS | `r = 200` | **SDC**: la firma torna, perché l'`else` è comunque una strada ammessa |
| 9 | RASM | `FAULT_DETECTED: SigMismatch`, codice 3 | **detected** |
| 10 | RASM con il bug | `r = 200` | **SDC** |

Nel **9**, fermi sul salto, `print (int) S` risponde 45: la firma è già
pronta per il ramo `T`. Il programma finisce in `F`, calcola 45 - 9 = 36, si
aspettava 60, e chiama il gestore.

Il **10** è il bug che abbiamo trovato in ASPIS. L'unica differenza dal 9 è
nell'ingresso dei blocchi: invece di controllare la firma, il programma ci
scrive sopra il valore giusto. Confrontate le due macro `INGRESSO` in
`firme.c`:

```c
#define INGRESSO(X)   S = sig_##X;                 /* con il bug: reimposta */
#define INGRESSO(X)   S = S - sub_##X; if (S != sig_##X) SigMismatch_Handler();
```

Notate che senza guasti i due programmi si comportano allo stesso modo:
nessun normale test può scoprire questo bug.

## Esperimento 11: il bug di EDDI {#lab-4}

`stringa.c` fa a mano quello che EDDI fa dopo una chiamata di libreria: copia 8
byte dal dato originale alla sua copia. Qui però il dato è una stringa
letterale, in memoria di sola lettura, e le due copie del puntatore sono lo
stesso indirizzo.

```bash
clang -O0 -o stringa stringa.c && ./stringa
```

Stampa `hello` e va in crash (*segmentation fault*), senza nessun guasto. Con
gdb si vede l'istruzione che lo provoca, una scrittura di 8 byte dentro la
stringa:

```text
(gdb) run
(gdb) x/i $pc                         mov %rcx,(%rax)
(gdb) x/s $rax                        "hello"
```

È la stessa diagnosi, con gli stessi comandi, che ci ha fatto trovare il bug
nelle applicazioni vere (sezione [[bug-eddi]]).

## Cosa avete appena fatto

| Nel laboratorio | Nel progetto |
|---|---|
| contare i passaggi con valgrind | la *golden run* di ogni programma (sezione [[golden]]) |
| `break`, `ignore`, `set`, `continue` | `gdb_inject.py`, che fa le stesse cose da solo (sezione [[script]]) |
| 11 esperimenti scelti da voi | 28.000 esperimenti scelti a caso (capitolo [[campagna]]) |
| protezioni scritte a mano | le stesse protezioni inserite da ASPIS (capitolo [[aspis]]) |
| esperimenti 6 e 8 | perché EDDI e CFCSS lasciano passare i salti invertiti (sezione [[salti]]) |
| esperimento 10 | il bug di RASM (sezione [[bug-rasm]]) |
| esperimento 11 | il bug di EDDI (sezione [[bug-eddi]]) |

::: {.domande}
1. Nell'esperimento 2 invertite il bit 0 invece del bit 4. Che cosa stampa il
   programma? (Prima ragionate, poi provate.)
2. Perché nell'esperimento 6 `s` e `s_dup` sono sbagliate ma uguali?
3. Che cosa cambierebbe nell'esperimento 9 se il guasto, invece del salto,
   colpisse `c` prima che venga usata?
4. Perché per l'esperimento 11 non serve nessun guasto?
:::
