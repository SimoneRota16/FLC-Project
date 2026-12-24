#!/usr/bin/env python3
"""Disegna le figure della guida: scrive figure/*.svg.

I grafici dei risultati leggono i numeri da ASPIS-Project/results/. Le figure
sono larghe 660 unita', la larghezza del testo nel PDF.

Uso: python3 figure.py
"""
import collections
import csv
import math
import os
from decimal import ROUND_HALF_UP, Decimal
from xml.sax.saxutils import escape

QUI = os.path.dirname(os.path.abspath(__file__))
RIS = os.path.join(QUI, "..", "ASPIS-Project", "results", "fault_injection")

INK, INK2, MUTED, RULE = "#1d1d1b", "#52514e", "#898781", "#cfcec6"
BLU, BLU_BG = "#256abf", "#e9f1fb"
VERDE, VERDE_BG = "#0a7d1c", "#e8f5ea"
ROSSO, ROSSO_BG = "#b3261e", "#fcebea"
GRIGIO_BG = "#f3f2ee"
SANS, MONO = "Inter, 'DejaVu Sans', sans-serif", "'JetBrains Mono', 'DejaVu Sans Mono', monospace"
STILI = {                      # (riempimento, bordo)
    "neutro": ("#ffffff", MUTED), "grigio": (GRIGIO_BG, RULE), "blu": (BLU_BG, BLU),
    "verde": (VERDE_BG, VERDE), "rosso": (ROSSO_BG, ROSSO)}


class Fig:
    def __init__(self, h, w=660):
        self.w, self.h, self.el = w, h, []

    def testo(self, x, y, s, size=11, peso=400, anchor="middle", colore=INK, mono=False, corsivo=False):
        self.el.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="%d" text-anchor="%s" fill="%s" '
                       'font-family="%s"%s%s>%s</text>' % (
                           x, y, size, peso, anchor, colore, MONO if mono else SANS,
                           ' font-style="italic"' if corsivo else "",
                           ' style="font-variant-ligatures:none"' if mono else ' style="font-feature-settings:\'calt\' 0"',
                           escape(s)))

    def box(self, x, y, w, h, righe=(), stile="neutro", size=11, anchor="middle", r=5, passo=None, tratteggio=False):
        """Un riquadro con delle righe di testo. Ogni riga e' una stringa: "*..." in grassetto,
        "`..." in caratteri da codice, "~..." attenuata."""
        fill, bordo = STILI[stile]
        self.el.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" stroke="%s" '
                       'stroke-width="1.2"%s/>' % (x, y, w, h, r, fill, bordo,
                                                  ' stroke-dasharray="4 3"' if tratteggio else ""))
        passo = passo or size * 1.42
        righe = [righe] if isinstance(righe, str) else list(righe)
        y0 = y + h / 2 - (len(righe) - 1) * passo / 2 + size * 0.36
        tx = x + w / 2 if anchor == "middle" else x + 10
        for i, s in enumerate(righe):
            k, s = (s[0], s[1:]) if s[:1] in "*`~" and s else ("", s)
            self.testo(tx, y0 + i * passo, s, size=size * (0.94 if k == "`" else 1), peso=650 if k == "*" else 400,
                       anchor=anchor, colore=INK2 if k == "~" else INK, mono=k == "`")

    def freccia(self, *punti, colore=INK2, etichetta=None, ex=0, ey=0, anchor="middle", tratteggio=False,
                spessore=1.4, size=10.5):
        d = "M" + " L".join("%.1f %.1f" % p for p in punti)
        self.el.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round" '
                       'marker-end="url(#p%s)"%s/>' % (d, colore, spessore, colore[1:],
                                                      ' stroke-dasharray="5 4"' if tratteggio else ""))
        if etichetta:
            n = len(punti) // 2
            (x1, y1), (x2, y2) = punti[n - 1], punti[n]
            self.testo((x1 + x2) / 2 + ex, (y1 + y2) / 2 + ey, etichetta, size=size, anchor=anchor,
                       colore=colore if colore != INK2 else INK2)

    def linea(self, x1, y1, x2, y2, colore=RULE, spessore=1.0, tratteggio=False):
        self.el.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"%s/>' % (
            x1, y1, x2, y2, colore, spessore, ' stroke-dasharray="6 4"' if tratteggio else ""))

    def salva(self, nome):
        punte = "".join('<marker id="p%s" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
                        'orient="auto-start-reverse"><path d="M0 0.8 L9.5 5 L0 9.2 z" fill="%s"/></marker>' % (c[1:], c)
                        for c in (INK2, BLU, VERDE, ROSSO, MUTED, INK))
        with open(os.path.join(QUI, "figure", nome + ".svg"), "w") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
                    '<defs>%s</defs>%s</svg>\n' % (self.w, self.h, self.w, self.h, punte, "\n".join(self.el)))


