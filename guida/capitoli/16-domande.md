# Le domande probabili, con le risposte {#orale}

::: {.breve}
- Le domande con la stella (★) sono quelle a cui dovete saper rispondere senza
  esitare. Sono 15.
- Le risposte sono brevi apposta: dite prima quello, poi aggiungete se vi
  chiedono altro.
- Provate in due: uno chiede in ordine sparso, l'altro risponde ad alta voce.
- Se non sapete una cosa, ditelo, e dite dove andreste a guardare.
:::

## Il progetto

**1. ★ In un minuto: che cosa avete fatto?**
Abbiamo scritto quattro applicazioni in C e le abbiamo protette con ASPIS, che
aggiunge al programma i controlli per accorgersi dei guasti dell'hardware. Le
abbiamo provate con tutte le 55 combinazioni di tecniche, poi abbiamo provocato
28.000 guasti per misurare quanto la protezione serve. Abbiamo trovato due bug di
ASPIS: uno l'abbiamo corretto, dell'altro abbiamo preparato il bug report.

**2. ★ Che cos'è ASPIS?**
Un insieme di pass di LLVM che trasforma un programma perché si accorga da solo
dei guasti transitori. Lo fa in due modi: duplica i conti e li confronta (EDDI e
le sue varianti), e controlla la strada fatta con delle firme (CFCSS, RASM,
RACFED). Capitolo [[aspis]].

**3. Perché proprio queste quattro applicazioni?**
Vengono da settori in cui un errore silenzioso è un problema (crittografia,
segnali, compressione, controllo) e insieme usano interi, numeri in virgola
mobile, puntatori, strutture e la libreria C. Sono brevi, danno sempre lo stesso
output e si controllano da sole. Capitolo [[app]].

**4. Quattro bastano?**
È una delle domande che facciamo noi a voi. A favore: sono diverse fra loro e
ognuna viene provata con 55 combinazioni. Aggiungerne altre è facile.

