# Glossario {#glossario}

| Termine | Significato |
|---|---|
| **ASLR** | il sistema operativo carica ogni volta il programma a indirizzi diversi; gdb la disattiva, così gli indirizzi sono sempre gli stessi |
| **back-end** | l'ultima parte del compilatore: traduce l'IR in istruzioni del processore |
| **baseline** | il programma compilato con gli stessi passi di ASPIS ma senza protezioni: il termine di paragone |
| **basic block** | sequenza di istruzioni senza salti in mezzo: si entra solo dall'inizio e si esce solo dalla fine |
| **bit-flip** | un bit che passa da 0 a 1 o viceversa |
| **breakpoint** | punto in cui il debugger ferma il programma |
| **bug report** | testo che descrive un bug a chi può correggerlo: come riprodurlo, cosa succede, perché |
| **callgrind** | lo strumento di valgrind che conta quante volte si esegue ogni istruzione |
| **campagna** | l'insieme di tutti gli esperimenti di fault injection |
| **CFCSS** | tecnica a firme: controlla che si arrivi in un blocco da un predecessore lecito |
| **CFG** | *control-flow graph*: il grafo dei blocchi e dei salti possibili fra loro |
| **commit** | una versione del codice salvata in git, indicata da un codice come `b66a090` |
| **crash** | il programma viene fermato dal sistema operativo, di solito per un accesso sbagliato alla memoria |
| **EDDI** | *Error Detection by Duplicated Instructions*: esegue ogni istruzione due volte e confronta |
| **ErrBB** | il blocco in cui si arriva quando un controllo fallisce; chiama il gestore d'errore |
| **fault injection** | provocare guasti artificiali per vedere che effetto fanno |
| **FDSC** | variante di EDDI: duplica tutto ma controlla solo in alcuni blocchi |
| **firma** | il numero assegnato a un blocco; all'ingresso del blocco la variabile che tiene la firma deve valere proprio quello |
| **fork** | una copia personale di un repository su GitHub, su cui si lavora senza toccare l'originale |
| **front-end** | la prima parte del compilatore: legge il sorgente e produce l'IR (per il C è `clang`) |
| **FuncRetToRef** | pass di ASPIS: trasforma il valore restituito da una funzione in un parametro puntatore |
| **gdb** | il debugger che usiamo per fermare il programma e provocare il guasto |
| **gestore d'errore** (*handler*) | la funzione che ASPIS chiama quando un controllo fallisce: `DataCorruption_Handler` o `SigMismatch_Handler` |
| **golden output** | quello che il programma stampa quando non ci sono guasti |
| **golden run** | un'esecuzione senza guasti, che fa da riferimento |
| **guasto transitorio** | un bit cambia una volta e l'hardware resta sano (in inglese *transient fault* o *soft error*) |
| **hang** | il programma non finisce entro il tempo limite |
| **harness** | il sistema di test di ASPIS (`testing/test.py`) |
| **ignore count** | quante volte gdb deve lasciar passare un breakpoint prima di fermarsi |
| **intervallo di confidenza** | i valori compatibili con quello che si è osservato; noi usiamo quello di Wilson al 95% |
| **IR** | *intermediate representation*: il linguaggio intermedio di LLVM |
| **issue** | una segnalazione aperta su GitHub |
| **known-answer test** | si confronta il risultato con quello pubblicato in uno standard |
| **landing pad** | il blocco in cui si arriva quando il C++ lancia un'eccezione |
| **masked** | il guasto non ha avuto nessun effetto visibile |
| **media geometrica** | la media giusta per i rapporti ("quante volte tanto") |
| **middle-end** | la parte centrale del compilatore, che trasforma l'IR: qui lavora ASPIS |
| **modello di guasto** | il tipo di guasto che si simula: per noi un bit invertito in un registro o un salto invertito |
| **pass** | una trasformazione, o un'analisi, dell'IR |
| **patch** | un file di testo che descrive una modifica al codice; si applica con `git am` |
| **PLT** | le poche istruzioni con cui un programma salta alle funzioni della libreria C |
| **predecessore, successore** | in un CFG, il blocco da cui parte una freccia e quello a cui arriva |
| **pull request** | la richiesta di accettare le proprie modifiche in un repository altrui |
| **punto di sincronizzazione** | dove EDDI confronta le due copie: prima di store, salti condizionali e chiamate |
| **RACFED** | variante di RASM che aggiorna la firma anche dentro i blocchi |
| **ramo** (*branch*) | una linea di sviluppo separata dentro un repository; quella principale di ASPIS è `master` |
| **RASM** | *Random Additive Signature Monitoring*: aggiorna la firma usando la condizione del salto |
| **REDDI** | variante di EDDI che protegge solo il codice annotato `to_harden` |
| **registro** | una delle poche celle di memoria dentro il processore; quelli generali sono 16 |
| **regressione** | qualcosa che prima funzionava e, dopo una modifica, non funziona più |
| **riproduttore** | il programma più piccolo che mostra un bug |
| **`.rodata`** | la zona di sola lettura dell'eseguibile, dove stanno le stringhe costanti |
| **salto condizionale** | un'istruzione che fa proseguire il programma in un punto o in un altro secondo una condizione |
| **SDC** | *silent data corruption*: risultato sbagliato senza nessun allarme |
| **sEDDI** | variante di EDDI che non controlla prima delle `store` |
| **`select`** | istruzione dell'IR che sceglie fra due valori senza saltare |
| **seme** (*seed*) | il numero da cui parte un generatore casuale: con lo stesso seme si ottengono gli stessi "casi" |
| **SEU** | *single event upset*: un bit cambiato da una particella |
| **SIGSEGV, SIGBUS** | i segnali con cui il sistema operativo ferma un programma che accede male alla memoria |
| **SIHFT** | l'insieme delle tecniche software per accorgersi dei guasti dell'hardware |
| **`simplifycfg`** | pass standard di LLVM che semplifica il CFG, per esempio fondendo blocchi consecutivi |
| **SSA** | la regola dell'IR per cui ogni nome riceve un valore una volta sola |
| **stack** | la zona di memoria con le variabili locali; `rsp` e `rbp` dicono dove si trova |
| **`strip`** | toglie i nomi dal programma: per questo i blocchi non hanno più un nome |
| **valgrind** | esegue un programma su un processore simulato per analizzarlo |
| **`VerificationBB`** | il blocco in cui EDDI confronta le due copie |
| **`volatile`** | dice al compilatore di non eliminare e non spostare una lettura o una scrittura |
| **`xmm`** | i registri per i numeri con la virgola: il nostro iniettore non li tocca |
