# Le quattro applicazioni {#app}

::: {.breve}
- Quattro programmi C brevi, ognuno di un tipo diverso: crittografia,
  segnali, compressione, controllo.
- Ognuno **controlla da solo il proprio risultato** e stampa `SUCCESS` oppure
  `FAIL`: così un errore si vede.
- Nella chiamata vi chiederanno cosa fanno. Bastano due frasi per ciascuno:
  sono in fondo al capitolo.
:::

## Le regole che seguono tutte

La proposta lascia libera la scelta dei programmi. Abbiamo scritto quattro
programmi tipici dei sistemi embedded, dove questa protezione si usa davvero.
Seguono tutti le stesse regole, ognuna con un motivo:

| Regola | Perché |
|---|---|
| nessun input, nessun numero casuale vero | ogni esecuzione deve stampare lo stesso output, altrimenti non sapremmo se un guasto l'ha cambiato |
| controllano il risultato e stampano `SUCCESS` o `FAIL` | un risultato sbagliato si vede |
| contengono i due gestori d'errore di ASPIS | un rilevamento si riconosce dal messaggio e dal codice d'uscita |
| eseguono meno di un milione di istruzioni | migliaia di esperimenti devono durare minuti, non giorni |
| sono validi sia in C sia in C++ | il sistema di test di ASPIS compila il riferimento con `clang++` |
| usano solo la libreria standard | si compilano ovunque |

| Programma | Righe | Istruzioni eseguite | Che tipo di codice è |
|---|---:|---:|---|
| `aes128.c` | 329 | 645.656 | byte, tabelle, tante funzioni piccole |
| `fft.c` | 186 | 367.747 | numeri `double`, libreria matematica |
| `huffman.c` | 225 | 170.962 | strutture dati, ricorsione, molti bivi |
| `pid_control.c` | 159 | 477.379 | numeri `float`, stato globale |

Per provarli non serve ASPIS:

```bash
cd ASPIS-Project/benchmarks
gcc -o aes128 aes128.c && ./aes128
gcc -o fft fft.c -lm && ./fft
```

## AES-128: la cifratura {#aes}

**Cosa fa.** AES è uno degli algoritmi di cifratura più usati al mondo:
protegge, fra l'altro, gran parte del traffico `https`. Prende un blocco di 16
byte e una chiave di 16 byte e produce 16 byte incomprensibili; con la stessa
chiave si torna indietro.

![Un blocco di AES-128: dieci giri di operazioni semplici.](figure/aes.svg)

Il blocco passa attraverso dieci **giri**. In ogni giro ci sono quattro
operazioni semplici, che nel codice sono quattro funzioni:

- `sub_bytes`: ogni byte viene sostituito con un altro, letto da una tabella di
  256 valori, la **S-box**;
- `shift_rows`: i 16 byte, visti come una griglia 4×4, vengono ruotati riga per
  riga;
- `mix_columns`: ogni colonna viene mescolata con somme e prodotti fatti con
  un'aritmetica particolare, quella del campo finito GF(2^8^);
- `add_round_key`: XOR con una chiave diversa per ogni giro, ricavata da
  quella iniziale da `aes_key_expansion`.

**Come si controlla.** In due modi. Lo standard (FIPS-197) pubblica un esempio
con chiave, testo e risultato: il programma lo rifà e confronta
(`kat: OK`; *kat* sta per *known-answer test*). Poi cifra un messaggio di 64
byte in modalità **CBC**, dove ogni blocco dipende dal precedente, lo decifra e
verifica di ritrovare l'originale (`cbc roundtrip: OK`).

**Perché è interessante per ASPIS.** Le tabelle vengono calcolate all'avvio e
messe in array globali modificabili, quindi ASPIS deve duplicarle; e ci sono
molte funzioni piccole che si passano puntatori.

## FFT: le frequenze di un segnale {#fft}

**Cosa fa.** Un segnale, per esempio un suono, è una somma di oscillazioni. La
**trasformata di Fourier** dice quali frequenze contiene e quanto sono forti.
La **FFT** (*Fast Fourier Transform*) la calcola in fretta: circa N·log N
operazioni invece di N².

Il programma si costruisce da solo un segnale di 256 campioni, somma di tre
oscillazioni di frequenza 5, 12 e 40 e di un piccolo rumore, e poi le ritrova.

![L'operazione di base della FFT, detta *farfalla*.](figure/farfalla.svg)

L'idea dell'algoritmo (di Cooley e Tukey) è spezzare il problema a metà, poi
ancora a metà, fino a coppie di numeri. Prima si riordinano i campioni
(`bit_reverse`), poi si ripete la stessa operazione, la *farfalla*, in otto
passate (256 = 2^8^). I fattori `w` sono seni e coseni calcolati una volta sola
all'inizio (`init_twiddles`).

**Come si controlla.** In tre modi: le tre frequenze più forti devono essere 5,
12 e 40; l'energia calcolata sul segnale e sulle frequenze deve coincidere (è
il **teorema di Parseval**); la trasformata inversa deve ridare il segnale di
partenza con un errore sotto 10^-9^.

