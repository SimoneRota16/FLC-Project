# La scheda: tutto in una pagina {#scheda}

**La storia.** Una particella può cambiare un bit in un processore. ASPIS aggiunge
al programma dei controlli perché se ne accorga da solo. Abbiamo protetto quattro
programmi, controllato che funzionassero ancora e provocato 28.000 guasti. I test
hanno trovato un bug di EDDI, i guasti un bug di RASM, che abbiamo corretto.

**Le tre tecniche**

| | Che cosa fa | Vede un valore sbagliato? | Vede un salto dalla parte sbagliata? |
|---|---|---|---|
| **EDDI** | fa i conti due volte e li confronta | **sì** | no: le due copie sbagliano insieme |
| **CFCSS** | dà una firma a ogni blocco e controlla che la strada esista | quasi mai | no: la strada sbagliata esiste |
| **RASM** | aggiorna la firma con la condizione del salto | quasi mai | **sì** |

**I numeri** (SDC su circa 2000 guasti per casella)

| | Istruzioni eseguite | SDC, bit-flip nei registri | SDC, salti invertiti |
|---|---:|---:|---:|
| senza protezione (*baseline*) | 1x | 2,11% | 79,30% |
| EDDI | 3,74x | 0 (meno dello 0,19%) | 18,75% |
| CFCSS | 1,65x | 0,75% | 29,05% |
| RASM | 2,33x | 0,80% | 0,70% |
| EDDI+CFCSS | 5,46x | 0,05% | 7,70% |
| EDDI+RASM | 5,95x | 0,20% | 0 (meno dello 0,19%) |

**I due bug**

| | EDDI | RASM |
|---|---|---|
| Che cosa succede | dopo una `printf` scrive 8 byte in una stringa costante: crash | nei `VerificationBB` riscrive la firma invece di controllarla |
| Come l'abbiamo visto | 120 combinazioni su 220 in crash | EDDI+RASM 9,70% di SDC, RASM da solo 0,70% |
| Che cosa abbiamo fatto | bug report, e programmi che lo evitano | una riga corretta: da 194 SDC a 0 |

**Gli esiti di un guasto.** *Masked*: non cambia niente. *Rilevato*: se ne accorge
ASPIS. *Crash*, *hang*: il programma muore o si blocca, e si vede. ***SDC***:
risultato sbagliato e nessun allarme, il caso peggiore.

**Altri numeri.** 55 combinazioni di tecniche per programma, 220 in tutto. Campagna:
4 programmi × 6 configurazioni × 2 tipi di guasto × 500 = 24.000 guasti, più 4000
prima della correzione. Rifatta da zero: 2783 SDC invece di 2788. ASPIS `b66a090`,
LLVM 21.1.8.