def mappa():
    f = Fig(318)
    f.box(10, 14, 150, 62, ["*4 applicazioni in C", "~AES, FFT, Huffman, PID"])
    f.box(255, 14, 150, 62, ["*ASPIS", "~aggiunge le protezioni"], "blu")
    f.box(500, 14, 150, 62, ["*programmi protetti", "~55 combinazioni"])
    f.freccia((160, 45), (253, 45))
    f.freccia((405, 45), (498, 45))
    f.box(60, 124, 250, 62, ["*Test di compatibilità", "~il programma protetto fa ancora", "~la stessa cosa?"])
    f.box(350, 124, 250, 62, ["*Fault injection", "~con un guasto, il programma", "~protetto se ne accorge?"])
    f.freccia((575, 76), (575, 100), (185, 100), (185, 122))
    f.freccia((475, 100), (475, 122))
    f.box(60, 212, 250, 44, ["*bug in EDDI", "~i programmi andavano in crash"], "rosso")
    f.box(350, 212, 250, 44, ["*bug in RASM", "~un controllo che mancava"], "rosso")
    f.freccia((185, 186), (185, 210))
    f.freccia((475, 186), (475, 210))
    f.box(60, 276, 250, 32, ["bug report, e il bug è evitato nelle app"], "verde")
    f.box(350, 276, 250, 32, ["corretto con una riga (patch per ASPIS)"], "verde")
    f.freccia((185, 256), (185, 274))
    f.freccia((475, 256), (475, 274))
    f.salva("mappa")


def compilatore():
    f = Fig(176)
    f.testo(27, 52, "somma.c", 10.5, mono=True)
    f.box(68, 22, 126, 56, ["*front-end", "~capisce il C"])
    f.testo(224, 52, "IR", 11, 650)
    f.box(254, 22, 126, 56, ["*middle-end", "~trasforma l'IR"], "blu")
    f.testo(410, 52, "IR", 11, 650)
    f.box(440, 22, 126, 56, ["*back-end", "~scrive codice x86"])
    f.testo(627, 45, "eseguibile", 11)
    f.testo(627, 60, "somma", 10.5, mono=True)
    for a, b in ((52, 66), (194, 214), (234, 252), (380, 400), (420, 438), (566, 594)):
        f.freccia((a, 48), (b, 48))
    f.testo(131, 100, "analisi lessicale,", 10, colore=INK2)
    f.testo(131, 114, "sintattica, semantica", 10, colore=INK2)
    f.testo(131, 134, "clang", 10.5, mono=True)
    f.testo(317, 100, "ottimizzazioni", 10, colore=INK2)
    f.testo(317, 114, "e protezioni: i pass", 10, colore=INK2)
    f.testo(317, 134, "opt", 10.5, mono=True)
    f.testo(503, 100, "scelta delle istruzioni", 10, colore=INK2)
    f.testo(503, 114, "e dei registri", 10, colore=INK2)
    f.testo(503, 134, "clang", 10.5, mono=True)
    f.testo(317, 160, "qui lavora ASPIS", 11, 650, colore=BLU)
    f.salva("compilatore")


def cfg():
    f = Fig(300)
    def blocco(x, y, nome, *c):
        f.box(x, y, 176, 24 + 15 * len(c), ["*" + nome] + ["`" + s for s in c])
    blocco(242, 6, "entry", "s = 0; i = 0;")
    blocco(242, 78, "for.cond", "i < 8 ?")
    blocco(80, 160, "for.body", "s += dati[i];")
    blocco(80, 240, "for.inc", "i++;")
    blocco(404, 160, "for.end", "printf(...);", "return 0;")
    f.freccia((330, 45), (330, 76))
    f.freccia((290, 117), (290, 138), (168, 138), (168, 158), etichetta="vero", ey=-6)
    f.freccia((370, 117), (370, 138), (492, 138), (492, 158), etichetta="falso", ey=-6)
    f.freccia((168, 199), (168, 238))
    f.freccia((80, 260), (40, 260), (40, 97), (240, 97), etichetta="di nuovo alla condizione", ex=100, ey=74)
    f.el.pop()
    f.testo(48, 82, "il ciclo ricomincia", 10.5, anchor="start", colore=INK2)
    f.salva("cfg")


