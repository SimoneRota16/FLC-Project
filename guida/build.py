#!/usr/bin/env python3
"""Costruisce la guida: capitoli/*.md (in ordine) -> guida.html (pandoc) ->
guida.pdf (Chromium attraverso Playwright, come il report).

I titoli si numerano da soli e i rimandi si scrivono con l'identificatore del
titolo: "# Il laboratorio {#lab}" ... "vedi il capitolo [[lab]]". Le figure
sono in figure/ (python3 figure.py le ridisegna).

Uso: python3 build.py [--no-pdf]
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

PDF_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + process.argv[2], { waitUntil: 'load' });
  await page.emulateMedia({ media: 'print' });
  await page.pdf({
    path: process.argv[3], format: 'A4', printBackground: true, preferCSSPageSize: true,
    outline: true, tagged: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;font-family:Inter,sans-serif;font-size:7.5pt;color:#898781;' +
      'text-align:center;"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
  });
  await browser.close();
})();
"""


def numera(text):
    """Numera capitoli, sezioni e appendici e risolve i rimandi [[id]]."""
    numeri, out, cap, sez, app = {}, [], 0, 0, 0
    codice = False
    for line in text.split("\n"):
        if line.startswith("```"):
            codice = not codice
        m = None if codice else re.match(r"^(#{1,2}) (.*?)\s*(\{([^}]*)\})?$", line)
        if m:
            attr = m.group(4) or ""
            ident = re.search(r"#([\w-]+)", attr)
            if m.group(1) == "#":
                if ".parte" in attr or ".unnumbered" in attr:
                    etichetta = ""
                    num = None
                elif ".appendice" in attr:
                    app, sez = app + 1, 0
                    num = chr(64 + app)
                    etichetta = "Appendice %s. " % num
                else:
                    cap, sez, app = cap + 1, 0, 0
                    num = str(cap)
                    etichetta = num + ". "
            elif num is None:
                etichetta = ""
            else:
                sez += 1
                etichetta = "%s.%d " % (num, sez)
            if ident and etichetta:
                numeri[ident.group(1)] = etichetta.replace("Appendice ", "").strip().rstrip(".")
            elif etichetta:
                # un identificatore senza accenti: serve a ritrovare la pagina nel PDF
                attr = ("#sez-%s-%d " % (num, sez) if m.group(1) == "##" else "#cap-%s " % num) + attr
            line = "%s %s%s%s" % (m.group(1), etichetta, m.group(2), " {%s}" % attr if attr else "")
        elif not codice and re.match(r"\s*\d{2,}[.)](\s|$)", line):
            sys.exit("questa riga diventerebbe la voce di un elenco: " + line)
        elif not codice and line.startswith("### "):
            # le sottosezioni non hanno numero: un rimando porta il numero della sezione che le contiene
            ident = re.search(r"\{[^}]*#([\w-]+)", line)
            if ident:
                numeri[ident.group(1)] = "%s.%d" % (num, sez)
        out.append(line)
    # i rimandi si risolvono solo fuori dal codice (in TOML "[[tests]]" ha un altro significato)
    pezzi = re.split(r"(^```.*?^```$|`[^`\n]+`)", "\n".join(out), flags=re.M | re.S)
    mancanti = {i for p in pezzi[::2] for i in re.findall(r"\[\[([\w-]+)\]\]", p)} - set(numeri)
    if mancanti:
        sys.exit("rimandi senza destinazione: " + ", ".join(sorted(mancanti)))
    pezzi[::2] = [re.sub(r"\[\[([\w-]+)\]\]", lambda m: "[%s](#%s)" % (numeri[m.group(1)], m.group(1)), p)
                  for p in pezzi[::2]]
    return "".join(pezzi)


def pdf(html, out):
    js = os.path.join(HERE, ".pdf.js")
    with open(js, "w") as f:
        f.write(PDF_JS)
    try:
        subprocess.run(["node", js, html, out], check=True, cwd=HERE)
    finally:
        os.remove(js)


def indice(html, pagine):
    """Scrive i numeri di pagina nell'indice (pagine: {id: pagina}; vuoto = segnaposto)."""
    text = open(html).read()
    toc = re.search(r'<nav id="TOC".*?</nav>', text, re.S)
    nuovo = re.sub(r'<span class="pag">[^<]*</span>', "", toc.group(0))
    nuovo = re.sub(r'(<a href="#([^"]+)"[^>]*>)(.*?)</a>', lambda m: '%s<span class="voce">%s</span>'
                   '<span class="pag">%s</span></a>' % (m.group(1), re.sub(r'</?span[^>]*>', "", m.group(3)),
                                                       pagine.get(m.group(2), "00")), nuovo, flags=re.S)
    with open(html, "w") as f:
        f.write(text.replace(toc.group(0), nuovo))


def destinazioni(path):
    out = subprocess.run(["pdfinfo", "-dests", path], capture_output=True, text=True, check=True).stdout
    return {m.group(2): int(m.group(1)) for m in re.finditer(r'^\s*(\d+) \[.*?\] "(.*)"$', out, re.M)}


def main():
    chapters = sorted(glob.glob(os.path.join(HERE, "capitoli", "*.md")))
    text = numera("\n\n".join(open(c).read() for c in chapters))
    full = os.path.join(HERE, "guida.full.md")
    with open(full, "w") as f:
        f.write(text)
    html = os.path.join(HERE, "guida.html")
    try:
        subprocess.run(["pandoc", full, "--from", "markdown", "--to", "html5", "--standalone", "--toc",
                        "--toc-depth=2", "--columns", "10000", "--css", "stile.css", "--embed-resources",
                        "--metadata", "lang=it", "-o", html], check=True, cwd=HERE)
    finally:
        os.remove(full)
    with open(html) as f:
        text = f.read()
    # l'indice va dopo la prima pagina, che dice come usare la guida
    toc = re.search(r'<nav id="TOC".*?</nav>\n', text, re.S).group(0)
    text = text.replace(toc, "")
    parte = re.search(r'<h1 class="[^"]*parte|<h1[^>]*class="[^"]*parte', text).start()
    text = text[:parte] + toc + text[parte:]
    # una frase che annuncia una figura, un listato o un elenco resta sulla stessa pagina
    text = re.sub(r"<p>((?:(?!</p>).)*:)</p>(?=\s*<(?:pre|div class=\"sourceCode|table|figure|ul|ol))",
                  r'<p class="segue">\1</p>', text, flags=re.S)
    # solo le tabelle lunghe si possono spezzare fra due pagine
    text = re.sub(r"<table(.*?)</table>", lambda m: "<table%s%s</table>" % (
        ' class="lunga"' if m.group(1).count("<tr") > 11 else "", m.group(1)), text, flags=re.S)
    with open(html, "w") as f:
        f.write(text)
    print("scritto", html)
    if "--no-pdf" in sys.argv:
        return
    out = os.path.join(HERE, "guida.pdf")
    # due passate: la prima dice in che pagina cade ogni titolo, la seconda lo scrive nell'indice
    indice(html, {})
    pdf(html, out)
    pagine = destinazioni(out)
    indice(html, pagine)
    pdf(html, out)
    if destinazioni(out) != pagine:
        sys.exit("le pagine sono cambiate fra le due passate")
    print("scritto", out)


if __name__ == "__main__":
    main()
