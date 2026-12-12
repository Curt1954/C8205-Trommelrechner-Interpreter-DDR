#!/bin/bash
# basp_tests.sh - Version 0.01-001
# Prueft die Bahnsperrenschalter (--BASP) im TEST-Interpreter (c8205_interp.py ab 0.95-023): ein Schreibbefehl auf eine gesperrte Bahn
# (Bahn = Adresse / 0040) wird verworfen und im Protokoll gezaehlt; Vorbelegung durch die Testzeilen und --LOADONLY bleiben ungesperrt.
# Regel (Magnettrommel.md, Abschnitt Bahnsperrenschalter): Hauptschalter EIN -> Bahn B gesperrt <=> B ist Bit-Teilmenge der eingeschalteten
# Zusatzschalter (0040 -> Bit 0, 0100 -> Bit 1, 0200 -> Bit 2, 0400 -> Bit 3, 1000 -> Bit 4); Hauptschalter AUS -> alles offen.
# Proben: Tests/mini.test (schreibt Zelle 0002 = Bahn 0) und eine im Skript erzeugte Probe, die Zelle 0050 (Bahn 1) schreibt.
# Aufruf (von ueberall): bash testscripte/basp_tests.sh      Rueckgabe: 0 = alle Proben wie erwartet, 1 = Abweichung, 2 = Umgebungsfehler.
HIER=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HIER/.." && pwd)
export LC_ALL=C.UTF-8
cd "$ROOT" || exit 2
[ -f Tests/mini.test ] && [ -f Trommel/Trommelvorlagen/Leertrommel.txt ] || { echo "basp_tests: Tests/mini.test oder Leertrommel.txt fehlt" >&2; exit 2; }
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT

# Probe B1: (0050) := 017 (Bahn 1, Adressen 0040 bis 0077). Zellen von Hand hergeleitet: 0000 = 000 0003 (Sprung), 0001 = 017,
# 0003 = 211 0001 (laden), 0004 = 240 0050 (speichern nach 0050), 0005 = 020 (Halt); danach BZ = 0006, AC = 017, US = 1.
cat > "$TMP/bahn1.test" <<'EOF'
Trommeldatei:
#TROMMEL=LEER
#PROT STUFE=2
0000: 00000003000 # 000 0003 ; Sprung zum Hauptprogramm
0001: 00000000017 # Konstante 017
0003: 00000001211 # 211 0001 ; AC := (0001)
0004: 00000050240 # 240 0050 ; (0050) := AC   (Bahn 1)
0005: 00000000020 # 020 0 ; Halt
Tastenfolge:
H G R
Prüfungen:
BZ=0006 AC=00000000017 US=1
0050: 00000000017   # Ergebnis in Bahn 1
EOF

fehl=0
# probe <Name> <Testdatei> <BASP> <erwarteter rc> <Muster in der Ausgabe oder ->
probe() {
    local name=$1 test=$2 basp=$3 rc=$4 muster=$5
    cp Trommel/Trommelvorlagen/Leertrommel.txt "$TMP/trommel.txt"
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$TMP/trommel.txt" --out "$TMP/prot" --BASP="$basp" "$test" > "$TMP/aus.txt" 2>&1
    local r=$? ok=1
    [ "$r" = "$rc" ] || ok=0
    if [ "$muster" = "-" ]; then
        grep -q "gesperrte_schreibzugriffe" "$TMP/aus.txt" && ok=0        # ohne Sperre darf die Zeile nicht erscheinen
    elif ! grep -q -F -- "$muster" "$TMP/aus.txt"; then
        ok=0
    fi
    if [ "$ok" = 1 ]; then echo "OK     $name --BASP=$basp (rc $r)"; else echo "FEHLER $name --BASP=$basp: rc $r statt $rc, Muster '$muster'"; fehl=1; fi
}

#     Name   Testdatei         BASP    rc  Muster
probe mini   Tests/mini.test   000000  0   -                                          # keine Sperre
probe mini   Tests/mini.test   100000  6   "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"   # Spur 0 gesperrt, Schreiben verworfen
probe mini   Tests/mini.test   011111  0   -                                          # Hauptschalter AUS: alles offen
probe mini   Tests/mini.test   111111  6   "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"
probe mini   Tests/mini.test   100001  6   "gesperrte_schreibzugriffe: 1 (Zellen: 0002)"   # Bahnen 0 und 16
probe bahn1  "$TMP/bahn1.test" 000000  0   -
probe bahn1  "$TMP/bahn1.test" 100000  0   "gesperrte_schreibzugriffe: 0"           # nur Bahn 0 gesperrt: Bahn 1 offen
probe bahn1  "$TMP/bahn1.test" 110000  6   "gesperrte_schreibzugriffe: 1 (Zellen: 0050)"   # 0040 EIN: Bahn 1 gesperrt
probe bahn1  "$TMP/bahn1.test" 101000  0   "gesperrte_schreibzugriffe: 0"           # 0100 EIN: nur Bahnen 0 und 2 gesperrt, Bahn 1 offen
probe bahn1  "$TMP/bahn1.test" 111000  6   "gesperrte_schreibzugriffe: 1 (Zellen: 0050)"   # 0040 und 0100 EIN: Bahnen 0 bis 3

# Vorbelegung und --LOADONLY werden nicht gesperrt: mit --BASP=111111 steht der Wert trotzdem auf der Trommel
cp Trommel/Trommelvorlagen/Leertrommel.txt "$TMP/trommel.txt"
python3 -I c8205_interp.py --MODUS=TEST --trommel "$TMP/trommel.txt" --out "$TMP/prot" --BASP=111111 --LOADONLY "$TMP/bahn1.test" > "$TMP/aus.txt" 2>&1
r=$?
if [ "$r" = 0 ] && grep -q '^0001: 00000000017$' "$TMP/trommel.txt" && grep -q '^0004: 00000050240$' "$TMP/trommel.txt"; then
    echo "OK     --LOADONLY bei --BASP=111111 schreibt trotzdem (rc $r)"
else
    echo "FEHLER --LOADONLY bei --BASP=111111: rc $r, Zellen nicht auf der Trommel"; fehl=1
fi

[ $fehl = 0 ] && echo "basp_tests: alle Proben wie erwartet" || echo "basp_tests: ABWEICHUNG"
exit $fehl