def esiti():
    f = Fig(262)
    dom = [("il programma è terminato?", "no", "hang", "~resta bloccato"),
           ("è stato fermato da un segnale?", "sì", "crash", "~per esempio SIGSEGV"),
           ("un controllo ha dato l'allarme?", "sì", "detected", "~la protezione ha funzionato"),
           ("l'output è quello giusto?", "sì", "masked", "~il guasto non ha avuto effetti")]
    stili = ["neutro", "neutro", "verde", "grigio"]
    for i, (d, r, nome, spiega) in enumerate(dom):
        y = 6 + i * 50
        f.box(40, y, 236, 34, [d])
        f.freccia((276, y + 17), (398, y + 17), etichetta=r, ey=-5)
        f.box(400, y, 220, 34, ["*" + nome, spiega], stili[i], size=10.5, passo=13)
        f.freccia((158, y + 34), (158, y + 48), etichetta={"no": "sì", "sì": "no"}[r], ex=12, ey=3)
    f.box(40, 206, 236, 46, ["*SDC, silent data corruption", "~risultato sbagliato, nessun allarme"], "rosso", size=10.5)
    f.testo(400, 226, "È l'esito peggiore: chi usa il risultato", 10.5, anchor="start", colore=INK2)
    f.testo(400, 241, "non sa di non potersi fidare.", 10.5, anchor="start", colore=INK2)
    f.salva("esiti")


def eddi():
    f = Fig(262)
    f.testo(150, 16, "originale", 11, 650)
    f.testo(510, 16, "copia", 11, 650, colore=BLU)
    f.box(30, 26, 240, 34, ["`t = s + dati[i];"])
    f.box(390, 26, 240, 34, ["`t_dup = s_dup + dati_dup[i_dup];"], "blu", size=10.5)
    f.freccia((150, 60), (150, 82), (290, 82), (290, 98))
    f.freccia((510, 60), (510, 82), (370, 82), (370, 98))
    f.box(230, 100, 200, 40, ["*controllo", "`t == t_dup ?"])
    f.freccia((230, 120), (150, 120), (150, 168), etichetta="uguali", ey=-6, ex=0)
    f.freccia((430, 120), (510, 120), (510, 168), etichetta="diverse", ey=-6, colore=ROSSO)
    f.box(30, 170, 240, 40, ["`s = t;  s_dup = t_dup;", "~si prosegue"], "verde")
    f.box(390, 170, 240, 40, ["`DataCorruption_Handler();", "~il guasto è rilevato"], "rosso")
    f.testo(330, 240, "Un guasto che altera una sola delle due copie viene scoperto al primo controllo.", 10.5, colore=INK2)
    f.salva("eddi")


def firme():
    f = Fig(330)
    def pannello(x0, titolo, a, uscita, t, tf, ff, esito_f, stile_f):
        f.testo(x0 + 155, 16, titolo, 12, 650)
        f.box(x0 + 65, 28, 180, 62 if uscita else 44, a)
        y = 90 if uscita else 72
        f.freccia((x0 + 110, y), (x0 + 110, 112), (x0 + 72, 112), (x0 + 72, 148), colore=VERDE)
        f.freccia((x0 + 200, y), (x0 + 200, 112), (x0 + 238, 112), (x0 + 238, 148), colore=ROSSO, tratteggio=True)
        f.testo(x0 + 66, 106, "giusto", 10, colore=VERDE)
        f.testo(x0 + 252, 106, "salto invertito", 10, colore=ROSSO)
        f.box(x0 + 2, 150, 146, 92, tf)
        f.box(x0 + 162, 150, 146, 92, ff)
        f.box(x0 + 2, 254, 146, 34, ["firma giusta: prosegue"], "verde", size=10.5)
        f.box(x0 + 162, 254, 146, 34, esito_f, stile_f, size=10.5)
        f.freccia((x0 + 75, 242), (x0 + 75, 252))
        f.freccia((x0 + 235, 242), (x0 + 235, 252))
    pannello(4, "CFCSS", ["*A", "`S = 0001"], False, None,
             ["*T", "~ha firma 0010", "`S = S ^ 0011", "`  = 0010"],
             ["*F", "~ha firma 0100", "`S = S ^ 0101", "`  = 0100"],
             ["firma giusta: prosegue!"], "rosso")
    pannello(346, "RASM", ["*A", "`S = 100;  c è vera", "`S = S - 55 = 45"], True, None,
             ["*T", "~ha firma 40", "`S = S - 5", "`  = 40"],
             ["*F", "~ha firma 60", "`S = S - 9", "`  = 36"],
             ["36 ≠ 60: rilevato"], "verde")
    f.linea(330, 10, 330, 300)
    f.testo(159, 316, "l'arco A → F esiste, quindi va bene", 10.5, colore=INK2)
    f.testo(501, 316, "la firma ricorda che c era vera", 10.5, colore=INK2)
    f.salva("firme")


