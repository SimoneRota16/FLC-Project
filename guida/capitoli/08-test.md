# I test di compatibilità {#test}

::: {.breve}
- La domanda è: **un programma protetto fa ancora la cosa giusta?** Qui non ci
  sono guasti.
- Il sistema di test di ASPIS prova ogni programma con 55 combinazioni di
  tecniche: 4 programmi × 55 = **220 combinazioni**.
- Con la prima versione dei programmi ne passavano **100 su 220**; ora
  **220 su 220**.
- I test che ASPIS aveva già danno gli stessi risultati con e senza la nostra
  correzione: non abbiamo rotto niente.
:::

## Come funziona il sistema di test

ASPIS ha i suoi test nella cartella `testing/`, basati su `pytest` (lo
strumento di test più comune in Python). I programmi da provare sono elencati
in un file, `config/tests.toml`. La voce della nostra FFT è questa:

```toml
[[tests]]
test_name = "c_fft"
source_file = "c/applications/fft.c"
add_compiler_flags = "-lm"
```

Ogni programma viene compilato in 55 modi: 11 opzioni per i dati × 5 per il
flusso.

| Dati (11) | Flusso (5) |
|---|---|
| nessuna; EDDI in 4 varianti; REDDI in 4 varianti; sEDDI; FDSC | nessuna, CFCSS, RASM, RACFED, inter-RASM |

(Le 4 varianti sono le combinazioni delle opzioni `--multiple-errbb` e
`--coarse-grained`, che cambiano la forma del codice e non quello che viene
controllato.)

Per ogni combinazione:

1. il programma si compila con `clang++`, senza ASPIS, e si esegue: è l'output
   di riferimento;
2. si compila con ASPIS e si esegue di nuovo;
3. il test **passa** se il programma termina bene e l'output è identico.

Tutti i test, i 48 di ASPIS e i nostri 4, fanno 52 × 55 = 2860 prove. Durano
circa 9 minuti.

## I risultati sui nostri programmi {#compat}

| Protezione dei dati | prima versione | versione finale | versione finale e patch |
|---|---:|---:|---:|
| nessuna | 20 / 20 | 20 / 20 | 20 / 20 |
| EDDI, 4 varianti | **0 / 80** | 80 / 80 | 80 / 80 |
| sEDDI | **0 / 20** | 20 / 20 | 20 / 20 |
| FDSC | **0 / 20** | 20 / 20 | 20 / 20 |
| REDDI, 4 varianti | 80 / 80 | 80 / 80 | 80 / 80 |
| **totale** | **100 / 220** | **220 / 220** | **220 / 220** |

(Ogni riga conta 4 programmi × 5 tecniche del flusso, per ogni variante. Le
prime due colonne usano ASPIS così com'è, `b66a090`.)

- Con la **prima versione**, EDDI, sEDDI e FDSC facevano andare in crash tutti e
  quattro i programmi. È il primo bug (sezione [[bug-eddi]]).
- La **versione finale** dei programmi evita quel bug, e passa tutto anche su
  ASPIS non modificato.
- **REDDI passa sempre, ma non è un merito**: protegge solo le parti segnate con
  `to_harden`, e noi non ne abbiamo segnata nessuna. In pratica non protegge
  niente.

## I test che c'erano già

| Esito | ASPIS com'è | con le nostre patch |
|---|---:|---:|
| passati | 2453 | 2453 |
| falliti | 33 | 33 |
| saltati | 154 | 154 |

Le due colonne sono uguali: la correzione di RASM non fa fallire niente che
prima funzionasse. In gergo, non introduce **regressioni**.

::: {.approfondire}
**I 154 saltati** sono combinazioni che gli autori di ASPIS hanno escluso a mano
(una `black_list` nel file dei test).

**I 33 falliti** sono tutti dello stesso programma, `cpp_complex`, e falliscono
già su ASPIS non modificato. Il motivo non è una protezione: il programma usa
`std::powf`, una funzione che la libreria C++ del nostro Linux non dichiara, e
quindi non si compila nemmeno il riferimento.
:::

::: {.domande}
1. Un programma supera tutte le 55 combinazioni. Possiamo dire che ASPIS lo
   protegge bene dai guasti?
2. Perché REDDI passava anche con la prima versione dei programmi?
3. Come facciamo a dire che la nostra correzione non ha rotto niente?
:::
