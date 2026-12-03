#!/bin/bash
# c8205_bis_test.sh - bereitet die Trommel wie am Geraet vor (KEP laden, BIS-Minimalprogramm ueber das KEP von Leser 2 lesen) und fuehrt danach die angegebene Testdatei aus.
# Skripte liegen in ./testscripte; gearbeitet wird immer im Projektverzeichnis (eine Ebene darüber).
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HIER/.." || exit 1
# Aufruf: ./c8205_bis_test.sh TESTDATEI [Schalter ...]
# Tests der BIS-Bausteine setzen das Minimalprogramm auf der Trommel voraus. Das Skript bereitet die Trommel wie am Geraet vor
# (testscripte/bis_ueber_kep_laden.sh: 1. KEP laden, 2. das KEP liest das BIS-Minimalprogramm.kep von Leser 2; Einzelheiten dort)
# und fuehrt danach die angegebene Testdatei aus (Schritt 2). Im TEST-Modus dauert das Vorbereiten etwa 2 s, am GRAFIK-Geraet je Ladeschritt etwa 1,5 min.

# Testdatei mit der Kopfzeile "Prüfungen: False" (Test soll bewusst "Test falsch" ergeben, rc 6)?
# Ohne Pfad wird die Datei auch in Tests/ gesucht, wie es der Interpreter tut.
erwartet_falsch() {
    local f=$1
    [ -f "$f" ] || f="Tests/$f"
    [ -f "$f" ] && grep -q -E '^Prüfungen:[[:space:]]*[Ff][Aa][Ll][Ss][Ee][[:space:]]*$' "$f"
}

if [ $# -lt 1 ]; then
    echo "Aufruf: $0 TESTDATEI [Schalter ...]"
    exit 1
fi

echo "=== Schritt 1: Trommel vorbereiten (KEP laden, BIS-Minimalprogramm ueber das KEP lesen) ==="
bash "$HIER/bis_ueber_kep_laden.sh" || exit 3

echo
echo "=== Schritt 2: $1 ==="
# Soll der Test bewusst "Test falsch" ergeben ("Prüfungen: False" in der Testdatei), läuft er mit --NO-TERMOUT:
# keine Prüfzeilen mit FEHLER und kein "Test falsch" am Bildschirm. Der Rückkehrcode bleibt 6.
zusatz=()
if erwartet_falsch "$1"; then
    zusatz=(--NO-TERMOUT)
fi
./c8205_interpreter.sh "$@" "${zusatz[@]}"
