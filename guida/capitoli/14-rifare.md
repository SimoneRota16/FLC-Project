# Rifare gli esperimenti {#rifare}

::: {.breve}
- Per l'orale e per la chiamata **non serve rifare niente**: tutti i risultati
  sono già nella cartella `results/`.
- In cinque minuti, senza ASPIS, potete compilare le applicazioni, rifare il
  laboratorio e ricalcolare tutti i numeri del report.
- Rifare tutto da zero richiede un Linux x86-64, una quindicina di GB di disco
  e un paio d'ore, quasi tutte di attesa.
:::

## In cinque minuti, senza ASPIS {#cinque-minuti}

Dalla cartella principale del repository, con `gcc`, `clang`, `gdb` e Python
installati:

```bash
gcc -o /tmp/huffman ASPIS-Project/benchmarks/huffman.c && /tmp/huffman    # finisce con SUCCESS
python3 guida/laboratorio/esperimenti.py                  # gli 11 esperimenti del laboratorio
python3 guida/verifica_numeri.py ASPIS-Project            # ricalcola i numeri del report
```

L'ultimo comando legge i 28.000 esperimenti salvati in `results/` e ne ricava,
con un programma diverso da quello usato per il report, tutte le percentuali,
gli intervalli e i costi. Se vi chiedono "da dove viene questo numero?", è il
posto giusto dove guardare.

## Da zero, con ASPIS {#da-zero}

Oltre a gcc, gdb e valgrind servono CMake, Ninja e Python 3.11 o successivo con
`pytest`, `pytest-timeout` e `matplotlib`. `<repo>` è la cartella di questo
repository, `<llvm>` quella in cui si estrae LLVM.

```bash
# 1. LLVM 21.1.8, già compilato: 2 GB da scaricare, 11 GB una volta estratto
curl -LO https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/LLVM-21.1.8-Linux-X64.tar.xz
tar xf LLVM-21.1.8-Linux-X64.tar.xz

# 2. ASPIS con le nostre patch: circa un minuto
git clone --recursive https://github.com/HEAPLab/ASPIS && cd ASPIS
git checkout b66a090
git am <repo>/ASPIS-Project/aspis-integration/patches/*.patch
cmake -B build -G Ninja -DLLVM_DIR=<llvm>/lib/cmake/llvm && cmake --build build

# 3. proteggere un programma ed eseguirlo
./aspis.sh --llvm-bin <llvm>/bin --eddi --rasm <repo>/ASPIS-Project/benchmarks/aes128.c \
    -o aes128 --build-dir /tmp/aes --no-cleanup && /tmp/aes/aes128
less /tmp/aes/out.ll                   # l'IR con le protezioni: cercate VerificationBB

# 4. i test di compatibilità: circa 9 minuti
#    (prima scrivete llvm_bin = "<llvm>/bin" in testing/config/llvm.toml)
cd testing && pytest test.py -v

# 5. la campagna: circa 40 minuti con 4 processori
#    (prima correggete i percorsi in cima a campaign.toml)
python3 <repo>/ASPIS-Project/fault_injection/campaign.py \
    <repo>/ASPIS-Project/fault_injection/campaign.toml
```

Il **passo 3** è il più istruttivo: è il vostro programma, protetto da ASPIS, e
in `out.ll` si vede tutto quello che è stato aggiunto. Il comando per rifare
tabelle, figure e PDF del report è nell'appendice A del report.

::: {.attenzione}
I sorteggi partono sempre dallo stesso seme, ma i numeri della campagna possono
cambiare di poco, per due motivi:

- ricompilando con EDDI, **l'eseguibile può venire un po' diverso** (EDDI visita le
  istruzioni in un ordine che dipende da dove il compilatore le ha messe in
  memoria), e allora qualche guasto cade in un altro punto;
- **l'effetto di un guasto in `rbp` dipende da dove si trova lo stack**, che cambia con
  le variabili d'ambiente del computer. Lo stesso guasto può dare una SDC su una
  macchina e un crash su un'altra.

Noi abbiamo rifatto tutto da zero: 2783 SDC invece di 2788, e le stesse conclusioni
(appendice [[verifica]]).
:::

## Quale file fa cosa

| File (in `ASPIS-Project/`) | Righe | Cosa fa |
|---|---:|---|
| `benchmarks/*.c` | 899 | le quattro applicazioni (capitolo [[app]]) |
| `fault_injection/gdb_inject.py` | 72 | un esperimento, dentro gdb (sezione [[script]]) |
| `fault_injection/campaign.py` | 254 | tutta la campagna: compila, conta, sorteggia, lancia, classifica |
| `fault_injection/campaign.toml` | 57 | le configurazioni e il numero di esperimenti |
| `fault_injection/sdc_sites.py` | 59 | dice *dove* sono avvenute le SDC: ha trovato il bug di RASM |
| `fault_injection/check_jumps.py` | 60 | conta quanti salti appartengono ai controlli (il 76,3% di EDDI) |
| `fault_injection/analyze.py` | 296 | tabelle e figure del report |
| `results/fault_injection/raw.csv.gz` | 24.000 | tutti gli esperimenti, uno per riga |
| `results/fault_injection/before_fix/` | 4000 | gli stessi dati per EDDI+RASM senza la correzione |
| `results/fault_injection/repeat/` | 28.000 | la campagna rifatta da zero (appendice [[verifica]]) |
| `results/fault_injection/fix_eddi/` | 2000 | EDDI+RASM sul ramo `fix-eddi`, senza e con la nostra patch |
| `results/compatibility/*.log.gz` | | i risultati dei test di ASPIS, nelle tre situazioni della sezione [[compat]] |
| `report/report.md` | | il testo del report; `report/build.py` ne fa il PDF |

## Le versioni precedenti

Il repository conserva anche versioni più grandi del progetto, ridotte perché
erano troppo per un lavoro che vale il 30% di un esame da 5 CFU. Serve saperlo
solo se qualcuno guarda la storia di git e chiede spiegazioni.

| Commit | Cosa conteneva in più |
|---|---|
| `e1d7e8b` | 22 programmi, 23 bug corretti, 240.900 esperimenti |
| `7074cd6` | due correzioni dentro EDDI (circa 160 righe di C++) e un iniettore di guasti scritto da noi in C |
| `0609127` | ancora l'iniettore scritto da noi, con 56.000 esperimenti |
| `main` | la versione che consegnate |

::: {.domande}
1. Dovete dimostrare che il 2,11% del report non è inventato. Che cosa fate?
2. Rifate la campagna sul vostro computer e con EDDI trovate una SDC invece di
   zero. C'è un errore?
:::
