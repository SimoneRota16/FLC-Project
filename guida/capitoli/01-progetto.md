# Parte I. I concetti {.parte .unnumbered}

# Il progetto in cinque minuti {#progetto}

::: {.breve}
- Una particella può cambiare un bit dentro un processore. Il programma va
  avanti e può dare un risultato sbagliato senza che nessuno se ne accorga.
- **ASPIS** è un insieme di trasformazioni del compilatore: aggiunge al
  programma dei controlli, così il programma si accorge del guasto da solo.
- Abbiamo protetto quattro programmi con ASPIS, controllato che facciano
  ancora la cosa giusta e provocato **28.000 guasti** per misurare quanto la
  protezione serve.
- Strada facendo abbiamo trovato **due bug di ASPIS**: uno l'abbiamo descritto
  e aggirato, l'altro l'abbiamo corretto.
:::

## Il problema

Nel 2003, alle elezioni belghe, una macchina per il voto elettronico di
Schaerbeek diede a un candidato 4096 voti di troppo. 4096 è 2^12^: basta che
un solo bit passi da 0 a 1. Gli esperti incaricati di indagare conclusero che
probabilmente era andata proprio così: un bit della memoria si era invertito
da solo.

Succede davvero: una particella che attraversa un chip può depositare
abbastanza carica da cambiare un bit. L'hardware non si rompe e il programma
non si ferma. Semplicemente, da quel momento un valore è sbagliato. È un
problema raro su un singolo computer, ma serio per chi ne ha tanti, o per chi
non si può permettere di sbagliare: satelliti, aerei, treni, automobili,
apparecchi medici.

## L'idea della soluzione

Si può comprare hardware speciale, oppure si può trasformare il programma in
modo che si controlli da solo. Le idee sono due, e tutto il progetto ruota
intorno a queste:

- **fare i conti due volte** e confrontare i risultati. Se un bit cambia in
  una delle due copie, le copie non coincidono più. È la tecnica **EDDI**;
- **controllare la strada**. Ogni pezzo di programma ha un numero, la sua
  *firma*, e a ogni passaggio si verifica di essere arrivati lì da un punto
  sensato. Sono le tecniche **CFCSS** e **RASM**.

Farlo a mano sarebbe lungo e pieno di errori. **ASPIS**, sviluppato al
Politecnico, lo fa fare al compilatore: voi scrivete un normale programma C,
lui produce un eseguibile con le protezioni dentro.

## Cosa chiedeva la proposta

Il progetto «Harden a C application with ASPIS» (supervisori Davide Baroffio
ed Emilio Corigliano, del gruppo HEAPLab) ha tre obiettivi:

1. **proteggere applicazioni C con ASPIS**;
2. **verificare la protezione con la fault injection**, cioè provocando dei
   guasti artificiali nel programma in esecuzione e guardando cosa succede;
3. **integrare le applicazioni in ASPIS** come test di regressione, così che
   ogni modifica futura di ASPIS venga provata anche su di esse.

I supervisori hanno anche scritto (file `Buongiorno,.txt` nella radice del
repository) che si può usare l'intelligenza artificiale anche per tutto il
progetto, purché nel report si dichiari se e per cosa la si è usata; che il
numero di programmi da proteggere dipende dalla loro complessità; e che alla
fine ci sarà una chiamata in cui spiegare il lavoro.

## Cosa è stato fatto {#fatto}

![Il progetto in una figura. I test di compatibilità e la fault injection rispondono a due domande diverse, e ognuno dei due ha trovato un bug di ASPIS.](figure/mappa.svg)

- **Quattro applicazioni** scritte apposta, piccole e capaci di controllare da
  sole il proprio risultato: cifratura AES, trasformata di Fourier (FFT),
  compressione di Huffman, controllo di velocità di un motore (PID).
- **Test di compatibilità** con il sistema di test di ASPIS, che prova ogni
  programma con 55 combinazioni di tecniche. All'inizio funzionavano 100
  combinazioni su 220; ora tutte e 220.
- **Fault injection**: 28.000 esperimenti. In ognuno un debugger (gdb) ferma
  il programma in un istante a caso, provoca un guasto e lo lascia
  proseguire; poi si guarda com'è finita.
- **Due bug trovati**. Quello di **EDDI** faceva andare in crash i programmi
  protetti: l'abbiamo isolato in un programma di cinque righe, descritto in un
  *bug report* ed evitato nelle applicazioni. Quello di **RASM** era più
  subdolo: nessun programma falliva, ma un controllo mancava. L'abbiamo
  corretto cambiando una riga.
- **Due patch** pronte per ASPIS (la correzione di RASM e i nuovi test), non
  ancora inviate, e il **report** in inglese.

## Cosa si è scoperto

1. Fare i conti due volte (EDDI) protegge molto bene dai bit cambiati nei
   registri: nei programmi normali il 2,11% di questi guasti produce un
   risultato sbagliato senza allarmi; con EDDI non è mai successo, su 2000
   guasti. Costa però 3,7 volte le istruzioni.
2. EDDI non si accorge se il programma **prende la strada sbagliata** a un
   bivio, perché le due copie dei conti la prendono insieme. RASM se ne
   accorge (99,3% dei casi). CFCSS no: controlla che la strada esista, non che
   sia quella giusta.
3. Mettere insieme EDDI e RASM avrebbe dovuto dare il meglio dei due, e invece
   andava **peggio** di RASM da solo. Era il bug di RASM. Corretto quello, la
   combinazione non ha lasciato passare nessuno dei 2000 bivi sbagliati.

## Il repository

| Cartella o file | Contenuto |
|---|---|
| `ASPIS-Project/benchmarks/` | le quattro applicazioni |
| `ASPIS-Project/aspis-integration/` | le due patch per ASPIS, il bug report di EDDI e il programma che riproduce il bug |
| `ASPIS-Project/fault_injection/` | gli script che provocano i guasti e analizzano i risultati |
| `ASPIS-Project/results/` | i risultati dei test e dei 28.000 esperimenti |
| `ASPIS-Project/report/` | il report da consegnare |
| `guida/` | questa guida; in `guida/laboratorio/` i programmi del capitolo [[lab]] |

::: {.domande}
1. Perché un risultato sbagliato in silenzio è peggio di un programma che si
   blocca?
2. I test di compatibilità e la fault injection rispondono a due domande
   diverse: quali?
3. Quale dei due bug è stato corretto dentro ASPIS, e quale no?
:::
