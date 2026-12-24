# La verifica dei fatti {#verifica .appendice}

Report, guida, slide e README sono stati ricontrollati tre volte: il 31 ottobre
2026; il 23 dicembre, rileggendo tutto da capo; il 24 dicembre, **reinstallando LLVM
e ASPIS su una macchina nuova e rifacendo tutte le prove**. Qui trovate com'è andata,
che cosa resta aperto e che cosa era sbagliato.

## Le prove rifatte da zero {#rifatte}

| Prova | Nel report | Rifatta il 24 dicembre |
|---|---|---|
| test su ASPIS com'è | 2673 passati, 33 falliti, 154 saltati | uguali, uno per uno |
| test con le nostre patch | 2673 passati, 33 falliti, 154 saltati | uguali, uno per uno |
| prima versione dei programmi | 100 passati su 220 | uguali, uno per uno |
| riproduttore del bug di EDDI | crash con EDDI, sEDDI e FDSC | crash negli stessi casi |
| istruzioni eseguite dai 24 programmi | tabella dei costi | uguali, tutte |
| campagna, 24.000 guasti | 2788 SDC | 2783 SDC |
| senza la correzione di RASM, 4000 guasti | 197 SDC | 197 SDC |
| bug di RASM sul ramo `fix-eddi`, 1000 salti invertiti | prova nuova | 95 SDC senza la nostra patch, 0 con la patch |

SDC per configurazione, prima e dopo aver rifatto la campagna (circa 2000 guasti per
casella):

| | Bit-flip, report | Bit-flip, rifatta | Salti, report | Salti, rifatta |
|---|---:|---:|---:|---:|
| baseline | 42 | 43 | 1586 | 1586 |
| EDDI | 0 | 0 | 375 | 375 |
| CFCSS | 15 | 13 | 581 | 581 |
| RASM | 16 | 14 | 14 | 14 |
| EDDI+CFCSS | 1 | 1 | 154 | 154 |
| EDDI+RASM | 4 | 2 | 0 | 0 |
| EDDI+RASM, senza la correzione | 3 | 3 | 194 | 194 |

Le conclusioni restano tutte uguali. Le poche differenze vengono dai due motivi
spiegati nella sezione [[da-zero]]:

- almeno 7 dei 12 programmi con EDDI sono venuti un po' diversi, e 2506 guasti su
  24.000 sono caduti in un altro punto;
- gli altri 21.494 esperimenti erano identici, e solo 31 sono finiti in un altro
  modo: tutti guasti in `rbp` o `rsp`.

I dati della seconda campagna sono in `results/fault_injection/repeat/`, e
`guida/verifica_numeri.py` rifà il confronto.

## Che cosa resta aperto

- **Il motivo dell'eccezione in RASM.** Il commit dice che cosa fa, non perché: solo
  gli autori lo sanno.
- **Il parere degli autori di ASPIS.** Nessuno di loro ha ancora visto le patch e il
  bug report.

## Che cosa è stato controllato

| Che cosa | Come |
|---|---|
| i numeri di report, guida e slide | ricalcolati dai dati grezzi con `guida/verifica_numeri.py`, che non usa il codice del report |
| tabelle e figure del report | rigenerate dai dati |
| le affermazioni sul codice di ASPIS | rilette nei sorgenti di `b66a090` e nella storia dei commit |
| gli esempi di IR di questa guida | rigenerati con ASPIS: coincidono |
| le due patch | applicate a copie pulite di `master` e di `fix-eddi`, senza conflitti |
| i punti delle SDC (le 194 e le 14) e la quota di salti dei controlli | `sdc_sites.py` e `check_jumps.py` sui nuovi eseguibili |
| le 5 SDC rimaste con EDDI e una tecnica a firme | rifatte e seguite una per una con gdb |
| il metodo di iniezione | conteggi di valgrind confrontati con un'esecuzione un'istruzione alla volta (differiscono solo per avvio e PLT); un ciclo infinito riconosciuto come *hang* |
| applicazioni e laboratorio | compilati ed eseguiti: danno i risultati scritti nella guida |
| articoli citati ed episodio belga | cataloghi bibliografici e documenti della Camera belga |

## Che cosa era sbagliato

Sono errori delle versioni precedenti dei documenti, ora corretti. Se avete in
giro una vecchia copia del report o della guida, buttatela.

| C'era scritto | È giusto |
|---|---|
| l'eccezione in RASM serviva per i blocchi di RASM stesso e prendeva per sbaglio quelli di EDDI | è stata aggiunta apposta per i blocchi di EDDI; diventa un problema perché `simplifycfg` li fonde con quelli del programma |
| "EDDI elimina le SDC nei registri" | non ne abbiamo osservate su 2000: meno dello 0,19% |
| due delle SDC rimaste con EDDI avevano colpito un argomento già controllato | hanno colpito una costante, che non ha una copia e viene caricata una volta sola |
| EDDI e CFCSS proteggono in parte dai salti invertiti | sui salti del programma non proteggono: 79% e 77% di SDC, come senza protezione |
| i costi di EDDI e delle firme si sommano | insieme costano più della somma |
| EDDI inserisce 1283 controlli | 1283 confronti; un controllo può contenerne più di uno |
| una firma vede solo i guasti che cambiano il percorso | vede anche quelli che colpiscono la firma stessa |
| le firme di RASM sono casuali | negli articoli sì; in ASPIS sono numeri progressivi |
| l'89% dei crash viene da `rsp` e `rbp` | l'88% (253 su 286) |
| rifacendo la campagna con gli stessi eseguibili si ottengono gli stessi esiti | quasi: un guasto in `rbp` può finire diversamente se lo stack è in un altro punto |
| per provare il programma protetto si lancia `./aes128` | sta nella cartella data a `--build-dir`: `/tmp/aes/aes128` |
| per i nostri test su ASPIS non modificato basta aggiungere `flc_tests.toml` | servono anche i sorgenti: si applica solo la patch 0002 |
| l'eccezione in RASM c'è in tutti i rami di ASPIS | in tutti quelli dal 2025 in poi |
| l'IA ha compilato LLVM e ASPIS | LLVM è stato scaricato già compilato; compilato solo ASPIS |
