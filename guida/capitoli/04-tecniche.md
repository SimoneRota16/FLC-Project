# Le tecniche: EDDI, CFCSS e RASM {#tecniche}

::: {.breve}
- **EDDI** fa ogni conto due volte, su due copie separate dei dati, e le
  confronta prima delle scritture in memoria, dei salti e delle chiamate.
- **CFCSS** e **RASM** danno a ogni blocco una **firma**: una variabile
  ricorda "da dove vengo" e all'ingresso di ogni blocco si controlla che torni.
- EDDI non vede un salto andato dalla parte sbagliata: le due copie lo seguono
  insieme. Nemmeno CFCSS, perché la strada sbagliata è comunque una strada
  ammessa. **RASM sì**, perché la sua firma dipende dalla condizione del salto.
- Nessuna tecnica è perfetta: sapere *cosa non vede* ciascuna è la parte più
  importante di questo capitolo.
:::

## EDDI: fare i conti due volte {#eddi}

**EDDI** (*Error Detection by Duplicated Instructions*; Oh, Shirvani e
McCluskey, 2002) è la tecnica di base per proteggere i dati. Ogni variabile ha
una copia, ogni istruzione viene eseguita due volte (una sull'originale, una
sulla copia), e ogni tanto si controlla che le due copie siano ancora uguali.

![EDDI su una riga di `somma.c`: il conto si fa due volte e si controlla prima di scrivere in memoria.](figure/eddi.svg)

Ecco il ciclo di `somma.c` protetto a mano, com'è in
`guida/laboratorio/somma_eddi.c`:

```c
for (;;) {
    if (i != i_dup) DataCorruption_Handler();   /* controllo prima del salto */
    if (i >= 8) break;                          /* un salto solo per le due copie */
    int t     = s     + dati[i];
    int t_dup = s_dup + dati_dup[i_dup];
    if (t != t_dup) DataCorruption_Handler();   /* controllo prima della store */
    s     = t;
    s_dup = t_dup;
    i++;
    i_dup++;
}
```

**Dove si controlla.** Confrontare le copie dopo ogni istruzione costerebbe
troppo. EDDI lo fa solo nei **punti di sincronizzazione**, dove un valore
sbagliato sta per uscire dal conto e fare danni:

- prima di una **store**, che lo scriverebbe in memoria;
- prima di un **salto condizionale**, che manderebbe il programma dalla parte
  sbagliata;
- prima di una **chiamata**, che lo passerebbe a un'altra funzione.

Se le copie sono diverse, il programma chiama `DataCorruption_Handler`, una
funzione che deve scrivere chi usa ASPIS. Le nostre stampano un messaggio e
terminano il programma con codice 2.

**Quanto costa.** Il doppio delle istruzioni, più i confronti e i loro salti.
Nelle nostre applicazioni si arriva a **3,7 volte** le istruzioni di partenza.

### Cosa EDDI non vede {#eddi-limiti}

1. **Un salto andato dalla parte sbagliata.** Le condizioni sono due, ma il
   salto è uno solo. Se è il salto a sbagliare, le due copie dei dati vanno
   insieme dalla parte sbagliata e restano uguali fra loro: nessun confronto
   può accorgersene. È il limite principale.