def pipeline():
    f = Fig(170)
    passi = [("clang -O0", "da C a IR", "neutro"), ("llvm-link", "un solo modulo", "neutro"),
             ("strip, lower-switch", "preparazione", "neutro"), ("func-ret-to-ref", "risultati tramite puntatore", "blu"),
             ("eddi-verify", "protezione dei dati", "blu"), ("simplifycfg", "unisce i blocchi inutili", "neutro"),
             ("rasm-verify", "controllo del flusso", "blu"), ("duplicate-globals", "variabili globali", "blu"),
             ("clang", "da IR a eseguibile", "neutro")]
    w, h, gap = 122, 46, 12
    for i, (nome, cosa, stile) in enumerate(passi):
        riga, col = divmod(i, 5)
        x = 1 + col * (w + gap)
        y = 8 + riga * 78
        f.box(x, y, w, h, ["`" + nome, "~" + cosa], stile, size=9.4, passo=14.5)
        f.testo(x + 8, y - 0.5 + 10, str(i + 1), 8, 650, anchor="start", colore=MUTED)
        if col < 4 and i < 8:
            f.freccia((x + w, y + h / 2), (x + w + gap - 1, y + h / 2))
    f.freccia((1 + 4 * (w + gap) + w / 2, 54), (1 + 4 * (w + gap) + w / 2, 70), (62, 70), (62, 84))
    f.box(8, 146, 12, 12, [], "blu", r=2)
    f.testo(26, 156, "pass di ASPIS", 10, anchor="start", colore=INK2)
    f.box(118, 146, 12, 12, [], "neutro", r=2)
    f.testo(136, 156, "programmi e pass standard di LLVM", 10, anchor="start", colore=INK2)
    f.salva("pipeline")


def blocco():
    f = Fig(240)
    f.testo(112, 16, "prima", 11, 650)
    f.testo(440, 16, "dopo EDDI", 11, 650)
    f.box(12, 28, 200, 92, ["`%t = add %s, %x", "`store %t, ptr %s.addr", "`..."], size=10.5)
    f.freccia((222, 74), (262, 74), spessore=1.8)
    f.box(282, 28, 316, 102, ["*VerificationBB", "`%t    = add %s, %x", "`%t2   = add %s2, %x2", "`%ok   = icmp eq %t, %t2",
                             "`br %ok, label %continua, label %ErrBB"], "blu", size=10.2)
    f.box(262, 176, 180, 52, ["*continua", "`store %t, ptr %s.addr", "`store %t2, ptr %s2.addr"], size=9.8, passo=13.5)
    f.box(470, 176, 180, 52, ["*ErrBB", "`call @DataCorruption_Handler", "`unreachable"], "rosso", size=9.8, passo=13.5)
    f.freccia((352, 130), (352, 174), etichetta="copie uguali", ex=-40, ey=4)
    f.freccia((560, 130), (560, 174), colore=ROSSO, etichetta="copie diverse", ex=42, ey=4)
    f.testo(112, 146, "un blocco solo", 10.5, colore=INK2)
    f.salva("blocco")


