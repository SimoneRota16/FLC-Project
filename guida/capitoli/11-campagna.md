# La campagna e la statistica {#campagna}

::: {.breve}
- 4 applicazioni × 6 configurazioni × 2 tipi di guasto × 500 esperimenti =
  **24.000 esperimenti**, più 4000 per misurare l'effetto del bug di RASM.
- Ogni percentuale è una **stima**, come in un sondaggio: la accompagniamo con
  un intervallo che dice quanto è precisa.
- "Zero SDC su 2000" non vuol dire "impossibile": vuol dire "con il 95% di
  confidenza, meno dello 0,19%".
:::

## Com'è composta

Le sei configurazioni sono scritte in `fault_injection/campaign.toml`:

| Nome | Opzioni di ASPIS | A cosa serve |
|---|---|---|
| `baseline` | `--no-dup --no-cfc` | il termine di paragone: nessuna protezione |
| `EDDI` | `--eddi --no-cfc` | solo protezione dei dati |
| `CFCSS` | `--no-dup --cfcss` | solo controllo del flusso, con le firme semplici |
| `RASM` | `--no-dup --rasm` | solo controllo del flusso, con le firme che dipendono dalla condizione |
| `EDDI+CFCSS` | `--eddi --cfcss` | le due famiglie insieme |
| `EDDI+RASM` | `--eddi --rasm` | le due famiglie insieme |

Un comando fa tutto:

```bash
python3 fault_injection/campaign.py fault_injection/campaign.toml
```

1. **compila** i 24 programmi (4 applicazioni × 6 configurazioni);
2. fa le **golden run** e controlla che ogni versione protetta stampi
   esattamente quello che stampa la baseline;
3. **sorteggia** e **lancia** i 500 esperimenti di ogni combinazione;
4. scrive i risultati in `results/fault_injection/`: `metrics.csv` (il costo),
   `outcomes.csv` (gli esiti contati), `raw.csv.gz` (tutti gli esperimenti).

Con 4 processori la campagna ha richiesto circa 38 minuti. Se si interrompe,
rilanciandola fa solo quello che manca.

Gli altri 4000 esperimenti sono su EDDI+RASM compilato con ASPIS **senza** la
correzione, e stanno in `results/fault_injection/before_fix/`.

## Quanto ci si può fidare di una percentuale {#intervalli}

Nella baseline 42 bit-flip su 1995 hanno prodotto una SDC: il 2,11%. Se
rifacessimo la campagna con altri 2000 guasti a caso ne otterremmo forse 38,
forse 47. La percentuale vera, quella di *tutti* i guasti possibili, non la
conosciamo: 2,11% è la nostra stima.

L'**intervallo di confidenza al 95%** dice quanto la stima è precisa. Per la
baseline va da **1,56% a 2,83%**. Il significato: se si ripetesse la campagna
tante volte, costruendo ogni volta l'intervallo in questo modo, il 95% degli
intervalli conterrebbe la percentuale vera.

| | SDC osservate | percentuale | intervallo al 95% |
|---|---:|---:|---|
| baseline, bit-flip | 42 su 1995 | 2,11% | da 1,56% a 2,83% |
| EDDI, bit-flip | 0 su 2000 | 0% | da 0% a 0,19% |
| EDDI+RASM, bit-flip | 4 su 1999 | 0,20% | da 0,08% a 0,51% |

Tre regole pratiche per leggere i risultati:

1. **Zero osservato non è zero.** Con EDDI non abbiamo visto SDC, ma la vera
   percentuale potrebbe essere, per esempio, 0,1%. Con 2000 esperimenti non
   possiamo escluderlo.
2. **Se due intervalli non si toccano**, la differenza è quasi certamente reale:
   baseline (da 1,56 in su) ed EDDI (fino a 0,19) sono davvero diverse.
3. **Se si sovrappongono**, di solito non si può dire chi è meglio: EDDI con 0 SDC
   su 2000 ed EDDI+RASM con 4 su 1999 sono, con questi dati, indistinguibili.

::: {.approfondire}
**La formula.** Quella più nota, `p ± 1,96 · sqrt(p(1-p)/n)`, con zero SDC
darebbe un intervallo di larghezza zero, cioè una certezza che non abbiamo.
Usiamo l'intervallo di **Wilson**, che funziona bene anche vicino a zero:

```text
             p + z²/2n  ±  z · sqrt( p(1-p)/n + z²/4n² )
intervallo = --------------------------------------------      z = 1,96
                           1 + z²/n
```

Con p = 0 e n = 2000 diventa `(z²/n) / (1 + z²/n)`, cioè da 0 a 3,84/2003,84 =
0,19%. È in `campaign.py`, nella funzione `wilson`.

**La media geometrica.** Per riassumere il costo su quattro programmi usiamo la
media geometrica dei rapporti, `(r1·r2·r3·r4)^(1/4)`. Se un programma diventa 2
volte più lento e un altro 2 volte più veloce, la media aritmetica di 2 e 0,5 è
1,25; quella geometrica è 1, che è la risposta sensata.
:::

::: {.domande}
1. Perché 500 esperimenti per combinazione e non 5?
2. EDDI: 0 su 2000. EDDI+RASM: 4 su 1999. Un supervisore chiede: "quindi
   aggiungere RASM peggiora le cose?" Che cosa rispondete?
3. Perché si confronta tutto con la `baseline`, e non con il programma compilato
   normalmente con `clang`?
:::
