# La verifica dei fatti {#verifica .appendice}

Report, guida, slide e README sono stati ricontrollati due volte: il 31 ottobre
2026, con ASPIS installato, e il 23 dicembre 2026, su una macchina senza ASPIS.
Qui trovate che cosa è stato controllato, che cosa era sbagliato e che cosa resta
aperto.

## Che cosa è stato controllato

| Che cosa | Come | Quando |
|---|---|---|
| tutti i numeri di report, guida e slide | ricalcolati dai dati grezzi con `guida/verifica_numeri.py`, che non usa il codice del report | dicembre |
| le 2860 prove dei test di compatibilità | rilette dai log | dicembre |
| le affermazioni sul codice di ASPIS | rilette nei sorgenti di `b66a090` e nella storia dei commit | dicembre |
| le due patch | applicate a una copia pulita di ASPIS, senza conflitti | dicembre |
| lo stato di ASPIS (`master`, `fix-eddi`, pull request) | letto dal repository pubblico | dicembre |
| le quattro applicazioni | compilate senza ASPIS: finiscono con `SUCCESS` | dicembre |
| gli 11 esperimenti del laboratorio | eseguiti: danno il risultato scritto nella guida | dicembre |
| articoli citati ed episodio belga | cataloghi bibliografici e documenti della Camera belga | dicembre |
| il bug di EDDI | riproduttore compilato con tutte le varianti | ottobre |
| i punti delle SDC (le 194 e le 14) e la quota di salti dei controlli | `sdc_sites.py` e `check_jumps.py` sugli eseguibili | ottobre |
| il metodo di iniezione | conteggi di valgrind uguali a quelli di un iniettore scritto da noi; 30 esperimenti ripetuti con lo stesso esito; un ciclo infinito riconosciuto come *hang* | ottobre |

## Che cosa era sbagliato

Sono errori delle versioni precedenti dei documenti, ora corretti. Se avete in
giro una vecchia copia del report o della guida, buttatela.

| C'era scritto | È giusto |
|---|---|
| l'eccezione in RASM serviva per i blocchi di RASM stesso e prendeva per sbaglio quelli di EDDI | è stata aggiunta apposta per i blocchi di EDDI; diventa un problema perché `simplifycfg` li fonde con quelli del programma |
| "EDDI elimina le SDC nei registri" | non ne abbiamo osservate su 2000: meno dello 0,19% |
| EDDI inserisce 1283 controlli | 1283 confronti; un controllo può contenerne più di uno |
| i costi di EDDI e delle firme si sommano | insieme costano più della somma |
| EDDI e CFCSS proteggono in parte dai salti invertiti | sui salti del programma non proteggono: 79% e 77% di SDC, come senza protezione |
| una firma vede solo i guasti che cambiano il percorso | vede anche quelli che colpiscono la firma stessa |
| le firme di RASM sono casuali | negli articoli sì; in ASPIS sono numeri progressivi |
| l'89% dei crash viene da `rsp` e `rbp` | l'88% (253 su 286) |
| l'IA ha compilato LLVM e ASPIS | LLVM è stato scaricato già compilato; compilato solo ASPIS |

## Che cosa resta aperto

- **Rifare tutto da zero.** A dicembre LLVM e ASPIS non erano installati: i comandi
  della seconda parte del capitolo [[rifare]] sono quelli usati a ottobre, non
  rieseguiti.
- **Il bug di EDDI nel ramo `fix-eddi`.** Non sappiamo se c'è ancora.
- **Il motivo dell'eccezione in RASM.** Il commit dice che cosa fa, non perché.
- **Le 5 SDC rimaste con EDDI e una tecnica a firme.** Sappiamo quale registro è
  stato colpito; non abbiamo seguito passo per passo che cosa è successo dopo.
