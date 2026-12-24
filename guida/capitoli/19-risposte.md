# Appendici {.parte .unnumbered}

# Le risposte alle domande dei capitoli {#risposte .appendice}

**Capitolo [[progetto]]. Il progetto in cinque minuti**

1. Se il programma si blocca ve ne accorgete e lo rilanciate. Se dà un numero
   sbagliato in silenzio, qualcuno lo userà credendolo giusto.
2. I test: "il programma protetto funziona ancora?". La fault injection: "è
   davvero protetto?".
3. Quello di RASM è corretto (con una patch non ancora inviata). Quello di EDDI è
   descritto in un bug report ed evitato nelle applicazioni.

**Capitolo [[llvm]]. Compilatori e LLVM**

1. Nel *middle-end*, cioè sull'IR. La stessa trasformazione vale per ogni
   linguaggio e per ogni processore.
2. Cinque (`entry`, `for.cond`, `for.body`, `for.inc`, `for.end`). Il salto
   condizionale è in `for.cond`: si continua o si esce dal ciclo.
3. `br` decide **dove va** il programma. `select` sceglie **un valore** e il
   programma prosegue diritto, senza saltare.
4. Si legge `eax` e si scrive in memoria, 8 byte sotto `rbp`: è la cella di `s`.

**Capitolo [[guasti]]. I guasti e i loro effetti**

1. È un guasto (il bit è cambiato davvero) ma non diventa un errore, perché
   nessuno legge più quel valore. L'esperimento è `masked`.
2. Perché si vede: si sa che il risultato non c'è, e si può rifare il lavoro.
3. No, se ne accorgono e basta. Che cosa fare dopo lo decide il gestore d'errore.
4. Perché tutte e due le destinazioni di un salto condizionale sono frecce del
   grafo. È sbagliata la scelta, non la strada.

**Capitolo [[tecniche]]. Le tecniche**

1. Prima delle store, dei salti condizionali e delle chiamate. Sono i punti in cui
   un valore sbagliato esce dal conto: finisce in memoria, decide la strada, o va a
   una funzione che non è duplicata.
2. Le condizioni sono due e vengono confrontate, ma il salto è uno solo. Se è il
   salto a sbagliare, le due copie vanno insieme dalla parte sbagliata e restano
   uguali.
3. `S = 100 - 31 = 69`. In `F`: `69 - 9 = 60`, giusto. In `T`: `69 - 5 = 64`, ma la
   firma di `T` è 40: rilevato.
4. Perché `A` è davvero un predecessore di `F`. Lo XOR trasforma la firma di `A` in
   quella di `F` e il conto torna.
5. EDDI vede i valori sbagliati, compresa la condizione. RASM vede il salto che non
   rispetta la condizione. Ognuno copre quello che sfugge all'altro.

**Capitolo [[lab]]. Il laboratorio**

1. Con il bit 0 il 9 diventa 8 (da `1001` a `1000`), e il programma stampa
   `somma = 30`.
2. Perché il guasto ha colpito il salto, che è uno solo per tutte e due le copie. Le
   due somme escono dal ciclo insieme, dopo tre elementi.
3. RASM non se ne accorge e il programma stampa `r = 200`. Firma e salto usano la
   stessa condizione sbagliata e restano d'accordo. Se ne accorgerebbe EDDI, che ha
   due copie della condizione.
4. Perché a sbagliare è il programma: scrive da solo in memoria di sola lettura,
   tutte le volte.

**Capitolo [[aspis]]. ASPIS in pratica**

1. Perché le due copie fanno gli stessi conti: l'ottimizzatore se ne accorgerebbe e
   ne terrebbe una sola.
2. Con `--no-dup --no-cfc`. Passa per gli stessi strumenti e le stesse opzioni,
   quindi le differenze che misuriamo dipendono solo dalle protezioni.
3. `VerificationBB` li crea EDDI, `RASM_Verification_BB` li crea RASM.
4. Ricopiare i valori letti dall'originale alla copia. `scanf` ha scritto solo
   nell'originale: senza questo passo al controllo successivo le due copie
   sarebbero diverse, e scatterebbe un falso allarme.

**Capitolo [[app]]. Le quattro applicazioni**

1. Perché l'output dev'essere sempre lo stesso. Altrimenti non si saprebbe se una
   differenza viene dal guasto o dai dati.
2. Se cifratura e decifratura fossero sbagliate allo stesso modo, il messaggio
   tornerebbe comunque. Il *known-answer test* confronta il testo cifrato con quello
   dello standard.