def bug_eddi():
    f = Fig(268)
    f.testo(160, 16, "un buffer: la copia serve", 11.5, 650)
    f.testo(500, 16, "una stringa letterale: crash", 11.5, 650)
    f.linea(330, 6, 330, 258)
    # sinistra
    f.box(14, 34, 84, 30, ["`buf"])
    f.box(14, 100, 84, 30, ["`buf_dup"], "blu")
    f.box(150, 34, 164, 30, ["`\"ciao\\0...\"  "], size=11)
    f.box(150, 100, 164, 30, ["~contenuto vecchio"], "blu", size=11)
    f.freccia((98, 49), (148, 49))
    f.freccia((98, 115), (148, 115))
    f.freccia((232, 64), (232, 98), colore=VERDE, etichetta="8 byte", ex=26, ey=3)
    f.testo(160, 160, "la funzione di libreria ha scritto solo in buf:", 10.5, colore=INK2)
    f.testo(160, 175, "EDDI riporta il valore nella copia", 10.5, colore=INK2)
    f.testo(160, 205, "(copia 8 byte, qualunque sia la dimensione:", 10.5, colore=INK2)
    f.testo(160, 220, "sbagliato anche qui, ma di solito non si vede)", 10.5, colore=INK2)
    # destra
    f.box(350, 34, 84, 30, ["`label"])
    f.box(350, 100, 84, 30, ["`label_dup"], "blu")
    f.box(490, 60, 160, 44, ["`\"hello\"", "~.rodata: sola lettura"], "grigio")
    f.freccia((434, 49), (488, 74))
    f.freccia((434, 115), (488, 92))
    f.freccia((590, 104), (590, 130), (540, 130), (540, 107), colore=ROSSO, etichetta="8 byte", ex=0, ey=15)
    f.testo(500, 175, "le due copie del puntatore sono lo stesso indirizzo:", 10.5, colore=INK2)
    f.testo(500, 190, "la scrittura cade in memoria di sola lettura", 10.5, colore=INK2)
    f.box(430, 208, 140, 32, ["*SIGSEGV"], "rosso")
    f.salva("bug-eddi")


def bug_rasm():
    f = Fig(292)
    f.testo(160, 16, "prima della correzione", 11.5, 650)
    f.testo(500, 16, "dopo la correzione", 11.5, 650)
    f.linea(330, 6, 330, 282)
    for x0 in (0, 340):
        f.box(x0 + 60, 28, 200, 36, ["*blocco con il salto", "`S = S - (c ? -3 : -5)"], size=10.5, passo=14)
    # prima
    f.freccia((160, 64), (160, 110), colore=ROSSO, tratteggio=True, etichetta="salto invertito", ex=48, ey=3)
    f.box(40, 112, 240, 52, ["*VerificationBB3", "`S = 26        // reimposta", "`store ...     // la scrittura del programma"],
          "rosso", size=9.8, passo=14)
    f.freccia((160, 164), (160, 196))
    f.box(40, 198, 240, 34, ["i controlli successivi trovano S giusta"], "neutro", size=10.5)
    f.testo(160, 258, "la prova dell'errore è stata cancellata:", 10.5, colore=INK2)
    f.testo(160, 273, "nessun allarme, risultato sbagliato (SDC)", 10.5, colore=INK2)
    # dopo
    f.freccia((500, 64), (500, 110), colore=ROSSO, tratteggio=True, etichetta="salto invertito", ex=48, ey=3)
    f.box(380, 112, 240, 52, ["*RASM_Verification_BB3", "`S = S - 1", "`S == 26 ?     // no: vale 24"], "blu", size=9.8, passo=14)
    f.freccia((430, 164), (430, 196), etichetta="sì", ex=-12, ey=3)
    f.freccia((570, 164), (570, 196), colore=ROSSO, etichetta="no", ex=14, ey=3)
    f.box(350, 198, 150, 34, ["VerificationBB3"], "neutro", size=10.5)
    f.box(512, 198, 142, 34, ["`SigMismatch_Handler"], "verde", size=10)
    f.testo(500, 258, "il blocco di EDDI ha il suo controllo,", 10.5, colore=INK2)
    f.testo(500, 273, "come tutti gli altri: guasto rilevato", 10.5, colore=INK2)
    f.salva("bug-rasm")


