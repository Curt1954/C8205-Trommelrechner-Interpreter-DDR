#!/bin/bash
# bst5_4_ladetest.sh - Lade- und Betriebstest des BIS-Bausteins B 5.4 (bst5_4.asm), Version 0.01-001
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst4.4/bst5_4_ladetest.sh
#   B54_HLA=<oktal>      Hauptleitadresse (Vorgabe 2000); B54_STA=<oktal> Lage des Starters (Vorgabe 1000, bei HLA unter 2000: 4000)
#   B54_ABLAGE_EGAL=1    Abweichung der .obj von der Ablage ist kein Fehler (Zeitmessung und Entwicklung vor der Abnahme)
#   B54_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Ablauf (so wurde B 5.4 als BIS-Baustein geprüft; Verfahren nach Anhang B, Abschnitt "Ladeversuch im Interpreter"):
#   0. bst5_4.asm in einer Kopie assemblieren (mit --BAUSTEIN --OHNE-ENDEKZ; rc 0, keine Warnung zählt nicht, nur rc), die .obj mit der Ablage
#      Lochstreifen/im_BIS-Format/BIS-Bausteine/bst5_4.obj vergleichen (muss gleich sein).
#   1. Leere Trommel, BIS-Minimalprogramm laden (KEP laden, das KEP liest BIS-Minimalprogramm.kep von Leser 2: testscripte/bis_ueber_kep_laden.sh). Band = Vorspann 212000. (Hauptleitadresse 2000) + bst5_4.obj.
#      Test "laden": Start bei 1000 (030 4600 = Kanal 1, 025 0263 = B 1.1, 020 0). Der Hilfscode init_54 wird mit Aufruf gestartet (Sofortbefehl 11 init_54 025) und kehrt mit 000 rs in die Folgezelle der Ausführungszelle PX1 zurück: das Laden endet im Stopp sx (Zelle 0040, BZ 0041, US 1; Normalverhalten, Festlegung des Inhabers 02.12.2026; das Bandende wird nicht gelesen);
#      geprüft: Ansprungzellen 7542 und 7543 mit dem unbedingten Sprung 000 auf HLA + Einsprung (aufgerufen werden sie immer mit 025).
#   2. Zusatzprüfung: Zelle für Zelle der Trommel gegen die Assemblerliste (.dmp; Wörter mit K2 = 1 um die HLA verschoben);
#      außerhalb des Bausteins, des Hilfscodes, der Anschlusszellen, der Starterzellen 1000 bis 1002, der Ausführungszelle ae_ex 0313 (bis Stand 097: 0166) und des Arbeitsbereichs 7600 bis 7777
#      darf sich gegenüber der Trommel mit dem Minimalprogramm nichts geändert haben.
#   3. Test "betrieb": Starter ruft die Ansprungzellen 7542 und 7543 wie Externbefehle im Programm (Aufrufwort p1 * 2^30 + 754x * 01000 + 025 in der Aufrufzelle,
#      a in R1 = 7773, b in R3 = 7774); je Fall werden AC, R1 und R3 nach dem Aufruf in Zellen ab Starter + 03000 abgelegt und gegen von Hand hergeleitete
#      Werte geprüft (Fälle HAND aus Bst5.4/direkt/gen/b54_gen.py, gegen exakte Ganzzahlrechnung gegengeprüft).
#   4. Read-only-Prüfung (Bst4.4/bst4_4_readonly.py): derselbe Betrieb unter BASP 111111 mit Schreibsperre für die Spuren des Bausteins.
set -u
export LC_ALL=C.UTF-8
STA=${B54_STA:-}                            # Lage des Starters (Zellen STA bis STA+2) und der Zahlen (ab STA+0500); Vorgabe 1000, bei HLA unter 2000 4000 (der Baustein belegt dort 1000)
HLA=${B54_HLA:-2000}                       # Hauptleitadresse, Vielfaches von 040 (oktal); B54_HLA=0400 für den Read-only-Test unter Spur 2000 (dort sind die Bahnsperrenschalter wirksam)