3. `100 0 110`: 7 bit.
4. L'integrale dell'errore continuerebbe a crescere. Quando la tensione torna sotto
   il limite ci vorrebbe molto tempo per smaltirlo, e la velocità supererebbe a
   lungo quella voluta.

**Capitolo [[test]]. I test di compatibilità**

1. No. Possiamo dire solo che, senza guasti, funziona ancora. Il bug di RASM
   superava tutti i test.
2. Perché REDDI protegge solo il codice annotato, e nei nostri programmi non c'è
   nessuna annotazione. Non proteggeva niente, quindi non rompeva niente.
3. I 48 test che ASPIS aveva già (2640 prove) danno gli stessi risultati con e senza
   le nostre patch.

**Capitolo [[bug]]. I due bug**

1. Nel primo caso la stringa è una costante e EDDI la salta. Nel secondo il
   puntatore esce da un'istruzione (la `select` del `? :`), quindi ha una copia, ed
   EDDI scrive dove punta: nella stringa.
2. Perché i test guardano solo se il risultato è giusto quando non ci sono guasti, e
   lo era.
3. EDDI+RASM lasciava più SDC di RASM da solo: 9,70% contro 0,70%. Una protezione in
   più non dovrebbe peggiorare le cose.
4. Perché fra EDDI e RASM passa `simplifycfg`, che fonde i blocchi di EDDI con quelli
   del programma. A un `VerificationBB` arrivano così anche i bivi del programma, e lì
   un salto sbagliato veniva cancellato.

**Capitolo [[iniezione]]. Provocare i guasti con gdb e valgrind**

1. Cento volte.
2. Per sapere dove sarebbe andato il salto senza dover interpretare i flag. Poi basta
   mandarlo dall'altra parte.
3. SDC. L'output è diverso e ASPIS non ha dato nessun allarme: il `FAIL` lo stampa il
   nostro controllo, non la protezione.
4. Perché i numeri in virgola mobile stanno nei registri `xmm`, che non tocchiamo.
   Colpiamo indirizzi, indici e contatori.

**Capitolo [[campagna]]. La campagna e la statistica**

1. Con 5 esperimenti l'intervallo di confidenza sarebbe enorme: anche con zero SDC
   arriverebbe al 43%.
2. Che con questi numeri non si può dire: gli intervalli (0-0,19% e 0,08-0,51%) si
   sovrappongono. E che quei 4 guasti, guardati uno per uno, sfuggono a EDDI, non a
   RASM (sezione [[registri]]).
3. Perché la baseline passa per gli stessi passi di `aspis.sh`. Così si misura solo
   l'effetto delle protezioni, e non quello di un modo diverso di compilare.

**Capitolo [[risultati]]. I risultati**

1. Perché il 76,3% dei salti eseguiti con EDDI appartiene ai suoi controlli. Invertire
   uno di quelli porta dritto al gestore d'errore.
2. Dalla `select` di `load_at`, che il back-end traduce con un salto dopo che RASM ha
   finito. EDDI duplica la `select`: i salti diventano due, e se ne sbaglia uno solo
   le copie sono diverse.
3. Perché con RASM il programma esegue 2,33 volte le istruzioni e quindi riceve più
   guasti: per esecuzione si passa solo da 2,11 a 1,87.
4. Perché deve mettere la firma anche ai tanti blocchi creati da EDDI.

**Capitolo [[integrazione]]. Cosa si consegna ad ASPIS**

1. Fanno due cose diverse: così si può accettare la correzione e discutere dei test,
   o il contrario.
2. Una *pull request* propone una modifica già pronta: serve per RASM. Una *issue*
   segnala un problema: servirebbe per EDDI, ma nel ramo `fix-eddi` quel bug non c'è
   già più. Per questo prima lo chiediamo ai supervisori.
3. Ad accorgersi se una modifica futura rompe un programma realistico.

**Capitolo [[rifare]]. Rifare gli esperimenti**

1. Lancio `verifica_numeri.py`, che lo ricalcola dai dati grezzi: 42 SDC su 1995
   guasti. Posso anche aprire `raw.csv.gz` e contarle.
2. No. L'eseguibile non è identico, e l'effetto di certi guasti dipende anche dalla
   macchina. Una SDC su 2000 è lo 0,05%, dentro l'intervallo 0-0,19%. Quando l'abbiamo
   rifatta noi, le SDC di EDDI+RASM sui registri sono passate da 4 a 2.