2. **Un guasto fra il controllo e l'uso.** Il valore viene confrontato, poi
   copiato in un registro per passarlo a una funzione. Se il guasto colpisce
   quel registro proprio lì in mezzo, il controllo è già passato (lo provate voi
   nell'esperimento 7 del laboratorio, sezione [[lab-2]]).
3. **Quello che le due copie hanno in comune.** `s` e `s_dup` sono due celle
   diverse, ma il programma le trova tutte e due a partire da `rbp`. Se si
   rovina `rbp`, sbagliano entrambe. Lo stesso vale per una costante: `f(9)`
   diventa `f_dup(9, 9)`, ma il processore carica il 9 in un registro una volta
   sola e poi lo ricopia.
4. **L'indirizzo di una scrittura.** È una scelta di ASPIS: prima di una store
   confronta il valore da scrivere, non l'indirizzo dove scriverlo.

I punti 2 e 3 sono rari ma non impossibili. Nella nostra campagna EDDI insieme
a una tecnica di firme ha lasciato passare 5 guasti nei registri su circa 4000.
Li abbiamo seguiti uno per uno e sono tutti del tipo 3: tre volte `rbp`, due volte
una costante (sezione [[registri]]).

### Le varianti di EDDI in ASPIS {#varianti}

| Opzione | Nome | Cosa cambia rispetto a EDDI |
|---|---|---|
| `--eddi` | EDDI | controlla prima di store, salti e chiamate |
| `--seddi` | sEDDI, *selective EDDI* | non controlla prima delle store: costa meno, si accorge più tardi |
| `--fdsc` | FDSC, *Full Duplication with Selective Checking* | duplica tutto ma controlla solo in alcuni blocchi |
| `--reddi` | REDDI, *Recursive EDDI* | protegge solo le funzioni e le variabili segnate con `to_harden`, e quello che usano |

::: {.approfondire}
**Quali blocchi controlla FDSC?** Il README di ASPIS dice quelli con più
predecessori (dove si ricongiungono più strade). Il codice della versione che
abbiamo usato (`b66a090`) controlla invece quelli con più di un **successore**
(dove c'è un bivio). È una differenza che abbiamo notato leggendo il codice;
se volete, è una buona domanda da fare ai supervisori.
:::

## Il controllo del flusso con le firme {#firme}

L'idea è comune a tutte le tecniche di *control-flow checking*. Il compilatore
dà a ogni blocco un numero, la **firma**. Il programma tiene in una variabile,
la **firma di esecuzione** `S`, un valore che cambia a ogni passaggio da un
blocco all'altro. All'ingresso di ogni blocco si controlla che `S` sia proprio
la firma di quel blocco: se non lo è, si è arrivati lì da un punto sbagliato e
il programma chiama `SigMismatch_Handler`.

Le tecniche si distinguono per **quando e come** aggiornano `S`. Conta
soprattutto un caso: il blocco `A` finisce con un bivio, `if (c)` si va in `T`,
altrimenti in `F`, e un guasto manda il programma in `F` anche se `c` è vera.

![Lo stesso salto invertito con CFCSS e con RASM. I numeri sono quelli di `guida/laboratorio/firme.c`.](figure/firme.svg)

### CFCSS {#cfcss}

**CFCSS** (*Control-Flow Checking by Software Signatures*; Oh, Shirvani e
McCluskey, 2002) aggiorna `S` **all'ingresso** del blocco, con uno XOR. Il
valore da applicare è la differenza fra la firma del blocco e quella del suo
predecessore:

```c
S = S ^ (sig_A ^ sig_T);                   /* all'ingresso di T */
if (S != sig_T) SigMismatch_Handler();
```

Con `sig_A = 0001`, `sig_T = 0010`, `sig_F = 0100`:

- strada giusta, da `A` a `T`: `0001 ^ 0011 = 0010`, la firma di `T`. Bene;
- salto invertito, da `A` a `F`: `0001 ^ 0101 = 0100`, la firma di `F`.
  **Anche questo torna**: `A` è un predecessore regolare di `F`.

CFCSS si accorge se si arriva in `F` da un blocco che non gli è collegato, ma
non sa quale delle due frecce uscenti da `A` si doveva prendere.

(Se un blocco ha più predecessori serve una seconda variabile di
aggiustamento, `D`, che il predecessore imposta prima di saltare. L'idea non
cambia.)

### RASM {#rasm}

**RASM** (*Random Additive Signature Monitoring*; Vankeirsbilck e altri, 2017)
aggiorna `S` anche **prima di uscire** da un blocco, e lo fa usando la stessa
condizione del salto. Ogni blocco ha due numeri: la firma `sig` e un
correttivo `sub`.

```c
S = S - (c ? adj_T : adj_F);               /* alla fine di A, prima del salto */
if (c) goto T; else goto F;

S = S - sub_T;                             /* all'ingresso di T */
if (S != sig_T) SigMismatch_Handler();
```

`adj_T` e `adj_F` sono costanti calcolate dal compilatore in modo che, seguendo
la strada giusta, il conto torni. Con `sig_A = 100`, `sig_T = 40`, `sub_T = 5`,
`sig_F = 60`, `sub_F = 9`:

```text
adj_T = 100 - (40 + 5) = 55          adj_F = 100 - (60 + 9) = 31

c è vera:  prima del salto  S = 100 - 55 = 45
   si va in T (giusto):     S = 45 - 5 = 40 = sig_T      bene
   si va in F (sbagliato):  S = 45 - 9 = 36, ma sig_F = 60    RILEVATO
```

È tutto qui: la condizione viene usata **due volte**, una per aggiornare la
firma e una per saltare. Se il salto non fa quello che dice la condizione, la
firma racconta una strada diversa da quella percorsa.

`c ? adj_T : adj_F` diventa una `select`, che non salta: per questo il guasto
sul salto non tocca l'aggiornamento della firma.

::: {.attenzione}
RASM non si accorge se è **la condizione** a essere sbagliata: in quel caso
firma e salto sono d'accordo, e sbagliano insieme. Ma una condizione sbagliata
è un errore nei dati, e quello lo vede EDDI. Ecco perché ha senso usarle
insieme.
:::

::: {.approfondire}
**Come ASPIS realizza le firme.** Negli articoli le firme di RASM sono numeri
casuali. In ASPIS (`passes/RASM.cpp`) sono semplicemente i numeri pari in
ordine, 0, 2, 4..., e il correttivo `sub` vale sempre 1: durante il passaggio
fra due blocchi `S` è dispari, dentro un blocco è pari. Anche CFCSS usa numeri
progressivi (1, 2, 3...).

L'aggiornamento all'uscita dipende da come finisce il blocco. Con un solo
successore è la sottrazione di una costante; con due è la `select` vista
sopra; se il secondo successore è il blocco d'errore di un controllo di EDDI,
RASM scrive direttamente il valore che il primo si aspetta. Prima di ogni
`ret` c'è un ultimo controllo della firma.

**Le altre varianti.** *inter-RASM* estende il controllo alle chiamate e ai
ritorni di funzione. *RACFED* (Vankeirsbilck e altri, 2018) aggiorna la firma
anche dentro i blocchi (quelli con più di due istruzioni), per accorgersi dei
salti che finiscono a metà di un blocco. ASPIS le offre entrambe; nella campagna non le
usiamo.
:::

## Chi vede cosa {#chi-vede}

| Guasto | EDDI | CFCSS | RASM |
|---|---|---|---|
| un valore sbagliato in un registro o in una variabile | **sì** | no | no |
| un salto verso un blocco non collegato | no | **sì** | **sì** |
| un salto condizionale invertito | no | no | **sì** |
| la condizione del salto calcolata male | **sì** | no | no |

La tabella dice per cosa ogni tecnica è **progettata**. In pratica qualche
volta una tecnica si accorge anche di altro: le firme, per esempio, vedono un
guasto nei registri quando colpisce la firma stessa.

## Usarle insieme {#combinare}

Con `--eddi --rasm` ASPIS applica prima EDDI e poi RASM, sul programma già
duplicato. Quindi anche i blocchi che EDDI ha creato per i suoi controlli
devono ricevere una firma. Tenetelo a mente: il bug di RASM (sezione
[[bug-rasm]]) stava esattamente lì.

::: {.domande}
1. In quali tre punti EDDI confronta le due copie, e perché proprio lì?
2. Con parole vostre: perché EDDI non si accorge di un salto invertito?
3. Rifate i conti dell'esempio di RASM con `c` falsa: quanto vale `S` prima del
   salto? E cosa succede se il salto va in `T`?
4. Perché con CFCSS lo stesso salto invertito passa inosservato?
5. Perché EDDI e RASM si completano a vicenda?
:::
