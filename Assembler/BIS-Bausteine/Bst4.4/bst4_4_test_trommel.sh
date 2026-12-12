#!/bin/bash
# bst4_4_test_trommel.sh - baut die Test-Trommel für den B-4.4-Test: MP-Trommel (KEP + BIS-Minimalprogramm) mit dem geladenen Baustein B 4.4, Version 0.01-001
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst4.4/bst4_4_test_trommel.sh [zieldatei]
#   Vorgabe der Zieldatei: Assembler/Claude/bst4_4_test/trommel_mp_b44.txt (die Trommeldatei, die ;#TROMMELDATEI im Testprogramm nennt)
#   B44_TEST_HLA=<oktal>   Ladeadresse des Bausteins (Vorgabe 0400, Handbuch 3, T4: kleinste Adresse ab 0400 mit der Ausrichtung 040°)
# Rückgabecode: 0 Trommel gebaut, sonst der Rückgabecode von bst4_4_ladetest.sh (1 Prüfung fehlgeschlagen, 3 Umgebungsfehler).
#
# Verfahren: bst4_4_ladetest.sh (Laden des Bandes 21<HLA>. + bst4_4.obj über B 1.1 auf einer MP-Trommel, Vergleich mit der Assemblerliste, Betrieb,
#   Bahnsperre) behält mit B44_ARBEIT den Stand nach dem Laden (trommel_geladen.txt); die drei Starterzellen des Ladetests (gehören nicht zum
#   Baustein) werden auf den Stand der MP-Trommel zurückgesetzt. Die Trommel ist ein Erzeugnis des Bausteins: nach jeder Änderung an bst4_4.asm neu bauen.
set -u
export LC_ALL=C.UTF-8
ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
HLA=${B44_TEST_HLA:-0400}
ZIEL=${1:-$ROOT/Assembler/Claude/bst4_4_test/trommel_mp_b44.txt}
case "$ZIEL" in /*) ;; *) ZIEL="$PWD/$ZIEL" ;; esac
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
STA=4000                                  # Lage des Starters des Ladetests bei HLA unter 2000
B44_HLA=$HLA B44_STA=$STA B44_ARBEIT="$W" bash "$ORT/bst4_4_ladetest.sh" > "$W/ladetest.ausgabe" 2>&1
rc=$?
tail -n 3 "$W/ladetest.ausgabe"
[ $rc -eq 0 ] || { echo "bst4_4_test_trommel: Ladetest rc $rc, keine Trommel gebaut"; exit $rc; }
python3 -I - "$W/trommel_minimal.txt" "$W/trommel_geladen.txt" "$ZIEL" "$STA" <<'PY' || exit 3
import sys
mini, geladen, ziel, sta = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 8)
def lies(p):
    return [z.rstrip('\n') for z in open(p, encoding='utf-8')]
m, g = lies(mini), lies(geladen)
assert len(m) == len(g) == 4096, 'Trommeldatei nicht 4096 Zeilen'
for a in range(sta, sta + 3):           # Starterzellen des Ladetests zurücksetzen
    assert g[a].startswith('%04o: ' % a) and m[a].startswith('%04o: ' % a)
    g[a] = m[a]
open(ziel, 'w', encoding='utf-8').write('\n'.join(g) + '\n')
print('bst4_4_test_trommel: Trommel geschrieben: ' + ziel)
PY
