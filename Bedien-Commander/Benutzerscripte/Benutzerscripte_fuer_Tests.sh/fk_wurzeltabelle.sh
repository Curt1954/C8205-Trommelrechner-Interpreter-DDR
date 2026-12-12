#!/bin/sh
# fk_wurzeltabelle.sh - startet den Ablauf Commanderablaeufe/Commanderablaeufe_fuer_Tests/fk_wurzeltabelle.commander unter Linux (duenner Wrapper um ../../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/fk_wurzeltabelle.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Der Ablauf prueft vorab KEP und BIS-Minimalprogramm auf der Trommel mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "fk_wurzeltabelle - Testzweck: Laedt B 4.4, das UP-Band fk_heron und das Hauptprogramm fk_wurzeltabelle_haupt mit der 2. Leitadresse in GRAFIK und prueft auf dem Papier von SW1, ob fk_heron mit fk_add, fk_sub, fk_mul und fk_div zusammen die Quadratwurzeln von 1 bis 5 richtig rechnet und B 4.4 sie mit drei Nachkommastellen druckt."; echo "Achtung: Die Berechnung und der Druck der fuenf Zeilen dauern rund 2 Minuten. Der ganze Ablauf dauert rund 4,5 Minuten."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../../bedien_commander.sh" "$@" "$HIER/../../Commanderablaeufe/Commanderablaeufe_fuer_Tests/fk_wurzeltabelle.commander"
