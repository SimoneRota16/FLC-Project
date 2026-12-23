#!/usr/bin/env python3
"""Gli esperimenti del laboratorio (capitolo "Il laboratorio" della guida).

Compila i quattro programmi con clang, cerca nel codice macchina le istruzioni
da colpire (gli indirizzi cambiano con la versione del compilatore) e, per ogni
esperimento, stampa i comandi di gdb, li esegue e controlla il risultato.

Uso:  python3 esperimenti.py          tutti gli esperimenti
      python3 esperimenti.py 2 5      solo il 2 e il 5
Servono Linux x86-64, clang e gdb.
"""
import os
import re
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
PROGRAMMI = {
    "somma": ["somma.c"],
    "somma_eddi": ["somma_eddi.c"],
    "firme_cfcss": ["-DCFCSS", "firme.c"],
    "firme_rasm": ["-DRASM", "firme.c"],
    "firme_bug": ["-DRASM", "-DBUG", "firme.c"],
    "stringa": ["stringa.c"],
}
SOMMA = [r"add .*%eax", r"mov +%eax,"]                 # la store che salva la somma
CICLO = [r"cmpl +\$0x8,", r"j(?!mp)"]                  # il salto che decide se uscire dal ciclo
STAMPA = [r"mov .*,%esi", r""]                         # subito dopo aver caricato il valore da stampare
IF = [r"cmpl +\$0x0,", r"j(?!mp)"]                     # il salto dell'if di firme.c
ALTRO = "l'altro successore del salto"
# numero: (titolo, programma, istruzione da colpire, passaggio, guasto, cosa ci si aspetta)
ESPERIMENTI = {
    1: ("un registro che non serve", "somma", SOMMA, 4, "set $rbx = $rbx ^ (1 << 4)", "somma = 31"),
    2: ("il valore calcolato", "somma", SOMMA, 4, "set $eax = $eax ^ (1 << 4)", "somma = 47"),
    3: ("il puntatore allo stack", "somma", SOMMA, 4, "set $rbp = (long) $rbp ^ (1L << 40)", "SIGSEGV"),
    4: ("un salto invertito", "somma", CICLO, 4, ALTRO, "somma = 8"),
    5: ("EDDI: il valore calcolato", "somma_eddi", SOMMA, 4, "set $eax = $eax ^ (1 << 4)", "DataCorruption"),
    6: ("EDDI: un salto invertito", "somma_eddi", CICLO, 4, ALTRO, "somma = 8"),
    7: ("EDDI: fra il controllo e l'uso", "somma_eddi", STAMPA, 1, "set $esi = $esi ^ (1 << 4)", "somma = 15"),
    8: ("CFCSS: un salto invertito", "firme_cfcss", IF, 1, ALTRO, "r = 200"),
    9: ("RASM: un salto invertito", "firme_rasm", IF, 1, ALTRO, "SigMismatch"),
    10: ("RASM con il bug: un salto invertito", "firme_bug", IF, 1, ALTRO, "r = 200"),
    11: ("il bug di EDDI, senza nessun guasto", "stringa", None, 0, None, "SIGSEGV"),
}


def istruzioni(prog):
    """[(distanza dall'inizio di main, istruzione)] del main di prog."""
    out = subprocess.run(["objdump", "-d", "--no-show-raw-insn", "--disassemble=main", prog],
                         capture_output=True, text=True, check=True).stdout
    righe = [(int(a, 16), i) for a, i in re.findall(r"^ +([0-9a-f]+):\t(.*)$", out, re.M)]
    return [(a - righe[0][0], i) for a, i in righe], righe[0][0]


def comandi(prog, dove, passaggio, guasto):
    """I comandi di gdb dell'esperimento."""
    if dove is None:
        return ["run", "x/i $pc", "x/s $rax"]
    codice, main = istruzioni(prog)
    n = 0
    for cerca in dove:                                 # le espressioni si cercano in ordine
        n = next(i for i in range(n, len(codice)) if re.search(cerca, codice[i][1])) + 1
    punto = codice[n - 1][0]
    cmd = ["break *main+%d" % punto] + (["ignore 1 %d" % (passaggio - 1)] if passaggio > 1 else []) + ["run", "x/i $pc"]
    if guasto == ALTRO:
        dest = int(codice[n - 1][1].split()[1], 16) - main
        preso = codice[n - 1][1].startswith("jl")      # con jl il ciclo continua se il salto e' preso
        cmd += ["stepi", "print $pc", "set $pc = main+%d" % (codice[n][0] if preso else dest)]
    else:
        cmd += [guasto]
    return cmd + ["delete", "continue"]


def main():
    scelti = [int(a) for a in sys.argv[1:]] or sorted(ESPERIMENTI)
    sbagliati = 0
    with tempfile.TemporaryDirectory() as tmp:
        for nome in {ESPERIMENTI[n][1] for n in scelti}:
            subprocess.run(["clang", "-O0", "-o", os.path.join(tmp, nome)] +
                           [a if a.startswith("-") else os.path.join(QUI, a) for a in PROGRAMMI[nome]], check=True)
        for n in scelti:
            titolo, nome, dove, passaggio, guasto, atteso = ESPERIMENTI[n]
            prog = os.path.join(tmp, nome)
            cmd = comandi(prog, dove, passaggio, guasto)
            res = subprocess.run(["gdb", "-q", "-batch", "-nx", "-iex", "set debuginfod enabled off"] +
                                 [x for c in cmd for x in ("-ex", c)] + [prog],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            utile = [r for r in res.stdout.splitlines() if re.search(
                r"^=>|^\$\d|somma =|r = \d|FAULT|SIGSEGV|exited|\t\"", r) and "libthread" not in r]
            ok = atteso in res.stdout
            sbagliati += not ok
            print("\n== Esperimento %d: %s (%s)" % (n, titolo, nome))
            print("\n".join("   (gdb) " + c for c in cmd))
            print("\n".join("   " + r for r in utile))
            print("   -> %s: atteso \"%s\"" % ("come previsto" if ok else "DIVERSO DAL PREVISTO", atteso))
    sys.exit(1 if sbagliati else 0)


if __name__ == "__main__":
    main()
