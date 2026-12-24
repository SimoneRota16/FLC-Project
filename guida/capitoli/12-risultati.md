# I risultati, spiegati {#risultati}

::: {.breve}
- **Costo**: EDDI fa eseguire 3,7 volte le istruzioni; EDDI con RASM quasi 6
  volte.
- **Bit invertiti nei registri**: senza protezione il 2,11% produce una SDC; con
  EDDI nessuna su 2000.
- **Salti invertiti**: senza protezione il 79% produce una SDC. RASM ne lascia
  passare lo 0,7%, EDDI e CFCSS molti di più. Con EDDI e RASM insieme non ne
  abbiamo vista nessuna, su 2000 guasti.
- La percentuale da guardare è sempre quella delle **SDC**.
:::

## Quanto costa la protezione {#costo}

![Costo rispetto al programma senza protezioni (media geometrica delle quattro applicazioni).](figure/costo.svg)

- **EDDI** esegue 3,74 volte le istruzioni: ogni istruzione due volte, più i
  confronti e i loro salti. Fra le applicazioni si va da 3,56 a 4,12 volte.
- **Le firme costano meno**: 1,65 volte CFCSS e 2,33 RASM. RASM costa di più
  perché aggiorna la firma due volte per blocco, all'ingresso e all'uscita.
- **Insieme costano più della somma**: 5,46 volte (EDDI+CFCSS) e 5,95 volte
  (EDDI+RASM). Il motivo è che le firme proteggono anche i tanti blocchi creati
  da EDDI.
- **Il codice cresce più dell'esecuzione** (9,27 volte con EDDI). Ogni funzione
  finisce nell'eseguibile in più versioni (`f`, `f_ret`, `f_dup`, `f_ret_dup`),
  anche se poi se ne usa una sola.

Misuriamo le istruzioni eseguite e non il tempo perché i programmi durano pochi
millesimi di secondo: troppo poco per un cronometro, mentre il conto delle
istruzioni è esatto.

## Bit invertiti nei registri {#registri}

