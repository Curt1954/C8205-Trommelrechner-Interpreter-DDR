#!/bin/sh
# bst2_2_nach_b25_satztest.sh - startet den Ablauf Commanderablaeufe/Commanderablaeufe_fuer_Tests/bst2_2_nach_b25_satztest.commander unter Linux (duenner Wrapper um ../../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/bst2_2_nach_b25_satztest.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Die Trommel setzt und prueft der Ablauf selbst mit TROMMEL:ZELLE (Commander-Beschreibung 3.8); kein Zusatzprogramm, kein Assemblieren.
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "bst2_2_nach_b25_satztest - Testzweck: Laedt B 2.5, dann B 2.2 und einen Satz aus 10 Zahlen in GRAFIK und prueft auf der Trommel, ob B 2.2 den Satz richtig auf 04000 bis 04011 ablegt und die Stellen von B 2.5 unveraendert bleiben."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../../bedien_commander.sh" "$@" "$HIER/../../Commanderablaeufe/Commanderablaeufe_fuer_Tests/bst2_2_nach_b25_satztest.commander"
