#!/bin/sh
# starte_Beispiele.sh - Menue zum Starten der Beispiele (ersetzt starte_Beispiel_Namenraten.sh); Linux.
# Die Eintraege stehen in starte_Beispiels.menue neben diesem Script; gewaehlt wird mit einer zweistelligen Nummer.
# Aufruf (aus jedem Ordner):  starte_Beispiele.sh [NN [Schalter]] | --liste | -h   (Einzelheiten: starte_Beispiele.sh -h)
# Rueckgabewert = der des Menueprogramms starte_Beispiele.py (0 in Ordnung, 2 falscher Aufruf, 16 Fehler, sonst der des Startscripts).
# Bei -h oder --help steht zuerst der Zweck in einem Satz, dann die Hilfe.
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
export PYTHONDONTWRITEBYTECODE=1
if ! command -v python3 >/dev/null 2>&1; then
    echo "FEHLER: python3 nicht gefunden." >&2
    exit 16
fi
exec python3 "$HIER/starte_Beispiele.py" "$@"