def esperimento():
    f = Fig(250)
    f.testo(100, 16, "una volta per programma", 10.5, 650, colore=INK2)
    f.testo(440, 16, "per ognuno dei 500 esperimenti", 10.5, 650, colore=INK2)
    f.box(8, 28, 186, 62, ["*golden run con valgrind", "~quante volte è eseguita", "~ogni istruzione"])
    f.box(8, 148, 186, 62, ["*esecuzione normale", "~l'output di riferimento", "~(golden output)"])
    f.linea(212, 8, 212, 222)
    f.box(230, 28, 190, 62, ["*sorteggio", "~un'istruzione, il suo passaggio k,", "~il registro e il bit"], size=10.5)
    f.box(462, 28, 190, 98, ["*gdb", "`break *indirizzo", "`ignore 1 k-1", "`run", "`set $rax = ...", "`continue"], "blu", size=10.2,
          passo=14)
    f.box(462, 156, 190, 46, ["*output, codice d'uscita,", "*eventuale segnale"], size=10.5)
    f.box(230, 148, 190, 62, ["*classificazione", "~masked, detected, crash,", "~hang oppure SDC"], "verde", size=10.5)
    f.freccia((194, 59), (228, 59))
    f.freccia((420, 59), (460, 59))
    f.freccia((557, 126), (557, 154))
    f.freccia((462, 179), (422, 179))
    f.freccia((194, 179), (228, 179))
    f.testo(330, 238, "4 applicazioni × 6 configurazioni × 2 tipi di guasto × 500 = 24.000 esperimenti", 10.5, colore=INK2)
    f.salva("esperimento")


def aes():
    f = Fig(150)
    f.box(6, 34, 84, 56, ["*blocco", "~16 byte"])
    nomi = [("AddRoundKey", "XOR con la chiave"), ("SubBytes", "sostituisce i byte"), ("ShiftRows", "ruota le righe"),
            ("MixColumns", "mescola le colonne"), ("AddRoundKey", "XOR con la chiave")]
    xs = [102, 222, 322, 422, 526]
    ws = [100, 92, 92, 96, 100]
    for (n, c), x, w in zip(nomi, xs, ws):
        f.box(x, 34, w, 56, ["*" + n, "~" + c], "neutro" if x == 102 else "blu", size=9.6, passo=14)
    f.freccia((90, 62), (100, 62))
    for x, w, x2 in zip(xs, ws, xs[1:]):
        f.freccia((x + w, 62), (x2 - 1, 62))
    f.freccia((576, 90), (576, 112), (268, 112), (268, 92), colore=BLU)
    f.testo(422, 128, "10 giri (nell'ultimo manca MixColumns), ognuno con una chiave diversa", 10.5, colore=BLU)
    f.freccia((626, 62), (650, 62))
    f.testo(659, 78, "cifrato", 9, anchor="end", colore=INK2)
    f.salva("aes")


def farfalla():
    f = Fig(140)
    f.testo(90, 38, "a", 13, 650)
    f.testo(90, 106, "b", 13, 650)
    f.box(150, 84, 66, 34, ["× w"], "blu", size=12)
    f.freccia((104, 101), (148, 101))
    f.box(330, 17, 60, 34, ["+"], size=14)
    f.box(330, 84, 60, 34, ["−"], size=14)
    f.freccia((104, 34), (328, 34))
    f.freccia((216, 101), (328, 101))
    f.freccia((250, 34), (330, 88))
    f.freccia((250, 101), (330, 47))
    f.freccia((390, 34), (440, 34))
    f.freccia((390, 101), (440, 101))
    f.testo(450, 38, "a + w·b", 12, anchor="start")
    f.testo(450, 105, "a − w·b", 12, anchor="start")
    f.testo(330, 134, "256 campioni: 8 passate da 128 farfalle ciascuna", 10.5, colore=INK2)
    f.salva("farfalla")


