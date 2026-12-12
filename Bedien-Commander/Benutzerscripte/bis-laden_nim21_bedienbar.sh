#!/bin/sh
# bis-laden_nim21_bedienbar.sh - startet den Ablauf Commanderablaeufe/bis-laden_nim21_bedienbar.commander unter Linux (duenner Wrapper um ../bedien_commander.sh).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Benutzerscripte/bis-laden_nim21_bedienbar.sh [Schalter des Commanders]   (z. B. --nur-pruefen, --ohne-fenster, --system windows)
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Die Trommel wird nicht neu gebaut: GRAFIK arbeitet auf der gemeinsamen Trommel/trommel.txt (KEP und BIS-Minimalprogramm vorausgesetzt, der Ablauf prueft das).
# Der Ablauf endet ohne Netz aus: GRAFIK laeuft weiter, gespielt wird im SW-Fenster, das Netz schaltet der Spieler am Pult aus.
# Das Commander-Fenster bleibt nach dem Ende offen (--nachlauf -1), sein Schliessen stoert sonst die Eingabe im SW-Fenster; nach dem Spiel von Hand schliessen.
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
# Bei -h oder --help steht zuerst der Testzweck in einem Satz, dann die Hilfe des Commanders.
for a in "$@"; do
  case "$a" in -h|--help) echo "bis-laden_nim21_bedienbar - Testzweck: Macht das Spiel Nim mit 21 Hoelzern am Pult spielbereit, sodass man danach nur noch im SW-Fenster die Zuege 1, 2 oder 3 tippen muss."; echo ;; esac
done
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
exec "$HIER/../bedien_commander.sh" --nachlauf -1 "$@" "$HIER/../Commanderablaeufe/bis-laden_nim21_bedienbar.commander"
