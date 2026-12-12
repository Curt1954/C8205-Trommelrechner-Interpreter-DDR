#!/bin/sh
# bedien_commander.sh - Startscript des Bedien-Commanders unter Linux (Bedien-Commander 0.97-001).
# Aufruf (aus jedem Ordner):  Bedien-Commander/bedien_commander.sh [Schalter] SCRIPT.commander
# Alle Schalter gehen unveraendert an bedien_commander.py; Hilfe: bedien_commander.sh -h
# Rueckgabewert = der des Commanders (EXIT:<rc> des Scripts, 0 ohne EXIT; 16 Fehler oder Abbruch; 2 falscher Aufruf).
# Es wird nicht in einen anderen Ordner gewechselt: relative Pfade im Script gelten ab dem Ordner des Aufrufers.
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
export PYTHONDONTWRITEBYTECODE=1
if ! command -v python3 >/dev/null 2>&1; then
    echo "FEHLER: python3 nicht gefunden." >&2
    exit 16
fi
exec python3 "$HIER/bedien_commander.py" "$@"
