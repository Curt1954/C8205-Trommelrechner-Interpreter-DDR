#!/bin/sh
# anschlusszellentest-BIS.sh - startet den Ablauf Commanderablaeufe/Commanderablaeufe_fuer_Tests/anschlusszellentest-BIS.commander unter Linux (duenner Wrapper um ../../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/anschlusszellentest-BIS.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "anschlusszellentest-BIS - Testzweck: Zeigt, ob man sich beim Programmieren eigener Bausteine darauf verlassen kann, dass das BIS-Minimalprogramm auf der Trommel alle zehn Anschlusszellen richtig anspringt und danach wieder Kennzeichen annimmt."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../../bedien_commander.sh" "$@" "$HIER/../../Commanderablaeufe/Commanderablaeufe_fuer_Tests/anschlusszellentest-BIS.commander"
