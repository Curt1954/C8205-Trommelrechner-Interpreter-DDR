#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fuegt in "Funktionale Nachprogrammierung BIS-Bausteine.md" den Absatz zu den Funktionen des
Bausteins 1.1 fuer Externbefehle ein (Tabelle +51 bis +53 und +31 bis +33, Abbildung ext_uebersicht.png).

Version: 0.01-001

Wirkt auf JEDE Fassung der Datei (ueberschreibt nichts blind):
 - Der Absatz kommt ans Ende des Abschnitts "## Ablauf der Externbefehle ..."; fehlt dieser Abschnitt,
   entsteht er neu vor "## Anmerkungen und offene Punkte" (sonst am Dateiende).
 - Der Build der Zeile "Version: y.xx-zzz" wird um 1 erhoeht (mit --ohne-version abschaltbar).
 - Laeuft nur einmal: Enthaelt die Datei schon "ext_uebersicht.png", passiert nichts (Rueckgabecode 0).

Aufruf (im Ordner pdf-layout-scripte):
    python3 ablauf_abschnitt_einfuegen.py [--quelle <md>] [--ziel <md>] [--ohne-version]
Ohne Angaben wird die Datei im Ordner darueber an Ort und Stelle geaendert.
Danach das PDF neu erzeugen:  ./make_pdf.sh erzeuge_bis_bausteine_pdf.py
Rueckgabecodes: 0 in Ordnung, 2 Aufruf oder Datei falsch.
"""
import argparse
import os
import re
import sys

UEBERSCHRIFT = "## Ablauf der Externbefehle: Schritt für Schritt"
BILD = "abb_externbefehle/ext_uebersicht.png"

BLOCK = """**Funktionen des Bausteins 1.1 für Externbefehle.** Ein Externbefehl wird mit K₁ = `+` eingegeben: Das Minimalprogramm führt die Anschlusszelle 0220 aus, der Baustein B 2.5 erkennt K₁ und K₂ und verzweigt zur Funktion. Die Graphik zeigt diesen Weg; ihr unterer Teil trägt die Überschrift „Funktionen des Bausteins 1.1 für Externbefehle“ und zeigt die sechs Funktionen, die über die Eingangskonnektoren E51 bis E53 (Eingabe) und E31 bis E33 (Ausgabe) erreicht werden.

![Weg der Externbefehle +51 bis +53 und +31 bis +33 zu den Funktionen des Bausteins 1.1](abb_externbefehle/ext_uebersicht.png)

| Externbefehl | Funktion des Bausteins 1.1 | Adresse | Übergabe | Voraussetzung |
|---|---|---|---|---|
| `+51.` | E(Wort mit Kz) | 0262 | keine Parameter | Kanal bzw. Leser angewählt |
| `+52.` | E(Adresse) | 0316 | keine Parameter | Kanal bzw. Leser angewählt |
| `+53.` | E(Programmstück) | 0263 | keine Parameter | Kanal bzw. Leser angewählt, RA und LA gesetzt |
| `+31.` | Triadenausgabe | 0276 | Wort in R1 (7773) | Schreibwerk als Kanal K₂ angewählt |
| `+32.` | Adressenausgabe | 0100 | Wort in R1 (7773) | Schreibwerk als Kanal K₂ angewählt |
| `+33.` | Befehlsausgabe | 0053 | Wort in R1 (7773) | Schreibwerk als Kanal K₂ angewählt |

Bei +31 bis +33 steht das auszugebende Wort laut BIS-Dokumentation (Tabellen 8 und 24) und Quelltext des BIS-Minimalprogramms (triadendruck 0215, befehlsdruck 0344) in R1.
"""


def main():
    hier = os.path.dirname(os.path.abspath(__file__))
    vorgabe = os.path.join(hier, "..", "Funktionale Nachprogrammierung BIS-Bausteine.md")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quelle", default=vorgabe)
    ap.add_argument("--ziel", default=None)
    ap.add_argument("--ohne-version", action="store_true")
    a = ap.parse_args()
    ziel = a.ziel or a.quelle
    if not os.path.isfile(a.quelle):
        print("Datei nicht gefunden: " + a.quelle)
        return 2
    with open(a.quelle, encoding="utf-8") as f:
        text = f.read()
    if "ext_uebersicht.png" in text:
        print("Schon eingefuegt (ext_uebersicht.png kommt vor), nichts geaendert.")
        return 0
    if not os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(a.quelle)), BILD)):
        print("Hinweis: " + BILD + " liegt nicht neben der Datei (PDF-Lauf braucht sie).")
    m = re.search(r"^## Ablauf der Externbefehle.*$", text, re.M)
    if m:
        n = re.search(r"^## ", text[m.end():], re.M)
        ende = m.end() + n.start() if n else len(text)
        vorn = text[:ende].rstrip("\n")
        rest = text[ende:]
        text = vorn + "\n\n" + BLOCK + ("\n" + rest if rest else "")
    else:
        neu = UEBERSCHRIFT + "\n\n" + BLOCK + "\n"
        k = re.search(r"^## Anmerkungen und offene Punkte", text, re.M)
        if k:
            text = text[:k.start()] + neu + text[k.start():]
        else:
            text = text.rstrip("\n") + "\n\n" + neu
    if not a.ohne_version:
        text, z = re.subn(r"^(Version: \d+\.\d+-)(\d{3})$",
                          lambda g: g.group(1) + "%03d" % (int(g.group(2)) + 1), text, count=1, flags=re.M)
        if not z:
            print("Hinweis: Zeile 'Version:' nicht gefunden, Build nicht erhoeht.")
    with open(ziel, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("Eingefuegt in " + ziel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