def albero():
    f = Fig(236)
    nodi = {"11": (250, 22), "a": (150, 74), "6": (350, 74), "2": (270, 128), "4": (430, 128),
            "c": (230, 184), "d": (310, 184), "b": (390, 184), "r": (470, 184)}
    foglie = {"a": "5", "b": "2", "r": "2", "c": "1", "d": "1"}
    codici = {"a": "0", "c": "100", "d": "101", "b": "110", "r": "111"}
    for p, s, d in (("11", "a", "6"), ("6", "2", "4"), ("2", "c", "d"), ("4", "b", "r")):
        for figlio, bit in ((s, "0"), (d, "1")):
            (x1, y1), (x2, y2) = nodi[p], nodi[figlio]
            f.linea(x1, y1 + 12, x2, y2 - 14, INK2, 1.2)
            f.el.append('<circle cx="%.1f" cy="%.1f" r="8" fill="#ffffff"/>' % ((x1 + x2) / 2, (y1 + y2) / 2 - 1))
            f.testo((x1 + x2) / 2, (y1 + y2) / 2 + 3, bit, 11, 650, colore=BLU)
    for n, (x, y) in nodi.items():
        if n in foglie:
            f.box(x - 26, y - 14, 52, 28, ["*" + n + "  (" + foglie[n] + ")"], "blu", size=11)
            f.testo(x, y + 30, codici[n], 11, mono=True, colore=INK2)
        else:
            f.el.append('<circle cx="%d" cy="%d" r="13" fill="#ffffff" stroke="%s" stroke-width="1.2"/>' % (x, y, MUTED))
            f.testo(x, y + 4, n, 11)
    f.testo(540, 60, "abracadabra", 12, 650, mono=True)
    f.testo(540, 82, "11 lettere × 8 bit = 88 bit", 10.5, colore=INK2)
    f.testo(540, 98, "con Huffman: 23 bit", 10.5, colore=INK2)
    f.salva("huffman")


def pid():
    f = Fig(170)
    f.testo(46, 52, "riferimento", 10.5)
    f.testo(46, 66, "(velocità voluta)", 9.5, colore=INK2)
    f.el.append('<circle cx="130" cy="78" r="13" fill="#ffffff" stroke="%s" stroke-width="1.2"/>' % MUTED)
    f.testo(130, 82, "−", 14)
    f.freccia((20, 78), (115, 78))
    f.box(200, 54, 120, 48, ["*PID", "~calcola la tensione"], "blu", size=10.5)
    f.freccia((143, 78), (198, 78), etichetta="errore", ey=-6)
    f.box(410, 54, 110, 48, ["*motore", "~simulato"], size=10.5)
    f.freccia((320, 78), (408, 78), etichetta="tensione", ey=-6)
    f.freccia((465, 18), (465, 52), etichetta="disturbo di coppia", ex=8, ey=-4, anchor="start")
    f.freccia((520, 78), (640, 78), etichetta="velocità", ey=-6)
    f.box(270, 122, 120, 36, ["*encoder", "~misura a scatti"], size=10, passo=13)
    f.freccia((590, 78), (590, 140), (392, 140))
    f.freccia((268, 140), (130, 140), (130, 93))
    f.salva("pid")


# ---- grafici dei risultati ----------------------------------------------------------------
CONFIG = ["baseline", "EDDI", "CFCSS", "RASM", "EDDI+CFCSS", "EDDI+RASM"]
APP = ["aes128", "fft", "huffman", "pid_control"]
SERIE = "#257de0"


def virgola(x, cifre):
    """Con la virgola, arrotondato per eccesso sul 5 come le tabelle del report."""
    return str(Decimal(repr(round(x, 9))).quantize(Decimal(1).scaleb(-cifre), ROUND_HALF_UP)).replace(".", ",")


def leggi(nome):
    with open(os.path.join(RIS, nome)) as f:
        return list(csv.DictReader(f))


def barra(f, x, y, w, h, colore, r=4):
    """Barra orizzontale: quadrata alla base, arrotondata alla fine."""
    r = min(r, w)
    f.el.append('<path d="M%.1f %.1f h%.1f a%.1f %.1f 0 0 1 %.1f %.1f v%.1f a%.1f %.1f 0 0 1 -%.1f %.1f h-%.1f z" fill="%s"/>'
                % (x, y, w - r, r, r, r, r, h - 2 * r, r, r, r, r, w - r, colore))


def costo():
    m = {(r["application"], r["config"]): r for r in leggi("metrics.csv")}
    f = Fig(206)
    pannelli = [("Istruzioni eseguite", "executed_instructions", 100, 205, 6),
                ("Dimensione del codice", "text_bytes", 400, 205, 15)]
    for titolo, campo, x0, w, massimo in pannelli:
        f.testo(x0, 16, titolo + " (baseline = 1)", 11, 650, anchor="start")
        for i, c in enumerate(CONFIG):
            v = math.exp(sum(math.log(int(m[(a, c)][campo]) / int(m[(a, "baseline")][campo])) for a in APP) / 4)
            y = 32 + i * 27
            barra(f, x0, y, w * v / massimo, 15, SERIE if c != "baseline" else "#a9a89f")
            f.testo(x0 + w * v / massimo + 6, y + 11.5, virgola(v, 2) + "x", 10.5, anchor="start")
            if x0 == 100:
                f.testo(x0 - 8, y + 11.5, c, 10.5, anchor="end")
        f.linea(x0, 26, x0, 190, MUTED)
    f.salva("costo")