[ -n "$STA" ] || { [ $((8#$HLA)) -lt $((8#2000)) ] && STA=4000 || STA=1000; }
STA1=$(printf '%04o' $((8#$STA + 1))); STA2=$(printf '%04o' $((8#$STA + 2)))
ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py \
         Tests/BIS-laden_ueber_KEP.test testscripte/bis_ueber_kep_laden.sh "$ORT/bst5_4.asm"; do
    [ -e "$f" ] || { echo "bst5_4_ladetest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B54_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B54_ARBEIT" && cd "$B54_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst5_4_ladetest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>: Text in ein binär codiertes Lochband umwandeln (eine Zeile ohne Zeilenende)
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar> (Wort = 4 Stellen 0000, Adresse, Code)
lauf() {  # lauf <name>: Test <W>/bst5_4_<name>.test auf der Arbeitstrommel ausführen, Rückgabecode des Interpreters liefern
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/bst5_4_$1.test" > "$W/$1.ausgabe" 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0)"
    fi
    return $rc
}

# 0. Assemblieren (Kopie, damit der Baustein-Ordner sauber bleibt) und Ablage vergleichen
cp "$ORT/bst5_4.asm" "$W/asm/bst5_4.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst5_4.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
OBJ="$W/asm/bst5_4.obj"
ABLAGE="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst5_4.obj"
if [ -e "$ABLAGE" ] && cmp -s "$OBJ" "$ABLAGE"; then
    meld "Assembler rc 0, bst5_4.obj gleich der Ablage $ABLAGE"
elif [ "${B54_ABLAGE_EGAL:-0}" = 1 ]; then
    meld "Hinweis: bst5_4.obj weicht von der Ablage $ABLAGE ab (B54_ABLAGE_EGAL=1: zaehlt nicht als Fehler, z. B. fuer die Zeitmessung vor der Abnahme)"
else
    meld "FEHLER: bst5_4.obj weicht von der Ablage $ABLAGE ab (oder fehlt); neu ablegen mit: cp $OBJ $ABLAGE"
    fehler=1
fi

# Einsprünge aus der Symboldatei des Assemblers (Name,Adresse)
sym() { sed -n "s/^$1,\([0-7]*\)$/\1/p" "$W/asm/bst5_4.sym"; }
for n in einspr_o einspr_m rs init_54; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst5_4.sym"; exit 3; }
done
sprung() { printf '0000%04o000' "$((8#$HLA + 8#$(sym $1)))"; }   # Wort "000 HLA+Einsprung" (unbedingter Sprung, Inhalt der Anschlusszellen K1)

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst5_4.obj, Test "laden"
python3 testscripte/erzeuge_leere_trommel.py --aus "$W/trommel.txt" > /dev/null || exit 3
# Trommel wie am Geraet vorbereiten: KEP laden, das KEP liest BIS-Minimalprogramm.kep von Leser 2 (testscripte/bis_ueber_kep_laden.sh)
bash testscripte/bis_ueber_kep_laden.sh --trommel "$W/trommel.txt" > "$W/minimalprogramm.ausgabe" 2>&1 \
    || { tail -n 5 "$W/minimalprogramm.ausgabe"; meld "BIS-Minimalprogramm nicht geladen"; exit 3; }
cp "$W/trommel.txt" "$W/trommel_minimal.txt"
printf '21%s.' "$HLA" > "$W/vorspann.txt"
bin "$W/vorspann.txt" "$W/vorspann.bin"
cat "$W/vorspann.bin" "$OBJ" > "$W/band_laden.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 5.4 Laden: Trommel = BIS-Minimalprogramm; Band 21$HLA. plus bst5_4.obj (Hauptleitadresse $HLA); das Laden endet im Stopp sx des BIS-Minimalprogramms (Start des Hilfscodes mit 025)"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE $STA"
    echo "--leser1 $W/band_laden.bin"
    zelle $STA 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)"
    zelle $STA1 0263 025 "025 0263 ; B 1.1: Band laden"
    zelle $STA2 0000 020 "020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)"
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_54 (Aufruf 11 init_54 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; das / am Bandende wird nicht gelesen"
    echo "7542: $(sprung einspr_o)   # Ansprungzelle 7542: 000 HLA+einspr_o (unbedingter Sprung)\n    echo "7543: $(sprung einspr_m)   # Ansprungzelle 7543: 000 HLA+einspr_m (unbedingter Sprung)"
} > "$W/bst5_4_laden.test"
lauf laden

# 2. Zusatzprüfung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unverändert
cat > "$W/vgl.py" <<'PYEOF'
import re, sys
dmp, vorher, nachher, hla, rs, sta = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 8), int(sys.argv[5], 8), int(sys.argv[6], 8)
nach_betrieb = False     # (die Read-only-Prüfung läuft seit 0.01-002 über bst5_4_readonly.py: ein Vergleich nach dem Lauf sieht Zugriffe nicht, die der Baustein selbst zurücksetzt)
def trommel(p):
    d = {}
    for z in open(p, encoding='utf-8'):
        a, w = z.split(':')
        d[int(a, 8)] = int(w.strip(), 8)
    return d
t0, t1 = trommel(vorher), trommel(nachher)
erw = {}                                    # absolute Adresse -> erwartetes Wort
for z in open(dmp, encoding='utf-8'):
    m = re.match(r'^([0-7]{4}): (\d\d) ([0-7]{4}) ([0-7]{3}) ', z)       # Befehl: K2, Adresse, Operationscode
    if m:
        k2, w = int(m.group(2)), (int(m.group(3), 8) << 9) | int(m.group(4), 8)
    else:
        m = re.match(r'^([0-7]{4}): (\d\d) ([0-7]{11})\b', z)             # Datenwort dw
        if m:
            k2, w = int(m.group(2)), int(m.group(3), 8)
        else:
            m = re.match(r'^([0-7]{4}): 0\s', z)                          # Nullwort
            if not m:
                continue                                                  # equ, db (RA-Setzung) usw.: keine Zelle
            k2, w = 0, 0
    if k2 not in (0, 1):
        continue
    if k2 == 1:
        w += hla << 9                                                    # K2 = 1: Hauptleitadresse in die Adressstellen addiert
    erw[hla + int(m.group(1), 8)] = w
bad = [(a, w, t1[a]) for a, w in sorted(erw.items()) if t1[a] != w]
for a, w, ist in bad:
    print('  Zelle %04o: soll %011o ist %011o' % (a, w, ist))
# Rest der Trommel: erlaubt sind die Zellen des Bausteins, die Rückkehrzelle rs (vom Hilfscode init_54 beschrieben), der Hilfscode,
# die Ansprungzelle 7557, die Starterzellen 1000 bis 1002, die Ausführungszelle ae_ex (0313; bis Stand 097: 0166) von B 1.1
# (der Sofortbefehl des Bandes läuft über sie) und der Arbeitsbereich 7600 bis 7777
erlaubt = set(erw) | {hla + rs, 0o7542, 0o7543, sta, sta + 1, sta + 2, 0o313}
fremd = [] if nach_betrieb else [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst5_4_ladetest: %s: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % ('Read-only-Pruefung nach dem Betrieb (Zellen des Bausteins unveraendert)' if nach_betrieb else 'Vergleich mit der Assemblerliste', len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
python3 -I "$W/vgl.py" "$W/asm/bst5_4.dmp" "$W/trommel_minimal.txt" "$W/trommel.txt" "$HLA" 0 "$STA"
[ $? -eq 0 ] || fehler=1

# 3. Test "betrieb": Starter ruft die Anschlusszellen 7542 und 7543 wie Externbefehle im Programm (Aufrufwort p1 * 2^30 + 754x * 01000 + 025 in der Aufrufzelle,
#    a in R1 = 7773, b in R3 = 7774); je Fall werden AC, R1 und R3 nach dem Aufruf in Zellen ab 4000 abgelegt und im Pruefblock gegen von Hand hergeleitete Werte geprueft.
python3 -I - "$W" "$HLA" "$STA" "$ORT/direkt/gen" <<'PYEOF'
import sys
W, hla, sta, gen = sys.argv[1], int(sys.argv[2], 8), int(sys.argv[3], 8), sys.argv[4]
sys.path.insert(0, gen)
import b54_gen as g
M33 = (1 << 33) - 1
faelle = g.HAND                                   # (mod, a, b, p1, Soll Z): von Hand hergeleitet, gegen die Referenz geprueft
cells, pruef = {}, []
a = sta
def put(adr, op, opnd): cells[adr] = (opnd << 9) | op
kon, erg = sta + 0o2000, sta + 0o3000          # Zahlen und Ergebnisse hinter dem Starter (Starter 1000: 3000 und 4000; bei HLA unter 2000 Starter 4000: 6000 und 7000)
for k, (m, x, y, p1, z) in enumerate(faelle):
    cells[kon] = (2 * x) & M33; cells[kon + 1] = (2 * y) & M33
    put(a, 0o211, kon); a += 1                    # AC := a
    put(a, 0o240, 0o7773); a += 1                 # R1 := a
    put(a, 0o211, kon + 1); a += 1                # AC := b
    put(a, 0o240, 0o7774); a += 1                 # R3 := b
    cells[a] = (p1 << 30) | ((0o7543 if m else 0o7542) << 9) | 0o25; a += 1    # Aufrufwort p1 754x 025
    put(a, 0o240, erg); a += 1                    # AC ablegen
    put(a, 0o211, 0o7773); a += 1
    put(a, 0o240, erg + 1); a += 1                # R1 ablegen
    put(a, 0o211, 0o7774); a += 1
    put(a, 0o240, erg + 2); a += 1                # R3 ablegen
    res = (2 * z) & M33
    pruef.append('%04o: %011o # Fall %d AC: %d * %d * 10^-%d = %d (%s)' % (erg, res, k, x, y, p1, z, '7543' if m else '7542'))
    pruef.append('%04o: %011o # Fall %d R1' % (erg + 1, res if m else (2 * x) & M33, k))
    pruef.append('%04o: %011o # Fall %d R3 unveraendert' % (erg + 2, (2 * y) & M33, k))
    kon += 2; erg += 3
put(a, 0o020, 0); a += 1                          # Stopp
assert a < sta + 0o1000 and erg < 0o7500
with open(W + '/bst5_4_betrieb.test', 'w', encoding='utf-8') as f:
    f.write('Trommeldatei:\n#DOK-0001 B 5.4 Betrieb: Trommel mit geladenem Baustein (Leitadresse %04o); Starter ruft 7542 und 7543 mit %d Faellen, Ergebnisse ab 4000\n' % (hla, len(faelle)))
    f.write('#PROT STUFE=2\n#TROMMEL=KEEP\n#STARTE %04o\n' % sta)
    for adr in sorted(cells):
        f.write('%04o: %011o # Starter, Aufrufwort oder Zahl (gehoert nicht zum Baustein)\n' % (adr, cells[adr]))
    f.write('\nPr\u00fcfungen:\nBZ=%04o US=1\n' % a + '\n'.join(pruef) + '\n')
PYEOF
cp "$W/trommel.txt" "$W/trommel_geladen.txt"        # Stand nach dem Laden: Ausgangspunkt auch der Read-only-Pruefung
lauf betrieb
# 4. Read-only-Pruefung (Bahnsperrenschalter gesetzt: der Baustein darf zur Laufzeit keine Zelle seiner Spuren beschreiben):
#    derselbe Betrieb nochmals auf dem Stand nach dem Laden, mit Schreibsperre fuer die Spuren des Bausteins (und, bei HLA unter 2000, nach der
#    Regel der Bahnsperrenschalter --BASP 111111 fuer alle Bahnen unter Spur 2000); jeder verworfene Schreibzugriff wird gemeldet
#    und der Betrieb muss mit gesperrten Spuren dieselbe Ausgabe liefern (Test wahr).
cp "$W/trommel_geladen.txt" "$W/trommel_ro.txt"
python3 -I "$ORT/../Bst4.4/bst4_4_readonly.py" --basp 111111 --eigene-spuren --dmp "$W/asm/bst5_4.dmp" --hla "$HLA" -- \
    --MODUS=TEST --trommel "$W/trommel_ro.txt" "$W/bst5_4_betrieb.test" > "$W/readonly.ausgabe" 2>&1
rc=$?
tail -n 12 "$W/readonly.ausgabe" | grep -E "bst5_4_readonly|VERSTOSS|ausserhalb|Test " | head -n 14
[ $rc -eq 0 ] || fehler=1

if [ $fehler -eq 0 ]; then
    meld "alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)"
    exit 0
fi
meld "FEHLER (Arbeitsdateien: B54_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)"
exit 1
