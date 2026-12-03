#!/bin/bash
# bis_ueber_kep_laden.sh - Version 0.01-001
# Bereitet die Trommel wie am Geraet vor: 1. das KEP kommt mit dem TEST-Interpreter auf die leere Trommel,
# 2. das KEP liest das BIS-Minimalprogramm (.kep) von Leser 2.
# Aufruf (von ueberall):  bash testscripte/bis_ueber_kep_laden.sh [--trommel DATEI]
#   ohne --trommel: Trommel/trommel.txt; mit --trommel DATEI: diese Trommeldatei (wird geleert, dann KEP + BIS)
# Rueckgabecode: 0 in Ordnung, 3 Laden gescheitert.
#
# Schritt 1: Lochstreifen/das_KEP_im_TEST-Format/bsp_5_18_kep.test mit --LOADONLY (traegt #TROMMEL=LEER).
# Schritt 2: Tests/BIS-laden_ueber_KEP.test (Tastenfolge H G M+ E E M- K2 R; K2 = Leser 2). Der Leser-Ordner
#   Test-virtuelleGeraete/Leser2_BIS bekommt eine frische Kopie von
#   Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/BIS-Minimalprogramm.kep (als 1_BIS-Minimalprogramm.kep) und enthaelt das
#   Stopp-Band 2_stopp.txt (Zeichen 1 0 0 0 0 : . = Leitbefehl 020 0000, Halt auf 7724). Ohne Stopp-Band wartet der
#   Interpreter am Bandende des Lesers endlos; deshalb auf 120 s begrenzt (rc 124 -> hier rc 3).
# Zeit: im TEST-Modus je Schritt etwa 1 s; am GRAFIK-Geraet mit echtem Lesetempo je etwa 1,5 min.
# Danach steht das BIS-Minimalprogramm auf der Trommel; vom KEP bleiben Zellen 0001 bis 0037 sowie 7723 und 7724 stehen
# (gemessen gegen Tests/BIS-Minimalprogramm.test --LOADONLY: Unterschiede nur dort).
export LC_ALL=C.UTF-8
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HIER/.." || exit 3
KEP="Lochstreifen/das_KEP_im_TEST-Format/bsp_5_18_kep.test"
BISLADEN="Tests/BIS-laden_ueber_KEP.test"
BISKEP="Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/BIS-Minimalprogramm.kep"
LESER2="Test-virtuelleGeraete/Leser2_BIS"
trommel=()
if [ "${1:-}" = "--trommel" ]; then
    [ -n "${2:-}" ] || { echo "bis_ueber_kep_laden: --trommel ohne Datei" >&2; exit 3; }
    case "$2" in /*) tr_pfad="$2" ;; *) tr_pfad="$OLDPWD/$2" ;; esac
    trommel=(--trommel "$tr_pfad")
fi
for f in "$KEP" "$BISLADEN" "$BISKEP" "$LESER2/2_stopp.txt"; do
    [ -e "$f" ] || { echo "bis_ueber_kep_laden: Datei fehlt: $f" >&2; exit 3; }
done

echo "--- KEP laden ($KEP) ---"
python3 -I c8205_interp.py --MODUS=TEST --LOADONLY "${trommel[@]}" "$KEP" </dev/null || { echo "FEHLER: KEP laden (rc $?)" >&2; exit 3; }

echo "--- BIS-Minimalprogramm ueber das KEP laden (Leser 2: $BISKEP) ---"
cp "$BISKEP" "$LESER2/1_BIS-Minimalprogramm.kep" || { echo "FEHLER: $BISKEP nicht kopiert" >&2; exit 3; }
timeout -s KILL 120 python3 -I c8205_interp.py --MODUS=TEST "${trommel[@]}" "$BISLADEN" </dev/null
rc=$?
if [ $rc -ne 0 ]; then
    echo "FEHLER: BIS laden ueber das KEP gescheitert (rc $rc; 137 = Zeitgrenze, Stopp-Band fehlt?)" >&2
    exit 3
fi
exit 0
