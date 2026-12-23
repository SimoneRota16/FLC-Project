# Provocare i guasti con gdb e valgrind {#iniezione}

::: {.breve}
- Per provocare un guasto usiamo due programmi che esistono già: **valgrind**
  conta le istruzioni eseguite, **gdb** ferma il programma e ne cambia un
  registro.
- Ogni esperimento sceglie **un istante a caso** dell'esecuzione, provoca
  **un** guasto, lascia proseguire il programma e guarda com'è finita.
- Lo script che lo fa, `gdb_inject.py`, sono 45 righe di codice: gli stessi
  comandi che avete scritto a mano nel laboratorio.
:::

## Lo schema

![Un esperimento, dall'inizio alla fine.](figure/esperimento.svg)

Non abbiamo scritto un nostro iniettore di guasti. Un debugger sa già fare tutto
quello che serve: fermare un programma dove si vuole, leggere e cambiare i
registri, farlo ripartire. Due script Python lo guidano:

- `fault_injection/gdb_inject.py` fa **un** esperimento, dentro gdb;
- `fault_injection/campaign.py` prepara gli esperimenti, li lancia e ne
  classifica l'esito.

## Prima: la golden run {#golden}

La **golden run** è l'esecuzione senza guasti, il termine di paragone. Per ogni
programma si fanno due cose:

1. si esegue normalmente e si tiene da parte l'output (il *golden output*);
2. si esegue con valgrind, che conta **quante volte viene eseguita ogni
   istruzione** del programma.

Il risultato del secondo passo è una tabella come questa (sono le prime righe
di `aes128`):

```text
address,executions,jcc
1080,1,0              l'istruzione all'indirizzo 1080 è stata eseguita 1 volta
1084,1,0
...
10c1,1,1              jcc = 1: è un salto condizionale
```

Nel caso di `aes128` senza protezione sono 1289 istruzioni diverse, eseguite in
tutto 645.656 volte.

## Scegliere l'istante {#istante}

Una particella può arrivare in qualunque momento. Quindi vogliamo che **ogni
istruzione eseguita abbia la stessa probabilità di essere colpita**: se
un'istruzione sta dentro un ciclo ripetuto mille volte, deve avere mille volte
più probabilità di una eseguita una volta sola.

Per ottenerlo si fanno due sorteggi:

1. un'istruzione, con probabilità proporzionale a quante volte viene eseguita;
2. uno dei suoi passaggi, il **k-esimo**, tutti con la stessa probabilità.

Per i bit-flip si sorteggiano anche il registro (uno dei 16 generali) e il bit
(da 0 a 63). Per i salti invertiti si sorteggia solo fra i salti condizionali.

I sorteggi sono riproducibili: il generatore di numeri casuali parte sempre
dallo stesso seme, quindi rifacendo la campagna si ottengono gli stessi
esperimenti.

## Il guasto, con gdb {#script}

Ecco il cuore di `gdb_inject.py`, accorciato. Dentro gdb si può usare Python:
`gdb.execute` esegue un comando come se lo si scrivesse, `parse_and_eval` legge
un valore.

```python
bp = gdb.Breakpoint("*%d" % (base + int(env["FI_ADDR"], 16)))   # fermati qui...
bp.ignore_count = int(env["FI_K"]) - 1                          # ...al k-esimo passaggio
gdb.execute("continue")
bp.delete()

if env["FI_MODEL"] == "reg":                       # bit-flip in un registro
    value = int(gdb.parse_and_eval("(unsigned long) $" + reg))
    gdb.execute("set $%s = %d" % (reg, value ^ (1 << bit)))

else:                                              # salto invertito
    insn = ...                                     # il salto che sta per essere eseguito
    target, next_insn = ...                        # le sue due destinazioni possibili
    gdb.execute("stepi")                           # esegui il salto
    went = int(gdb.parse_and_eval("$pc"))          # dov'è andato?
    gdb.execute("set $pc = %d" % (next_insn if went == target else target))

gdb.execute("continue")                            # e lascia finire il programma
```

Riconoscete i comandi del laboratorio: `break`, `ignore`, `set`, `stepi`,
`continue`.

- `value ^ (1 << bit)` inverte un solo bit: è uno XOR con un numero che ha a 1
  solo quel bit.
- Per il salto invertito non serve calcolare la condizione: si esegue il salto,
  si guarda dove è andato e si sposta il programma sull'altra destinazione.
- `base` serve perché il programma viene caricato in memoria a un indirizzo
  diverso da quello scritto nel file; lo script calcola la differenza guardando
  dove è finito `main`.

**E se il programma si blocca?** Prima di farlo ripartire lo script avvia un
piccolo processo di guardia, che uccide il programma se dopo un secondo non è
finito. (Il limite è 20 volte la durata normale, con un minimo di un secondo; i
nostri programmi durano millesimi di secondo, quindi vale sempre il minimo.)

## Dopo: com'è finita {#classifica}

`campaign.py` guarda come è terminato il programma e cosa ha stampato, in
quest'ordine:

| Cosa si osserva | Esito |
|---|---|
| ucciso dal processo di guardia | `hang` |
| fermato da un altro segnale (`SIGSEGV`...) | `crash` |
| ha scritto `FAULT_DETECTED: DataCorruption` | `detected_data`: rilevato da EDDI |
| ha scritto `FAULT_DETECTED: SigMismatch` | `detected_cfc`: rilevato dalle firme |
| output identico al golden output e codice 0 | `masked` |
| tutto il resto | `sdc` |

Una SDC quindi è "output diverso, e nessun allarme di ASPIS". Vale anche se è il
programma stesso a stampare `FAIL` (succede in quasi tre SDC su quattro): è il
controllo che abbiamo scritto noi per accorgerci degli errori, non una
protezione di ASPIS. Nelle altre il programma termina come se andasse tutto
bene, ma con qualche numero sbagliato nell'output.

Ogni esperimento diventa una riga di `results/fault_injection/raw.csv.gz`:

```text
application,config,model,id,address,occurrence,target,bit,outcome,exit,signal,time_ms
aes128,EDDI,reg,0,881f,3096,rax,17,masked,0,-,505
aes128,EDDI,reg,7,8974,3237,rsp,3,crash,-1,SIGSEGV,501
aes128,EDDI,reg,47,8939,7700,rax,4,detected_data,2,-,1239
```

La prima si legge: in `aes128` con EDDI, alla 3096ª esecuzione dell'istruzione
all'indirizzo `881f`, abbiamo invertito il bit 17 di `rax`; non è successo
niente. La seconda ha colpito `rsp`, il puntatore allo stack: crash. La terza è
stata fermata da EDDI.

## Cosa non facciamo {#non-facciamo}

Sono i limiti del metodo, scritti anche nel report. Conviene saperli: una
domanda su questo è probabile.

- Colpiamo il programma solo mentre esegue **il proprio codice**, mai dentro la
  libreria C, che ASPIS non protegge.
- Non tocchiamo i registri **`xmm`**, dove stanno i numeri con la virgola. Per
  `fft` e `pid_control` colpiamo quindi indirizzi, indici e contatori, non i
  valori calcolati.
- **Un guasto per esecuzione**, e mai direttamente in memoria.

::: {.approfondire}
**Gli esperimenti "non iniettati".** In 11 casi su 28.000 il programma è finito
prima di arrivare al passaggio scelto, e l'esperimento non conta. Succede perché
valgrind, quando il programma chiama una funzione della libreria C, attribuisce
all'istruzione `call` anche le poche istruzioni di collegamento (la *PLT*): per
quelle `call` il conteggio è un po' più alto del vero. Per questo in alcune
tabelle si legge 1995 o 1999 invece di 2000. Gli esperimenti rimasti restano
distribuiti in modo uniforme.

**Quanto dura un esperimento.** In media 0,4 secondi, quasi tutti di gdb: per
ignorare i primi k-1 passaggi, gdb ferma comunque il programma ogni volta e lo fa
ripartire. `campaign.py` ne fa quattro alla volta.
:::

::: {.domande}
1. Un'istruzione è eseguita 1000 volte e un'altra 10. Quanto è più probabile che
   il guasto colpisca la prima?
2. Perché `gdb_inject.py` esegue il salto con `stepi` prima di spostare `$pc`?
3. Il programma stampa `FAIL` ed esce con codice 1. Come lo classifichiamo, e
   perché?
4. Perché per `fft` i guasti non colpiscono direttamente i numeri che il
   programma sta calcolando?
:::
