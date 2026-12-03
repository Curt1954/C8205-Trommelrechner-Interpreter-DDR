#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueft, ob jede Ablauftabelle (Bst. x.y) der Datei "Funktionale Nachprogrammierung BIS-Bausteine.md"
auf einer eigenen Seite beginnt und vollstaendig darauf passt; erzeugt dazu ein Pruef-PDF.

Version: 0.01-001
Aufruf: python3 bausteine_tabellen_pdf.py [--quer] [--pdf <datei>] [<md-Datei>]
Voraussetzung: pandoc, wkhtmltopdf, pdftotext (poppler). Nur Pruefhilfe, kein Ersatz fuer das PDF-Skript des Inhabers.
Annahmen: A4 hochkant (mit --quer: quer), Schrift DejaVu Sans, Rand 10 mm; wkhtmltopdf skaliert die Tabelle auf die
Seitenbreite, die Schriftgroesse aendert das Ergebnis daher nicht (gemessen wird das Verhaeltnis Tabellenhoehe zu Seitenhoehe). Rueckgabecode 0 = jede Tabelle
auf genau einer Seite, 1 = mindestens eine Tabelle laeuft auf die naechste Seite, 2 = Werkzeug fehlt.
"""
import argparse, os, re, subprocess, sys, tempfile

STD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'markdown-dateien',
                   'Funktionale Nachprogrammierung BIS-Bausteine.md')

def abschnitt(text):
    """Der Abschnitt 'Ablauf der Externbefehle' bis zur naechsten ##-Ueberschrift."""
    m = re.search(r'^## Ablauf der Externbefehle.*$', text, re.M)
    rest = text[m.end():]
    n = re.search(r'^## ', rest, re.M)
    rest = rest[:n.start()] if n else rest
    i = rest.find('### Bst.')
    return rest[i:]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('md', nargs='?', default=STD)
    ap.add_argument('--quer', action='store_true')
    ap.add_argument('--pdf', default='')
    a = ap.parse_args()
    try:
        text = open(a.md, encoding='utf-8').read()
        # Seitenumbruchmarken (fuer andere Umsetzer) stoeren pandoc nicht; hier steuert das CSS den Umbruch
        html = subprocess.run(['pandoc', '-f', 'markdown+pipe_tables+raw_html', '-t', 'html'],
                              input=abschnitt(text), capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        print('pandoc fehlt oder Fehler:', e); return 2
    pt = 7.0
    css = ("body{font-family:'DejaVu Sans',sans-serif;font-size:%gpt;margin:0}"
           "h3{font-size:%gpt;margin:0 0 4px 0;page-break-before:always;page-break-after:avoid}"
           "h3:first-of-type{page-break-before:auto}"
           "table{border-collapse:collapse;width:100%%;table-layout:fixed}"
           "th,td{border:0.5pt solid #444;padding:2px 3px;vertical-align:top;word-wrap:break-word}"
           "th:first-child,td:first-child{width:4%%}tr{page-break-inside:avoid}") % (pt, pt + 3)
    pdf = a.pdf or os.path.join(tempfile.gettempdir(), 'bausteine_tabellen.pdf')
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write("<html><head><meta charset='utf-8'><style>%s</style></head><body>%s</body></html>" % (css, html))
        h = f.name
    try:
        subprocess.run(['wkhtmltopdf', '-q', '-O', 'Landscape' if a.quer else 'Portrait', '-s', 'A4',
                        '-T', '10mm', '-B', '10mm', '-L', '10mm', '-R', '10mm', h, pdf],
                       capture_output=True, check=True)
        box = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        print('wkhtmltopdf/pdftotext fehlt oder Fehler:', e); return 2
    finally:
        os.unlink(h)
    seiten = box.split('<page ')[1:]
    tab, schlecht = [], 0          # je Tabelle: [Name, Seitenzahl, Fuellung der letzten Seite]
    for p in seiten:
        hoehe = float(re.search(r'height="([\d.]+)"', p).group(1))
        ys = [float(v) for v in re.findall(r'yMax="([\d.]+)"', p)]
        if not ys:                 # leere Seite (kein Text): ignorieren
            continue
        ymax = max(ys)
        w = re.findall(r'>([^<]*)</word>', p)
        if w[:1] == ['Bst.']:
            tab.append([' '.join(w[:2]), 1, ymax / hoehe])
        elif tab:
            tab[-1][1] += 1; tab[-1][2] = ymax / hoehe
    for n, s, f in tab:
        ok = s == 1
        schlecht += not ok
        print('%-10s %s Seite(n), letzte Seite zu %3.0f %%  %s' % (n, s, f * 100, 'ok' if ok else 'LAEUFT UEBER'))
    print('%d Tabellen, %d laufen ueber (%s, PDF %s)' % (len(tab), schlecht,
          'quer' if a.quer else 'hochkant', pdf))
    return 1 if schlecht else 0

if __name__ == '__main__':
    sys.exit(main())
