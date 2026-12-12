#!/bin/bash
# makro_freie_zellen_test.sh - Testzweck: man weiss danach, dass testscripte/makro_freie_zellen.py die freien Zellen des Divisionsfensters
# (GK_MATH_DIV) richtig nennt, dass ein Programm sie belegen kann (Assembler/Claude/gk_freie_zellen/frei_belegen.asm) und dass der Assembler
# eine Belegung eines schon belegten Versatzes als Doppelbelegung abweist.
# Aufruf (von ueberall): bash testscripte/makro_freie_zellen_test.sh        Rueckgabecode 0 = alles in Ordnung, 1 = Abweichung (je Zeile genannt)
# Pruefungen: (1) Fensterlaenge der Tabelle im Skript = Versatz der Marke "hinter das Fenster" (Zeile spa ... (Versatz ...)) im Makrotext c82ass.makros;
#   (2) die sieben Versaetze, die frei_belegen.asm belegt (0011 bis 0014, 0041, 0051, 0053), stehen in der Liste des unbelegten Makros (ohne Optimierer, --no-opt);
#   (3) frei_belegen.asm: asm_und_test.sh liefert Test wahr (Division richtig, Daten und Code in den Luecken);
#   (4) nach dem Belegen (frei_belegen.asm ohne Optimierer) fehlen genau diese sieben Versaetze in der Liste und kein anderer;
#   (5) ein Programm, das einen belegten Versatz (0010) belegt, wird vom Assembler mit Rueckgabecode 16 und "doppelt belegt" abgewiesen;
#   (6) die Liste "Freie Zellen" im Kopfkommentar des Makros (c82ass.makros) stimmt mit der aus der .dmp errechneten Liste ueberein;
#   (7) der Makrotext in c82ass.makros ist der, den testscripte/gk_div_lage_vor.py makro aus dem Zustand erzeugt (nichts von Hand geaendert).
export LC_ALL=C.UTF-8
WURZEL="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WURZEL" || exit 3
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
FEHLER=0
fehl() { echo "ABWEICHUNG: $*"; FEHLER=1; }
LISTE() { python3 -I testscripte/makro_freie_zellen.py "$1.dmp" "$1.sym" --makro GK_MATH_DIV --asm | sed -n 's/.*frei: Versatz \([0-7]*\)$/\1/p'; }
BELEGT="0011 0012 0013 0014 0041 0051 0053"

# (1) Fensterlaenge
MAKRO_LEN=$(sed -n 's/^ *spa .*; hinter das Fenster (Versatz \(0[0-7]*\)).*/\1/p' Assembler/Sourcecode/c82ass.makros | head -1)
SKRIPT_LEN=$(python3 -I -c "import sys; sys.path.insert(0,'testscripte'); import makro_freie_zellen as m; print('0%o' % m.FENSTER['GK_MATH_DIV'][1])")
[ -n "$MAKRO_LEN" ] && [ "$MAKRO_LEN" = "$SKRIPT_LEN" ] || fehl "Fensterlaenge: Makrotext '$MAKRO_LEN', Skript '$SKRIPT_LEN'"

# (2) Liste des unbelegten Makros (nur Makro, Ladeadresse 0, ohne Optimierer: er legt Literale des Programms in die freien Zellen)
printf '                start\n                GK_MATH div\nende:           end\n' > "$T/ref.asm"
( cd Assembler && ./_Linux/c82ass -p "$T" -s ref.asm --no-color --no-opt >/dev/null 2>&1 ) || fehl "Assembler: ref.asm nicht assemblierbar"
VORHER="$(LISTE "$T/ref")"
[ -n "$VORHER" ] || fehl "keine freien Zellen im Fenster gefunden"
for v in $BELEGT; do echo "$VORHER" | grep -qx "$v" || fehl "Versatz $v ist nicht als frei gemeldet"; done

