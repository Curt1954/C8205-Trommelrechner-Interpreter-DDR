#!/bin/sh
# run_all.sh - startet alle Mini-Tests (Ordner mt-NNNN_<Kurzname>) nacheinander unter Linux (duenner Wrapper um mt_lauf.py --alle).
# Aufruf (aus jedem Ordner):  Bedien-Commander/Mini-Tests/run_all.sh [--ab NNNN] [--bis NNNN] [--warte-max SEK] [Schalter des Commanders]
# Nie parallel: vor jedem Test wird gewartet, bis GRAFIK beendet ist (Standard hoechstens 600 s, dann Rueckgabewert 3).
# Rueckgabewert: 0 = alle bestanden, 1 = mindestens eine Abweichung, 2 = falscher Aufruf, 3 = GRAFIK laeuft noch, 16 = Abbruch.
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
export PYTHONDONTWRITEBYTECODE=1
if ! command -v python3 >/dev/null 2>&1; then
    echo "FEHLER: python3 nicht gefunden." >&2
    exit 16
fi
exec python3 "$HIER/mt_lauf.py" --alle "$@"
