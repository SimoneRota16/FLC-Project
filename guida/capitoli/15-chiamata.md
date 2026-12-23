# Parte IV. Presentare e discutere {.parte .unnumbered}

# La chiamata con i supervisori {#chiamata}

::: {.breve}
- Circa 15 minuti di presentazione, poi le domande. Le 17 slide sono pronte: in
  inglese, con le note in italiano per chi parla.
- I supervisori **sviluppano ASPIS**: non spiegate loro come funziona EDDI.
  Raccontate cosa avete fatto, cosa avete trovato e come ve ne siete accorti.
- La parte che li interesserà di più sono i due bug.
- Alla fine fate le vostre **tre domande** e segnatevi le risposte.
:::

## Prima di cominciare

- **Le slide** sono qui: <https://claude.ai/artifact/R4PFNt1VCATSuovbDMCFzV>. Per
  ora sono private: le apre solo l'account claude.ai con cui sono state create.
- **Condividete lo schermo, non il link.** Chi apre la presentazione vede anche
  le note in italiano. Voi le leggete nella modalità presentatore.
- **La lingua.** Slide e report sono in inglese; i supervisori vi hanno scritto
  in italiano, quindi chiedete all'inizio quale preferiscono.
- **Chi parla.** Uno presenta le slide 1-6 (progetto, applicazioni, test, bug di
  EDDI), l'altro le 7-13 (iniezione, risultati, bug di RASM), le ultime quattro
  insieme. Ma ognuno deve saper rispondere anche sulla metà dell'altro.

## Slide per slide

| Slide | Il messaggio | I numeri |
|---|---|---|
| 1-2. Titolo, obiettivi | la proposta chiedeva di proteggere, verificare, integrare: abbiamo fatto tutte e tre le cose | 4 applicazioni, 28.000 guasti, 2 bug |
| 3. ASPIS | mezzo minuto, solo per mostrare che sappiamo come funziona | |
| 4. Le applicazioni | piccole ma realistiche, si controllano da sole | meno di un milione di istruzioni l'una |
| 5. Compatibilità | all'inizio metà delle combinazioni andava in crash, ora passano tutte | da 100 a 220 su 220 |
| 6. Bug di EDDI | dopo una `printf`, EDDI scrive dentro una stringa costante | 120 combinazioni su 220 |
| 7. L'iniezione | valgrind conta le istruzioni, gdb ferma il programma e provoca il guasto | |
| 8. La campagna | sei configurazioni a confronto, a parità di tutto il resto | 4 × 6 × 2 × 500 = 24.000, più 4000 |
| 9. Il costo | duplicare costa molto, le firme meno | EDDI 3,74x, CFCSS 1,65x, RASM 2,33x, EDDI+RASM 5,95x |
| 10. Bit-flip nei registri | con EDDI non abbiamo visto nessuna SDC | da 2,11% a 0 su 2000 (meno dello 0,19%) |
| 11. Salti invertiti | solo RASM vede i salti sbagliati del programma | da 79,3% a 0,70% |
| 12-13. Bug di RASM | aggiungere EDDI peggiorava RASM; una riga corretta | da 9,70% a 0 su 2000; costo +13% |
| 14. Integrazione | due patch e un bug report, **non ancora inviati** | le tre domande |
| 15. Limiti | ditelo voi, prima che ve lo chiedano | |
| 16. Uso dell'IA | dichiarato, come avevano chiesto | |
| 17. Fine | chiedete se vogliono altro nel report | |

## Come raccontare i due bug

Sempre nello stesso ordine: **che cosa abbiamo visto, come l'abbiamo trovato,
perché succedeva, che cosa abbiamo fatto**. Mezzo minuto a testa.

> **EDDI.** I nostri quattro programmi andavano in crash con EDDI. Con gdb abbiamo
> visto che il crash era sempre una scrittura di 8 byte subito dopo una `printf`.
> EDDI ricopia i dati passati alla funzione dall'originale alla copia, ma qui
> originale e copia sono la stessa stringa costante, in memoria di sola lettura.
> L'abbiamo ridotto a cinque righe, descritto in un bug report ed evitato nei
> programmi.

> **RASM.** I test passavano tutti, ma i numeri non tornavano: EDDI+RASM lasciava
> passare il 9,7% di errori, RASM da solo lo 0,7%. Abbiamo guardato dove finivano
> i salti sbagliati: sempre in blocchi in cui RASM riscriveva la firma invece di
> controllarla. Erano i `VerificationBB`, esclusi apposta dal controllo; solo che
> `simplifycfg` li fonde con i blocchi del programma. Ora vengono controllati, e
> gli errori sono scesi a zero su 2000.

::: {.attenzione}
Quell'eccezione l'ha aggiunta Davide Baroffio, uno dei due supervisori. Non è un
problema: trovare cose così è lo scopo del progetto. Raccontatela con i numeri,
senza parlare di "errore vostro", e chiedete se il motivo era il costo dei
controlli: è la cosa che noi non sappiamo.
:::

## Lista di controllo

- [ ] Abbiamo provato la presentazione ad alta voce, con il cronometro, almeno due
  volte, scambiandoci anche le parti.
- [ ] Rispondiamo senza guardare alle domande con la stella del capitolo
  [[orale]].
- [ ] Sappiamo disegnare su un foglio l'esempio delle firme di RASM (sezione
  [[rasm]]).
- [ ] Abbiamo aperto: le slide, il report in PDF, la patch 0001 e
  `bug_report.md`.
- [ ] Abbiamo una copia delle slide in PDF, se il sito non si aprisse.
- [ ] Abbiamo controllato se ASPIS è cambiato: il 23 dicembre questo comando
  rispondeva `b66a090…` per `master` e `8c33a30…` per `fix-eddi`.

```bash
git ls-remote https://github.com/HEAPLab/ASPIS master fix-eddi
```

## Dopo la chiamata

- **Se chiedono modifiche al report**: si cambia `ASPIS-Project/report/report.md`
  e si ricostruisce il PDF con `python3 report/build.py`.
- **Se vogliono le patch o la issue**: i passi sono nel capitolo
  [[integrazione]]. Prima decidete con quale nome ed e-mail.
- **Se vogliono altre applicazioni**: si aggiunge il programma con le regole del
  capitolo [[app]], la sua voce in `tests.toml` e si rilanciano i test (capitolo
  [[test]]).