# (3) frei_belegen: assemblieren und testen
OUT="$(Assembler/asm_und_test.sh Claude/gk_freie_zellen frei_belegen 2>&1 | tail -n 1)"
[ "$OUT" = "Test wahr" ] || fehl "frei_belegen: '$OUT'"
# (4) Liste nach dem Belegen (frei_belegen.asm noch einmal ohne Optimierer, damit nur die sieben eigenen Zellen und keine Optimierer-Literale fehlen)
cp Assembler/Claude/gk_freie_zellen/frei_belegen.asm "$T/fb.asm"
( cd Assembler && ./_Linux/c82ass -p "$T" -s fb.asm --no-color --no-opt >/dev/null 2>&1 ) || fehl "Assembler: frei_belegen ohne Optimierer nicht assemblierbar"
NACHHER="$(LISTE "$T/fb")"
WEG="$(comm -23 <(echo "$VORHER" | sort) <(echo "$NACHHER" | sort) | tr '\n' ' ' | sed 's/ $//')"
SOLL="$(echo $BELEGT | tr ' ' '\n' | sort | tr '\n' ' ' | sed 's/ $//')"
[ "$WEG" = "$SOLL" ] || fehl "nach dem Belegen fehlen '$WEG', erwartet '$SOLL'"
ZUSATZ="$(comm -13 <(echo "$VORHER" | sort) <(echo "$NACHHER" | sort))"
[ -z "$ZUSATZ" ] || fehl "nach dem Belegen neu frei: $ZUSATZ"
rm -f Assembler/Claude/gk_freie_zellen/frei_belegen.{dmp,log,mqo,obj,sym}

# (5) Doppelbelegung
sed 's/adr(gkm_dvw)+0041/adr(gkm_dvw)+0010/' Assembler/Claude/gk_freie_zellen/frei_belegen.asm > "$T/neg.asm"
( cd Assembler && ./_Linux/c82ass -p "$T" -s neg.asm --no-color > "$T/neg.out" 2>&1 ); RC=$?
[ "$RC" = 16 ] && grep -q 'doppelt belegt' "$T/neg.out" || fehl "Doppelbelegung nicht abgewiesen (rc $RC)"

# (6) Liste im Kopfkommentar des Makros gegen die errechnete Liste
python3 -I - "$WURZEL/Assembler/Sourcecode/c82ass.makros" "$VORHER" <<'PY' || fehl "Liste Freie Zellen im Makrokopf weicht von der errechneten ab"
import re, sys
z = open(sys.argv[1], encoding='utf-8').read().split('\n')
i = next(k for k, x in enumerate(z) if x.startswith('# Freie Zellen:'))
tok = []
for x in z[i + 1:]:
    if not x.startswith('#             0'):
        break
    tok += x[1:].split()
kopf = set()
for t in tok:
    a, _, b = t.partition('..')
    kopf |= set(range(int(a, 8), int(b or a, 8) + 1))
soll = set(int(x, 8) for x in sys.argv[2].split())
sys.exit(0 if kopf == soll and kopf else 1)
PY

# (7) Makrotext = Ausgabe des Lagegenerators
python3 -I testscripte/gk_div_lage_vor.py makro testscripte/gk_div_lage_zustand_keim2_120s.json "$T/makro_gen.txt" >/dev/null 2>&1 || fehl "gk_div_lage_vor.py makro schlug fehl"
sed -n '/^GK_MATH_DIV: MACRO/,/^ *MEND/p' Assembler/Sourcecode/c82ass.makros | sed 's/[[:space:]]*$//' > "$T/makro_ist.txt"
sed 's/[[:space:]]*$//' "$T/makro_gen.txt" | cmp -s - "$T/makro_ist.txt" || fehl "Makrotext in c82ass.makros weicht von der Ausgabe des Lagegenerators ab"

[ "$FEHLER" = 0 ] && echo "makro_freie_zellen_test: alle Pruefungen in Ordnung"
exit $FEHLER
