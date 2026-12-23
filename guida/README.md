# Guida al progetto (in italiano)

`guida.pdf` spiega tutto il progetto a chi parte da zero. È divisa in quattro
parti, più due appendici:

1. **I concetti** (capitoli 1-5): che cosa fa un compilatore, i guasti
   dell'hardware, le tecniche EDDI, CFCSS e RASM, e un laboratorio per provarle
   con le proprie mani.
2. **Il lavoro fatto** (6-12): ASPIS, le quattro applicazioni, i test, i due bug
   trovati, come si provocano i guasti, la campagna e i risultati.
3. **Consegnare e rifare** (13-14): le patch per ASPIS e come ripetere gli
   esperimenti.
4. **Presentare e discutere** (15-18): la chiamata con i supervisori, 42 domande
   con risposta, una scheda di una pagina e il glossario.

Appendice A: le risposte alle domande dei capitoli. Appendice B: che cosa è stato
verificato, che cosa era sbagliato e che cosa resta aperto.

Se avete solo due ore: capitoli 1 e 4, sezione 12.6, capitoli 16 e 17.

## Gli altri file

| File | Cosa fa |
|---|---|
| `laboratorio/` | i programmi del capitolo 5; `python3 laboratorio/esperimenti.py` esegue gli 11 esperimenti e controlla l'esito (servono clang e gdb) |
| `verifica_numeri.py` | ricalcola dai risultati i numeri citati nel report, nella guida e nelle slide: `python3 guida/verifica_numeri.py ASPIS-Project` dalla cartella principale |
| `capitoli/` | il testo della guida, in Markdown |
| `figure.py`, `figure/` | i disegni della guida |
| `build.py`, `stile.css` | rigenerano il PDF: `python3 build.py` (servono pandoc e Node.js con Playwright) |

Le slide per la chiamata sono qui:
<https://claude.ai/artifact/R4PFNt1VCATSuovbDMCFzV> (private finché non le
condividete).
