#!/bin/sh
# anschlusszellentest-BIS_sw_klick.sh - startet den Ablauf Commanderablaeufe/Commanderablaeufe_fuer_Tests/anschlusszellentest-BIS_sw_klick.commander unter Linux (duenner Wrapper um ../../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/anschlusszellentest-BIS_sw_klick.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "anschlusszellentest-BIS_sw_klick - Testzweck: Zeigt, ob ein Baustein ueber die Anschlusszellen richtig mit dem BIS-Minimalprogramm verbunden ist und ob SW1KLICK am Schreibwerk so tippt, dass der Rechner jedes Zeichen annimmt."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../../bedien_commander.sh" "$@" "$HIER/../../Commanderablaeufe/Commanderablaeufe_fuer_Tests/anschlusszellentest-BIS_sw_klick.commander"