def somme(modello):
    acc = collections.defaultdict(collections.Counter)
    for r in leggi("outcomes.csv"):
        if r["model"] == modello:
            for k in ("n", "masked", "detected_data", "detected_cfc", "crash", "hang", "sdc"):
                acc[r["config"]][k] += int(r[k])
    return acc


def wilson(k, n, z=1.96):
    p, den = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def sdc_registri():
    acc = somme("reg")
    f = Fig(222)
    x0, w, massimo = 110, 480, 3.0
    X = lambda v: x0 + w * v / massimo
    for t in range(0, 4):
        f.linea(X(t), 12, X(t), 184, "#e6e5de")
        f.testo(X(t), 200, "%d%%" % t, 10, colore=INK2)
    f.testo(X(1.5), 217, "SDC sui bit-flip nei registri (punto: percentuale osservata; linea: intervallo al 95%)", 10.5, colore=INK2)
    for i, c in enumerate(CONFIG):
        k, n = acc[c]["sdc"], acc[c]["n"]
        lo, hi = wilson(k, n)
        y = 26 + i * 28
        f.testo(x0 - 12, y + 4, c, 10.5, anchor="end")
        f.linea(X(100 * lo), y, X(100 * hi), y, SERIE, 2)
        for v in (lo, hi):
            f.linea(X(100 * v), y - 4, X(100 * v), y + 4, SERIE, 1.5)
        f.el.append('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (X(100 * k / n), y, SERIE))
        f.testo(X(100 * hi) + 8, y + 4, "%d su %d" % (k, n), 10.5, anchor="start", colore=INK2)
    f.salva("sdc-registri")


def esiti_salti():
    acc = somme("branch")
    f = Fig(238)
    voci = [("masked", "#dedcd3", "masked", INK), ("detected_data", "#1757ac", "rilevato da EDDI", "#ffffff"),
            ("detected_cfc", "#6aabf1", "rilevato dalle firme", INK), ("sdc", "#dc3c3d", "SDC", "#ffffff")]
    x0, w = 110, 520
    x = x0
    for _, colore, nome, _ in voci:
        f.el.append('<rect x="%.1f" y="6" width="11" height="11" rx="2" fill="%s"/>' % (x, colore))
        f.testo(x + 16, 15.5, nome, 10.5, anchor="start", colore=INK2)
        x += 34 + len(nome) * 6.1
    for i, c in enumerate(CONFIG):
        y, x, n = 32 + i * 31, x0, acc[c]["n"]
        f.testo(x0 - 10, y + 14.5, c, 10.5, anchor="end")
        parti = [(k, colore, testo) for k, colore, _, testo in voci if acc[c][k]]
        for k, colore, testo in parti:
            q = 100 * acc[c][k] / n
            larg = w * q / 100
            valore = virgola(q, 2).rstrip("0").rstrip(",") if k == "sdc" else virgola(q, 1)
            f.el.append('<rect x="%.1f" y="%d" width="%.1f" height="21" rx="2" fill="%s"/>' % (x, y, max(larg - 2, 1), colore))
            if larg > 34:
                f.testo(x + larg / 2 - 1, y + 14.5, valore, 10.5, colore=testo)
            elif k == "sdc":
                f.testo(x + larg + 4, y + 14.5, valore, 10.5, anchor="start")
            x += larg
    f.testo(x0 + w / 2, 232, "esito di 2000 salti invertiti per configurazione, in percentuale", 10.5, colore=INK2)
    f.salva("esiti-salti")


if __name__ == "__main__":
    os.makedirs(os.path.join(QUI, "figure"), exist_ok=True)
    for disegna in (mappa, compilatore, cfg, esiti, eddi, firme, pipeline, blocco, bug_eddi, bug_rasm, esperimento,
                    aes, farfalla, albero, pid, costo, sdc_registri, esiti_salti):
        disegna()
    print("scritte", len(os.listdir(os.path.join(QUI, "figure"))), "figure in", os.path.join(QUI, "figure"))
