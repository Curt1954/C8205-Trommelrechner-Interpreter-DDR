#!/bin/sh
# bst2_5_d2_test.sh - Start des Tests von B 4.4 unter Linux (Handbuch Abschnitt 3, T6; Version 0.01-002)
# Aufruf (aus jedem Ordner):  bash Bedien-Commander/Benutzerscripte/Benutzerscripte_fuer_Tests.sh/bst2_5_d2_test.sh [Schalter des Bedien-Commanders]
# Der Ablauf steht in Bedien-Commander/Commanderablaeufe/Commanderablaeufe_fuer_Tests/bst2_5_d2_test.commander; er laeuft ueber Bedien-Commander/bedien_commander.sh und GRAFIK.
# Schalter gehen unveraendert an den Bedien-Commander, z. B. --nur-pruefen (nur die Vorabpruefung des Scripts, Rueckgabecode 0 oder 16) oder --ohne-fenster.
# Rueckgabecode = der des Commanders (0 = Test wahr; 16 = Fehler, Abweichung der Stanzer-Datei oder Abbruch).
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "bst2_5_d2_test - Testzweck: Prueft, ob B 2.5 zusammen mit B 4.4 Externbefehle richtig ausfuehrt und mit dem Kennzeichen D2 den Inhalt von 7777 als ganze Dezimalzahl druckt, sodass die Stanzer-Ausgabe der Soll-Datei entspricht."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
WURZEL="$(cd "$HIER/../../.." && pwd)" || exit 16
[ -f "$WURZEL/Bedien-Commander/bedien_commander.sh" ] || { echo "FEHLER: bedien_commander.sh nicht gefunden unter $WURZEL" >&2; exit 16; }
exec sh "$WURZEL/Bedien-Commander/bedien_commander.sh" "$@" "$WURZEL/Bedien-Commander/Commanderablaeufe/Commanderablaeufe_fuer_Tests/bst2_5_d2_test.commander"
