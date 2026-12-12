#!/bin/sh
# fk_wurzel_bis.sh - startet den Ablauf Commanderablaeufe/Commanderablaeufe_fuer_Tests/fk_wurzel_bis.commander unter Linux (duenner Wrapper um ../../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/fk_wurzel_bis.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Der Ablauf prueft vorab KEP und BIS-Minimalprogramm auf der Trommel mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "fk_wurzel_bis - Testzweck: Laedt B 4.4, B 5.4 und B 5.5 sowie das Hauptprogramm fk_wurzel_bis_haupt in GRAFIK und prueft auf dem Papier von SW1, ob Multiplikation und Division der Bausteine zusammen die Quadratwurzeln von 1 bis 5 mit sieben Nachkommastellen richtig rechnen."; echo "Achtung: Der Ablauf laeuft in echter Trommelzeit und dauert mehrere Minuten."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../../bedien_commander.sh" "$@" "$HIER/../../Commanderablaeufe/Commanderablaeufe_fuer_Tests/fk_wurzel_bis.commander"