**Perché è interessante per ASPIS.** Lavora con numeri `double`, che stanno in
registri diversi da quelli generali, e chiama funzioni della libreria
matematica (`sin`, `cos`, `sqrt`), che ASPIS non può duplicare.

## Huffman: la compressione {#huffman}

**Cosa fa.** In un testo normale ogni lettera occupa 8 bit. La **codifica di
Huffman** dà codici corti alle lettere frequenti e lunghi a quelle rare, così
il totale si accorcia. È uno dei pezzi di ZIP e di JPEG.

![L'albero di Huffman per la parola "abracadabra". Il codice di una lettera è la strada per raggiungerla: 0 a sinistra, 1 a destra.](figure/huffman.svg)

Si costruisce così: si contano le lettere, poi si uniscono ripetutamente i due
gruppi meno frequenti, finché resta un albero solo. Nel programma i gruppi in
attesa stanno in un **heap**, una struttura che dà sempre il più piccolo
(`heap_push`, `heap_pop`), e i codici si assegnano con una visita ricorsiva
dell'albero (`assign_codes`).

**Come si controlla.** Comprime un testo di 430 caratteri, lo decomprime e
verifica che sia identico (`roundtrip: OK`). Stampa anche quanto ha
risparmiato: da 430 a 229 byte.

**Perché è interessante per ASPIS.** È pieno di bivi che dipendono dai dati:
quando fermarsi nell'heap, a destra o a sinistra nell'albero. Senza
protezione, il 90% dei salti invertiti ne rovina il risultato.

## PID: il controllo di un motore {#pid}

**Cosa fa.** Simula un motore elettrico e il controllore che lo tiene alla
velocità voluta. È lo stesso principio del *cruise control*: misuro la velocità,
la confronto con quella desiderata, correggo.

![Il ciclo di controllo simulato da `pid_control.c`.](figure/pid.svg)

Il controllore si chiama **PID** perché la correzione è la somma di tre parti:

- **P**, proporzionale all'errore di adesso;
- **I**, l'integrale: l'errore accumulato nel tempo. Toglie gli scarti che
  la parte P da sola non annullerebbe;
- **D**, la derivata: quanto in fretta sta cambiando la velocità. Smorza le
  oscillazioni.

Il programma simula 2000 passi da 10 millisecondi. La velocità voluta cambia a
gradini (10, 25, 5, 15 rad/s) e fra i passi 1200 e 1300 una coppia esterna
frena il motore. La tensione è limitata a ±24 volt; quando è al limite,
l'integrale si aggiorna solo se aiuta a uscirne (*anti-windup*), altrimenti
continuerebbe a crescere a vuoto.

**Come si controlla.** Alla fine la velocità deve essere arrivata a quella
voluta, con uno scarto massimo di 0,1.

**Perché è interessante per ASPIS.** È il tipico programma da
microcontrollore: numeri `float` e uno stato che si aggiorna a ogni passo, dove
un errore può essere riassorbito oppure restare per sempre.

::: {.attenzione}
La funzione `load_at`, che dà il disturbo, tornerà nei risultati: è una riga
sola, `return (k >= 1200 && k < 1300) ? 1.5f : 0.0f;`, ed è responsabile di
tutte le SDC rimaste a RASM.
:::

## Perché non stampano mai con `%s`

In cima a ogni file un commento spiega che i risultati si stampano solo con
stringhe scritte direttamente nel codice. Nella prima versione c'era
`printf("%s\n", ok ? "SUCCESS" : "FAIL")`; ora c'è
`if (ok) printf("SUCCESS\n"); else printf("FAIL\n");`. L'output è identico, ma
la prima forma, con EDDI, faceva andare in crash il programma. Il perché è
nella sezione [[bug-eddi]].

## Due frasi per ciascuna

- **AES**: cifra e decifra con la chiave a 128 bit. Si controlla con l'esempio
  ufficiale dello standard e ricifrando avanti e indietro un messaggio.
- **FFT**: trova le frequenze contenute in un segnale. Si controlla ritrovando
  quelle che ci abbiamo messo e ricostruendo il segnale.
- **Huffman**: comprime un testo con codici più corti per le lettere più
  frequenti. Si controlla decomprimendo.
- **PID**: tiene un motore simulato alla velocità voluta, nonostante un
  disturbo. Si controlla che alla fine ci arrivi.

::: {.domande}
1. Perché i programmi non leggono niente dalla tastiera o da un file?
2. A cosa serve il *known-answer test* di AES, se poi il programma decifra
   comunque il messaggio?
3. Con i codici della figura, come si scrive la parola "cab"? Quanti bit
   occupa?
4. Che cosa succederebbe senza l'*anti-windup* mentre la tensione è al limite?
:::