![SDC sui bit-flip nei registri. Più il punto è a sinistra, meglio è; la linea è l'intervallo di confidenza al 95%.](figure/sdc-registri.svg)

| Configurazione | masked | rilevati (dati) | rilevati (firme) | crash | **SDC** | intervallo |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 83,6% | – | – | 14,3% | **2,11%** | 1,56–2,83 |
| EDDI | 83,3% | 2,9% | – | 13,9% | **0,00%** | 0,00–0,19 |
| CFCSS | 85,1% | – | 3,0% | 11,1% | **0,75%** | 0,46–1,24 |
| RASM | 85,4% | – | 2,8% | 11,0% | **0,80%** | 0,49–1,30 |
| EDDI+CFCSS | 83,7% | 1,3% | 2,3% | 12,7% | **0,05%** | 0,01–0,28 |
| EDDI+RASM | 83,8% | 1,9% | 1,6% | 12,6% | **0,20%** | 0,08–0,51 |

(Circa 2000 guasti per riga. C'è stato un solo *hang*, con CFCSS.)

**Come si legge una riga.** Con EDDI, su 100 bit-flip circa 83 non hanno avuto
nessun effetto, 3 li ha fermati un controllo, 14 hanno mandato in crash il
programma. Nessuno ha prodotto un risultato sbagliato in silenzio.

**Perché quasi tutti i guasti non fanno niente?** Perché in un dato istante la
maggior parte dei registri non contiene niente di utile. In questi programmi,
compilati senza ottimizzazioni, `rbx` e i registri da `r8` a `r15` si usano
pochissimo: più della metà dei guasti (il 54%) è caduta lì, senza nessun
effetto.

**Perché i crash?** Nella baseline l'88% viene da `rsp` e `rbp`, i due
puntatori allo stack. Cambiarne un bit vuol dire andare a leggere le variabili
nel posto sbagliato, spesso fuori dalla memoria del programma. È l'esperimento
3 del laboratorio.

**EDDI funziona.** Zero SDC su 2000. I suoi controlli scattano solo nel 2,9% dei
casi, ma sono i casi pericolosi: un valore sbagliato viene fermato prima di
essere scritto, passato a una funzione o usato per decidere un salto.

**Ma non è perfetto.** Tre indizi, tutti e tre onesti da raccontare:

1. l'intervallo arriva allo 0,19%: con 2000 guasti non possiamo dire di più;
2. in una campagna precedente, con 4000 guasti e un altro sistema di iniezione,
   EDDI ne aveva lasciate passare 8 (lo 0,20%);
3. in EDDI+CFCSS e EDDI+RASM, dove EDDI c'è, sono rimaste 1 e 4 SDC. Le abbiamo
   seguite una per una con gdb: in tutte e cinque il guasto ha cambiato **le due
   copie insieme**, e un confronto fra due copie uguali non si accorge di niente.

::: {.approfondire}
**Come fa un solo bit a cambiare due copie?** *Tre volte ha colpito `rbp`*, da cui si
raggiungono tutte le variabili locali, originali e copie. In `pid_control` si è
invertito il bit 20: `rbp` punta un megabyte più in basso, in una parte dello stack mai
usata, piena di zeri. EDDI confronta le
due copie di ogni variabile, trova 0 e 0 e va avanti. RASM aveva la firma nella
stessa zona, ma quel blocco finisce con un controllo di EDDI, e lì la firma si
riscrive con una costante (sezione [[rasm]]): torna giusta da sola. Il contatore del
ciclo ora vale 0, quindi la simulazione ricomincia da capo e il risultato è sbagliato.

*Due volte ha colpito `r8`*, in AES, mentre conteneva una **costante** da passare a
una funzione: un 9 è diventato 13, un 11 è diventato 75. Una costante non ha una copia.
Il back-end la carica in `r8` una volta sola e da lì la ricopia nel registro della
seconda copia del parametro: il guasto è arrivato in mezzo, e le due copie sono
sbagliate allo stesso modo.

*È colpa delle firme?* No. Abbiamo provocato gli stessi cinque guasti nei programmi
protetti solo con EDDI: quattro danno una SDC anche lì, il quinto un crash.
:::

**Le firme da sole aiutano poco** (0,75% e 0,80%). Una firma non vede un valore
sbagliato. Vede i guasti che cambiano il percorso e quelli che colpiscono la
firma stessa: più della metà dei suoi rilevamenti sono guasti in `rbp`,
attraverso il quale la firma viene letta dallo stack.

::: {.attenzione}
**Le percentuali sono per guasto, non per esecuzione.** Un programma protetto
dura di più, quindi in una esecuzione riceve più guasti. Per tenerne conto si
moltiplica la percentuale di SDC per il costo:

| | SDC per guasto | × costo | = rischio per esecuzione |
|---|---:|---:|---:|
| baseline | 2,11% | 1,00 | 2,11 |
| CFCSS | 0,75% | 1,65 | 1,24 |
| RASM | 0,80% | 2,33 | **1,87** |
| EDDI | meno di 0,19% | 3,74 | **meno di 0,72** |

Contro i guasti nei registri, RASM da solo non serve quasi a niente: ne lascia
passare meno in percentuale, ma ne riceve di più. EDDI resta conveniente. È una
domanda da supervisore: tenetela pronta.
:::

## Salti invertiti {#salti}

![Esito dei salti invertiti, su 2000 guasti per configurazione. In rosso le SDC.](figure/esiti-salti.svg)

**Senza protezione è il guasto peggiore**: il 79,3% rovina il risultato. Un
ciclo che finisce un giro prima, un ramo preso al posto dell'altro, e il
risultato è sbagliato quasi sempre.

**EDDI ne rileva il 77,2%. Ma come, se non vede i salti sbagliati?** Il trucco è
nella domanda "quali salti?". EDDI riempie il programma di controlli, e ogni
controllo finisce con un salto condizionale. Nei programmi protetti con EDDI il
**76,3%** dei salti eseguiti appartiene ai controlli. Se invertiamo uno di
quelli, il programma finisce dritto nel gestore d'errore: "rilevato", ma non
c'era niente da proteggere.

Per capire quanto EDDI protegge davvero bisogna guardare solo i salti **del
programma**, che sono il restante 23,7%. Il conto è semplice:

| | SDC in tutto | salti del programma | SDC sui salti del programma |
|---|---:|---:|---:|
| baseline | 79,3% | 100% | 79% |
| EDDI | 18,75% | 23,7% | 18,75 / 0,237 = **79%** |
| CFCSS | 29,05% | 37,6% | 29,05 / 0,376 = **77%** |

Sui salti del programma EDDI e CFCSS lasciano passare **quanto la baseline**:
non danno nessuna protezione. È quello che la teoria prevedeva (sezione
[[chi-vede]]) e che avete visto negli esperimenti 6 e 8.

**RASM ne rileva il 99,3%**, e questa volta il merito è suo: la firma dipende
dalla condizione, quindi si accorge anche dei salti del programma.

**Le 14 SDC rimaste a RASM** vengono tutte dallo stesso punto, in
`pid_control`:

```c
static float load_at(int k) {
    return (k >= 1200 && k < 1300) ? 1.5f : 0.0f;
}
```

Quando arriva a RASM questa funzione è un solo blocco: il `? :` è una `select`,
non un salto, e RASM non ha niente da proteggere. Ma poi il **back-end**, che
senza ottimizzazioni non ha un'istruzione comoda per scegliere fra due `float`,
la traduce con un `jne`: un salto vero, nato dopo tutte le protezioni. Nessuna
tecnica che lavora sull'IR può vederlo.

**EDDI e RASM insieme: zero SDC su 2000.** Si coprono a vicenda. RASM vede i
salti del programma; EDDI vede anche quello di `load_at`, perché duplica la
`select`: i salti diventano due, uno per copia, e se ne sbaglia uno solo le due
copie sono diverse.

::: {.approfondire}
**La tabella completa** (2000 guasti per riga, nessun *hang*):

| Configurazione | masked | rilevati (dati) | rilevati (firme) | crash | **SDC** | intervallo |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 20,7% | – | – | 0,0% | **79,30%** | 77,47–81,02 |
| EDDI | 4,1% | 77,2% | – | 0,0% | **18,75%** | 17,10–20,52 |
| CFCSS | 8,5% | – | 62,5% | 0,1% | **29,05%** | 27,10–31,08 |
| RASM | 0,0% | – | 99,3% | 0,0% | **0,70%** | 0,42–1,17 |
| EDDI+CFCSS | 2,5% | 36,3% | 53,5% | 0,0% | **7,70%** | 6,61–8,95 |
| EDDI+RASM | 0,0% | 32,9% | 67,1% | 0,0% | **0,00%** | 0,00–0,19 |

La quota di salti che appartiene ai controlli (76,3% EDDI, 62,4% CFCSS, 67,4%
RASM) la calcola `fault_injection/check_jumps.py` dalle golden run.
:::

## Il bug di RASM nei numeri {#bug-numeri}

| EDDI+RASM | SDC prima | SDC dopo | rilevati dalle firme, prima | dopo |
|---|---:|---:|---:|---:|
| salti invertiti | **9,70%** | **0,00%** | 36,4% | 67,1% |
| bit-flip nei registri | 0,15% | 0,20% | 0,4% | 1,6% |

Prima della correzione EDDI+RASM lasciava 194 SDC su 2000 salti invertiti,
contro le 14 di RASM da solo. Dopo, nessuna. Sui registri non cambia niente (3
casi contro 4: è il caso).

## Una applicazione alla volta

SDC sui salti invertiti, in percentuale (500 guasti per casella):

| Applicazione | baseline | EDDI | CFCSS | RASM | EDDI+CFCSS | EDDI+RASM |
|---|---:|---:|---:|---:|---:|---:|
| aes128 | 88,8 | 21,8 | 31,0 | 0,0 | 8,6 | 0,0 |
| fft | 68,4 | 13,6 | 26,2 | 0,0 | 4,6 | 0,0 |
| huffman | 90,0 | 24,6 | 30,0 | 0,0 | 9,4 | 0,0 |
| pid_control | 70,0 | 15,0 | 29,0 | 2,8 | 8,2 | 0,0 |

I programmi hanno sensibilità diverse (dal 68% di `fft` al 90% di `huffman`), ma
le protezioni si comportano allo stesso modo in tutti. L'unica eccezione è il
2,8% di RASM in `pid_control`: è `load_at`. Sui bit-flip nei registri le quattro
applicazioni sono molto simili: fra il 2,0% e il 2,2% di SDC senza protezione,
nessuna osservata con EDDI.

## Il messaggio da portare a casa {#messaggio}

1. **Fare i conti due volte protegge bene i dati**: con EDDI nessuna SDC su 2000
   bit-flip, contro il 2,11%. Costa 3,7 volte le istruzioni e non vede i salti
   andati dalla parte sbagliata.
2. **Le firme servono contro i salti sbagliati solo se dipendono dalla
   condizione.** RASM sì (0,7% di SDC), CFCSS no.
3. **Insieme danno la protezione migliore**, ma solo se le due trasformazioni
   collaborano: il bug di RASM faceva sì che si ostacolassero.
4. **Provare che un programma funziona non dimostra che sia protetto.** Il bug
   di RASM superava tutti i test; l'ha trovato la fault injection.

::: {.domande}
1. Perché EDDI "rileva" il 77% dei salti invertiti, se non è capace di vedere un
   salto andato dalla parte sbagliata?
2. Da dove vengono le 14 SDC di RASM, e perché EDDI+RASM non le ha?
3. RASM da solo abbassa le SDC sui registri dal 2,11% allo 0,80%. Perché è un
   miglioramento più piccolo di quanto sembra?
4. Perché aggiungere RASM a EDDI costa più di quanto RASM costa da solo?
:::
