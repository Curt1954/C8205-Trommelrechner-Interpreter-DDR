#!/bin/sh
# start.sh - startet diesen Mini-Test unter Linux (duenner Wrapper; die Logik steht in ../mt_lauf.py und im Commander-Script).
# Zweck: Jeder Mini-Test hat sein eigenes start.sh und start.bat. Bei -h oder --help steht zuerst die Zeile "<Testname> - Testzweck: <Satz>" (aus der ersten PRINT-Zeile von ablauf.commander), danach die Hilfe des Commanders.
# Aufruf (aus jedem Ordner):  <Testordner>/start.sh [Schalter des Commanders]   (z. B. -h, --ohne-fenster, --nur-pruefen)
# Rueckgabewert: 0 = Test bestanden (Rueckkehrcode des Commanders wie in ablauf.commander erwartet), 1 = Abweichung, 2 = falscher Aufruf.
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 16
export PYTHONDONTWRITEBYTECODE=1
if ! command -v python3 >/dev/null 2>&1; then
    echo "FEHLER: python3 nicht gefunden." >&2
    exit 16
fi
exec python3 "$HIER/../mt_lauf.py" "$HIER" "$@"