**5. ★ Come avete usato l'intelligenza artificiale?**
Per tutto il progetto, come avevate permesso, e l'abbiamo dichiarato nella sezione
8 del report: Claude ha scritto programmi, script e report, eseguito gli
esperimenti e cercato i bug. Noi abbiamo deciso obiettivi e dimensioni del lavoro,
l'abbiamo fatto ridurre quando era troppo, e poi l'abbiamo studiato e controllato.
(L'ultima frase deve essere vera quando la dite: è a questo che serve la guida.)

## I compilatori

**6. ★ Come è fatto un compilatore, e dove si mette ASPIS?**
Il front-end legge il sorgente e produce l'IR; il middle-end trasforma l'IR; il
back-end produce il codice macchina. ASPIS sta nel middle-end. Capitolo [[llvm]].

**7. Che cosa fanno analisi lessicale e sintattica?**
La prima divide il testo in *token* (parole chiave, nomi, numeri) con espressioni
regolari, cioè automi a stati finiti. La seconda controlla che i token rispettino
la grammatica del linguaggio e costruisce un albero. Le fa `clang`: ASPIS
comincia quando sono già finite.

**8. ★ Che cosa sono un basic block e il CFG?**
Un basic block è una sequenza di istruzioni che si eseguono tutte in fila: si
entra solo dall'inizio e si esce solo dalla fine. Il CFG è il grafo che ha i
blocchi come nodi e i salti possibili come frecce. Le tecniche a firme danno un
numero a ogni nodo.

**9. Che cos'è la forma SSA?**
Ogni nome dell'IR riceve un valore una volta sola: se una variabile del C cambia
tre volte, servono tre nomi. A `-O0` clang aggira il problema tenendo le variabili in
memoria: per questo si vedono tante `load` e `store`.

**10. Perché trasformare l'IR, e non il sorgente o l'assembly?**
L'IR non dipende né dal linguaggio né dal processore, e LLVM offre gli strumenti
per modificarlo. Il prezzo: quello che il back-end aggiunge dopo non è protetto.
L'abbiamo visto con il salto di `load_at`.

**11. ★ Perché non si ottimizza dopo EDDI?**
Perché le due copie fanno gli stessi conti: un ottimizzatore se ne accorgerebbe e
ne toglierebbe una. Per lo stesso motivo la firma di RASM si legge e si scrive con
accessi `volatile`, che il compilatore non può eliminare.

## Le tecniche

**12. ★ Come funziona EDDI, e dove controlla?**
Esegue ogni istruzione due volte, su due copie separate dei dati, e confronta le
copie prima delle `store`, dei salti condizionali e delle chiamate: i punti da cui
un valore sbagliato uscirebbe dal conto. Se sono diverse chiama
`DataCorruption_Handler`. Sezione [[eddi]].

**13. Che cosa sfugge a EDDI?**
I salti che vanno dalla parte sbagliata: le due copie sono giuste e seguono
insieme la strada sbagliata. I guasti che cambiano le due copie insieme: in `rbp`,
da cui si raggiungono entrambe, o in una costante, che il processore carica una
volta sola. E un valore colpito dopo che è stato controllato.

**14. ★ Come funziona CFCSS, e perché non vede un salto invertito?**
Ogni blocco ha una firma. Entrando in un blocco si aggiorna la firma con uno XOR
che torna solo se si arriva da un predecessore giusto. Dopo un salto invertito si
arriva in un blocco che *è* un successore lecito: il conto torna. Controlla che la
strada esista, non che sia quella scelta dalla condizione. Sezione [[cfcss]].

**15. ★ E RASM perché lo vede?**
Perché prima di saltare aggiorna la firma **usando la condizione**: se la
condizione è vera la prepara per un blocco, se è falsa per l'altro. Se il salto va
dalla parte sbagliata, la firma è quella dell'altro blocco e il controllo
all'ingresso fallisce. Sezione [[rasm]].

**16. E le altre tecniche di ASPIS?**
sEDDI non controlla prima delle `store`; FDSC controlla solo nei blocchi che
finiscono con un bivio; REDDI protegge solo il codice indicato con un'annotazione.
RACFED è come RASM, ma aggiorna la firma anche dentro il blocco. Le abbiamo
provate tutte nei test, non nella fault injection.

## I due bug

**17. ★ Qual è il bug di EDDI?**
Dopo una chiamata a una funzione di libreria, EDDI ricopia 8 byte da dove punta
ogni argomento a dove punta la sua copia. Se l'argomento è una stringa costante
passata come parametro, i due puntatori sono uguali: la scrittura cade in memoria
di sola lettura e il programma va in crash. Sezione [[bug-eddi]].

**18. Perché non l'avete corretto?**
La correzione vera è riscrivere quella funzione: copiare la dimensione giusta e
saltare ciò che la funzione chiamata non può modificare. È un intervento delicato
nel codice di EDDI, e gli autori di ASPIS lo stanno già facendo: nel ramo
`fix-eddi` il nostro riproduttore funziona.

**19. Cambiare i programmi per far passare i test non è un trucco?**
Lo sarebbe se l'avessimo nascosto. Il bug è descritto e si riproduce con cinque
righe, il log delle 120 combinazioni che fallivano è nel repository, l'output dei
programmi è lo stesso. E il report scrive fra i limiti che quella parte di EDDI non
viene provata dai nostri programmi.

**20. ★ Qual è il bug di RASM, e come l'avete trovato?**
Nei blocchi il cui nome contiene *verification* RASM non controllava la firma: la
riscriveva. Nessun test falliva. Ce ne siamo accorti dai numeri: EDDI+RASM lasciava
il 9,70% di SDC, RASM da solo lo 0,70%. Tutte e 194 venivano da salti verso blocchi
di quel tipo. Sezione [[bug-rasm]].

**21. Ma quell'eccezione l'avevamo messa apposta.**
Sì, per i blocchi di EDDI, e se quei blocchi restassero separati da quelli del
programma sarebbe quasi innocua. Il problema è `simplifycfg`, che gira fra EDDI e
RASM e li fonde: a un `VerificationBB` arrivano anche i bivi del programma.

**22. Quanto costa la correzione?**
Il 13% di istruzioni in più: EDDI+RASM passa da 5,25 a 5,95 volte la baseline. In
cambio le SDC sui salti invertiti passano dal 9,70% a zero su 2000.

**23. Come sapete di non aver rotto altro?**
Abbiamo rilanciato i 48 test che ASPIS aveva già, con tutte le combinazioni: con e
senza le nostre patch danno gli stessi risultati (2453 passati, 33 falliti, 154
saltati).

**24. E quei 33 falliti?**
Falliscono anche senza le patch. Sono tutti di un solo test, `cpp_complex`, che usa
`std::powf`: la libreria C++ della nostra macchina non la dichiara, quindi non
compila nemmeno il programma di riferimento.

## La fault injection

**25. ★ Come provocate un guasto?**
Valgrind conta quante volte si esegue ogni istruzione. Si sorteggia un'istruzione,
una delle sue esecuzioni, un registro e un bit. gdb mette un breakpoint, salta i
primi passaggi, cambia il bit (o manda il salto dall'altra parte) e lascia
proseguire. Poi si confronta il risultato con quello giusto. Capitolo
[[iniezione]].

**26. Perché gdb, e non uno strumento fatto apposta?**
Perché fa già tutto quello che serve e bastano 45 righe di codice, facili da
controllare. È più lento: circa 0,4 secondi a esperimento.

**27. Perché l'istante si sceglie fra le istruzioni eseguite?**
Perché un guasto vero può arrivare in qualunque momento. Un'istruzione eseguita
mille volte occupa più tempo di una eseguita una volta, ed è giusto che venga
colpita più spesso. È un'approssimazione: tratta tutte le istruzioni come se
durassero uguale.

**28. Come decidete com'è finito un esperimento?**
Nell'ordine: se non è finito in tempo è un *hang*; se l'ha ucciso un segnale è un
*crash*; se ha chiamato un gestore di ASPIS è *rilevato*; se output e codice
d'uscita sono quelli giusti è *masked*; altrimenti è una *SDC*. Sezione
[[classifica]].

**29. Se il programma stampa FAIL, perché lo contate come SDC?**
Perché ASPIS non si è accorto di niente, ed è ASPIS che vogliamo misurare. Il
`FAIL` lo stampa il programma, che ha in sé la risposta giusta per confronto: un
programma vero non ce l'ha. Succede in quasi tre SDC su quattro.

**30. Quanto sono affidabili le percentuali?**
Ognuna viene da circa 2000 guasti e ha un intervallo di confidenza al 95%: per
esempio 2,11% vuol dire fra 1,56 e 2,83. Usiamo la formula di Wilson perché
funziona anche con zero casi: 0 su 2000 vuol dire "meno dello 0,19%", non "mai".
Abbiamo anche rifatto tutta la campagna su un'altra macchina: 2783 SDC invece
di 2788. Capitolo [[campagna]] e appendice [[verifica]].

## I risultati

**31. ★ Qual è il risultato principale?**
Servono tutte e due le idee. EDDI ferma i valori sbagliati (nessuna SDC su 2000
bit-flip, contro il 2,11%), ma non i salti sbagliati. RASM ferma i salti (0,70%
contro 79,30%), ma non i valori. Insieme, dopo la correzione del bug, lasciano 4
SDC su 2000 nel primo caso e nessuna nel secondo.

**32. Quindi EDDI elimina le SDC?**
Non possiamo dirlo. Zero su 2000 vuol dire meno dello 0,19%. In una campagna
precedente, con 4000 guasti, ne avevamo viste 8.

**33. Allora aggiungere RASM a EDDI peggiora i registri, da 0 a 4?**
Con numeri così piccoli non si può dire: i due intervalli si sovrappongono (fino a
0,19% e da 0,08 a 0,51%). E abbiamo guardato quei 4 casi uno per uno: il guasto aveva
cambiato insieme le due copie di EDDI, RASM non c'entra. Provocando gli stessi guasti
nei programmi con il solo EDDI, 3 dei 4 danno una SDC anche lì. Sezione [[registri]].

**34. Perché oltre l'83% dei guasti nei registri non fa niente?**
Perché più della metà cade in registri che questi programmi non usano quasi mai
(`rbx` e da `r8` a `r15`). Molti degli altri colpiscono un valore che è già stato
usato, o bit che il programma non legge.

**35. Da dove vengono i crash?**
Per l'88% da `rsp` e `rbp`, i puntatori allo stack. Cambiandone un bit il programma
cerca le sue variabili nel posto sbagliato. Tre volte su quattro il segnale è
`SIGSEGV`; quasi tutte le altre è `SIGBUS`, che Linux usa quando l'indirizzo sullo
stack ha una forma che il processore non accetta.

**36. ★ Se EDDI non vede i salti sbagliati, perché ne rileva il 77%?**
Perché il 76% dei salti eseguiti da un programma protetto con EDDI sono i salti
dei suoi stessi controlli. Invertirne uno porta dritto al gestore d'errore. Sui salti del
programma EDDI lascia passare il 79% di SDC, come senza protezione. Per CFCSS vale
lo stesso (77%). Sezione [[salti]].

**37. Perché RASM lascia ancora 14 SDC?**
Vengono tutte da `load_at` in `pid_control`. Nell'IR è una `select`, senza salti; il
back-end la traduce con un salto, dopo che RASM ha finito. EDDI+RASM non ne lascia
nessuna, perché EDDI duplica la `select` e le due copie diventano diverse.

**38. Le percentuali sono per guasto o per esecuzione?**
Per guasto. Un programma protetto dura di più e quindi ne riceve di più. Tenendone
conto, sui registri RASM da solo serve a poco (1,87 contro 2,11), mentre EDDI resta
conveniente (meno di 0,72).

**39. Perché il codice cresce 9 volte, e le istruzioni eseguite meno di 4?**
Perché di ogni funzione restano nell'eseguibile più versioni e se ne usa una sola,
e perché ogni controllo aggiunge istruzioni.

**40. Quale configurazione consigliereste?**
Dipende da che cosa si teme e da quanto si può pagare. Se il rallentamento è
accettabile, EDDI+RASM (circa 6 volte le istruzioni). Se contano soprattutto i dati,
EDDI (3,7 volte). Se si può pagare poco, si proteggono con REDDI solo le parti
critiche: ma questo non l'abbiamo misurato.

**41. ★ Quali sono i limiti del lavoro?**
Guasti solo nei registri interi e nei salti, uno alla volta: niente memoria e
niente registri in virgola mobile. Costo misurato in istruzioni, non in tempo.
Quattro programmi. Il bug di EDDI evitato, non corretto. Sono nella sezione 7 del
report.

**42. Avete già mandato le modifiche ad ASPIS?**
No, prima volevamo parlarne con voi. Le patch si applicano sulla versione `b66a090` e
anche sul ramo `fix-eddi`, dove quella di RASM serve ancora: su 1000 salti invertiti
EDDI+RASM lascia 95 SDC senza la patch e nessuna con la patch. Sezione [[muovendo]].
