#!/bin/sh
# sinusfunktion_zeichnen.sh - startet den Ablauf Commanderablaeufe/sinusfunktion_zeichnen.commander unter Linux (duenner Wrapper um ../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/sinusfunktion_zeichnen.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Die Trommel wird nicht neu gebaut: GRAFIK arbeitet auf der gemeinsamen Trommel/trommel.txt (KEP und BIS-Minimalprogramm vorausgesetzt).
# Voraussetzung: das Band Assembler/Projekt_Gleitkomma/sinusfunktion_zeichnen.obj ist assembliert (Assembler/c82ass.sh -p Projekt_Gleitkomma -s sinusfunktion_zeichnen.asm).
# Der Ablauf endet mit Netz aus und dem Papier des Schreibwerks SW1 im PAPIERKORB.
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Warnung zur Dauer, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "sinusfunktion_zeichnen - Testzweck: Zeichnet die Sinusfunktion als Kurve aus Sternen auf dem Schreibwerk SW1 und legt das Papier danach in den Papierkorb."; echo "Achtung: Bis die Zeichnung beginnt dauert die Berechnung rund 5 Minuten. Der ganze Ablauf dauert rund 7 Minuten."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../bedien_commander.sh" "$@" "$HIER/../Commanderablaeufe/sinusfunktion_zeichnen.commander"
