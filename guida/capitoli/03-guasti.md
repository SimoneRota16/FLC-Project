# I guasti e i loro effetti {#guasti}

::: {.breve}
- Un **guasto transitorio** cambia un bit e poi sparisce: l'hardware resta
  sano, il valore resta sbagliato.
- Un programma colpito può finire in cinque modi: **masked** (nessun effetto),
  **detected** (un controllo se ne accorge), **crash**, **hang** (resta
  bloccato), **SDC** (risultato sbagliato in silenzio).
- La **SDC** è il nemico. Le protezioni servono a trasformare le SDC in
  allarmi.
- Nel progetto simuliamo due guasti: un **bit invertito in un registro** e un
  **salto condizionale che va dalla parte sbagliata**.
:::

## Guasti che vanno e vengono

Una particella (un neutrone dei raggi cosmici, una particella alfa emessa dai
materiali del chip) può depositare in un transistor abbastanza carica da
cambiare il valore di un bit: in un registro, in una cella di memoria, in un
circuito che sta facendo un conto. Il componente non è rotto: la prossima
volta che ci si scrive funziona. Per questo si parla di **guasto transitorio**,
in inglese *soft error* o *SEU* (*single event upset*).

Tre parole che nel linguaggio comune sono quasi sinonimi qui sono distinte:

- il **guasto** (*fault*) è la causa: il bit che cambia;
- l'**errore** (*error*) è uno stato sbagliato del programma: una variabile con
  un valore che non dovrebbe avere;
- il **fallimento** (*failure*) è ciò che si vede da fuori: un risultato
  sbagliato, un programma bloccato.

Non ogni guasto diventa un errore (il registro colpito poteva essere
inutilizzato) e non ogni errore diventa un fallimento (la variabile sbagliata
poteva essere riscritta prima di essere letta).

## I cinque esiti {#esiti}

Quando provochiamo un guasto in un programma, l'esperimento finisce in uno di
questi modi. È la classificazione usata in tutto il progetto, e lo script la
applica proprio in quest'ordine.

![Come si classifica un esperimento.](figure/esiti.svg)

| Esito | Cosa si osserva | È un problema? |
|---|---|---|
| **masked** | output giusto, come se nulla fosse | no |
| **detected** | la protezione chiama il gestore d'errore, il programma si ferma | no: è quello che vogliamo |
| **crash** | il sistema operativo uccide il programma, di solito per un accesso a un indirizzo non valido (`SIGSEGV`) | poco: almeno si vede |
| **hang** | il programma non finisce più | poco: un controllo sul tempo lo scopre |
| **SDC** | il programma finisce normalmente, con un risultato sbagliato | **sì**: nessuno lo sa |

La **SDC** (*silent data corruption*) è l'esito peggiore perché chi usa il
risultato non sa di non potersi fidare. Con un crash o un allarme il sistema
può reagire: ripetere il calcolo, riavviarsi, passare a uno stato sicuro.

Le tecniche che studiamo **non correggono** l'errore. Fanno in modo che ci si
accorga: trasformano le SDC in *detected*.

## Proteggersi in hardware o in software {#sihft}

In hardware ci si può proteggere bene: memorie che correggono gli errori
(ECC), tre circuiti che votano a maggioranza, due processori che eseguono lo
stesso programma e si confrontano. Funziona, ma servono chip speciali, più
grandi e più costosi.

L'alternativa è lasciare l'hardware com'è e trasformare il **programma**. Si
chiama **SIHFT** (*Software-Implemented Hardware Fault Tolerance*). Il prezzo
è che il programma fa più lavoro ed è più grande. Le tecniche si dividono in
due famiglie:

- **protezione dei dati** (*data-flow*): si fanno i conti due volte e si
  confrontano le copie;
- **controllo del flusso** (*control-flow checking*, CFC): si verifica che i
  blocchi del programma vengano eseguiti nell'ordine giusto.

Le due famiglie si occupano di guasti diversi, e si possono usare insieme.

## I guasti che simuliamo {#modelli}

Non si possono provare tutti i guasti possibili: se ne scelgono alcuni tipi, i
**modelli di guasto**. I nostri sono due.

| Modello | Cosa facciamo | Cosa rappresenta |
|---|---|---|
| **bit-flip in un registro** (`reg`) | in un istante a caso invertiamo un bit a caso di uno dei 16 registri generali | una particella che colpisce i registri o, più o meno, un conto venuto male |
| **salto invertito** (`branch`) | un salto condizionale scelto a caso va dalla parte opposta a quella decisa dalla condizione | un guasto nei flag o nel circuito che decide i salti |

Il secondo è insidioso: il programma resta su frecce che **esistono** nel
grafo di controllo del flusso, ma su quella sbagliata.

Altri modelli, che non usiamo: un bit invertito in memoria, un salto a un
indirizzo qualsiasi, più guasti insieme.

## Misurare: la fault injection {#fi}

Per sapere quanto serve una protezione si fa **fault injection** (iniezione di
guasti): si esegue il programma tante volte, ogni volta con un guasto in un
punto a caso, e si contano gli esiti. Noi lo facciamo con un debugger, che sa
fermare un programma e cambiarne i registri.

Poiché i guasti sono scelti a caso, ogni percentuale è una **stima**, come in un
sondaggio. Se su 2000 guasti ne vediamo 4 che producono una SDC, la vera
probabilità è vicina allo 0,2% ma non è esattamente quella. Il capitolo
[[campagna]] spiega come dire quanto ci si può fidare.

::: {.domande}
1. Un bit cambia in un registro che il programma non userà più. È un guasto? È
   un errore? Come classifichiamo l'esperimento?
2. Perché un crash è meno grave di una SDC?
3. Le tecniche SIHFT correggono i guasti?
4. Perché, dopo un salto invertito, il programma è ancora su un cammino
   "possibile"?
:::
