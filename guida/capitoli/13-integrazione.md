# Parte III. Consegnare e rifare {.parte .unnumbered}

# Cosa si consegna ad ASPIS {#integrazione}

::: {.breve}
- Il terzo obiettivo era portare il lavoro dentro ASPIS. È pronto nella
  cartella `aspis-integration/`: due **patch** e un **bug report**.
- Una patch è un file di testo che descrive una modifica al codice; chi la
  riceve la applica con un comando.
- **Non è stato inviato niente.** Prima si chiede ai supervisori, che ASPIS lo
  sviluppano: sono le tre domande in fondo al capitolo.
:::

## Cosa c'è nella cartella

| File | Contenuto |
|---|---|
| `patches/0001-fix-RASM-RACFED-...` | la correzione del bug di RASM: una riga in `RASM.cpp` e una in `RACFED.cpp`, più un commento che spiega perché |
| `patches/0002-test-add-the-applications-...` | le quattro applicazioni, copiate fra i test di ASPIS, e le loro quattro voci in `tests.toml` |
| `flc_tests.toml` | le stesse quattro voci in un file a parte, per lanciare solo i nostri test |
| `bug_report.md` | il bug di EDDI: riproduttore, causa, come evitarlo, una possibile correzione |
| `reproducers/string_literal.c` | il riproduttore |

Dopo la seconda patch, il comando con cui gli autori di ASPIS lanciano i loro
test prova anche le nostre quattro applicazioni, con tutte le 55 combinazioni.
Se un domani qualcuno modifica ASPIS e ne rompe una, se ne accorge subito. È
questo che si intende per **test di regressione**.

## Cos'è una patch

È una modifica scritta in un file di testo: chi l'ha fatta, quando, perché, e le
righe cambiate. Questo è il cuore della nostra (accorciato):

```diff
--- a/passes/RASM.cpp
+++ b/passes/RASM.cpp
-   if (isa<LandingPadInst>(...) || BB.getName().contains_insensitive("verification")) {
+   if (isa<LandingPadInst>(...) || BB.getName().starts_with("RASM_")) {
```

Le righe con `-` vengono tolte, quelle con `+` aggiunte. Una patch si crea da un
commit con `git format-patch` e si applica, ricreando lo stesso commit, con
`git am`:

```bash
git checkout b66a090                                  # la versione di ASPIS da cui siamo partiti
git am <repo>/ASPIS-Project/aspis-integration/patches/*.patch
```

Sono due patch e non una perché fanno due cose diverse. Chi le riceve può
accettare la correzione e discutere dei test, o viceversa.

## Come proporle, se e quando lo deciderete

1. Parlatene con i supervisori nella chiamata.
2. Su GitHub fate un **fork** di `HEAPLab/ASPIS`: è una vostra copia del
   repository, su cui potete lavorare senza toccare l'originale.
3. Applicate le patch su un ramo del fork e pubblicatelo.
4. Aprite una **pull request**: è la richiesta di accettare le vostre modifiche
   nel repository originale. Decide chi lo gestisce.
5. Per il bug di EDDI, se vi dicono che serve, aprite una **issue**, cioè una
   segnalazione, con il testo di `bug_report.md`.

::: {.attenzione}
Pull request e issue sono pubbliche e portano il vostro nome. Anche la patch
contiene nome ed e-mail dell'autore del commit (adesso Simone, con l'indirizzo
personale): se preferite quello del Politecnico, cambiatelo prima di inviarla.
:::

**Le tre domande per i supervisori** (sono anche nella slide 14):

1. Preferite una sola pull request con le due patch, o la correzione di RASM da
   sola?
2. Nel ramo `fix-eddi` il bug di EDDI non c'è più. Una issue serve ancora?
3. Quattro applicazioni bastano come test di regressione?

## Che cosa si sta muovendo in ASPIS {#muovendo}

I supervisori lo sanno a memoria. Sul repository pubblico, il 24 dicembre 2026,
si vede questo:

- il ramo principale (`master`) è ancora fermo a `b66a090`, la versione che
  abbiamo usato noi;
- **la patch di RASM serve ancora**: l'eccezione sbagliata è al suo posto in
  tutti i rami e in tutte le pull request dal 2025 in poi. L'abbiamo misurato su
  `fix-eddi`: su 1000 salti invertiti EDDI+RASM lascia passare **95 SDC**, e con la
  nostra patch **nessuna**. Le due patch si applicano senza conflitti anche lì;
- **il bug di EDDI è già risolto in un ramo**: in `fix-eddi`, di Emilio
  Corigliano (ultima modifica il 24 novembre), la funzione con il bug è stata
  riscritta. L'abbiamo provato: il riproduttore e la prima versione delle
  applicazioni funzionano con tutte le 55 combinazioni. Ma quel ramo non è ancora
  in `master`: da qui la seconda domanda;
- **in `fix-eddi` ci sono due effetti collaterali**, utili se la conversazione
  arriva lì. Le funzioni di libreria, tranne `printf` e poche altre, vengono
  chiamate due volte: per `strcpy` è giusto, ma `puts("ok")` stampa `ok` due volte.
  E prima di passare un array globale a una funzione EDDI ne confronta tutti gli
  elementi uno per uno, senza un ciclo: il codice di `huffman` passa da 32 a 670 KB;
- altri stanno proponendo nuovi test e uno script di fault injection
  (`testing/fault_injection/inject.py`, in una pull request di settembre). Quello
  cambia un bit nel *codice* del programma prima di lanciarlo; il nostro cambia
  un registro o un salto *durante* l'esecuzione. Sono due modelli di guasto
  diversi.

::: {.domande}
1. Perché servono due patch separate?
2. Che differenza c'è fra una pull request e una issue? Quale serve per il bug
   di RASM e quale per quello di EDDI?
3. A chi sviluppa ASPIS, a che cosa servono le nostre quattro applicazioni?
:::
