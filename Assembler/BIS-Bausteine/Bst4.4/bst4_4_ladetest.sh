#!/bin/bash
# bst4_4_ladetest.sh - Lade- und Betriebstest des BIS-Bausteins B 4.4 (bst4_4.asm), Version 0.01-003
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst4.4/bst4_4_ladetest.sh
#   B44_HLA=<oktal>      Hauptleitadresse (Vorgabe 2000); B44_STA=<oktal> Lage des Starters (Vorgabe 1000, bei HLA unter 2000: 4000)
#   B44_ABLAGE_EGAL=1    Abweichung der .obj von der Ablage ist kein Fehler (Zeitmessung und Entwicklung vor der Abnahme)
#   B44_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Ablauf (so wurde B 4.4 als BIS-Baustein geprüft; Verfahren nach Anhang B, Abschnitt "Ladeversuch im Interpreter"):
#   0. bst4_4.asm in einer Kopie assemblieren (mit --BAUSTEIN --OHNE-ENDEKZ; rc 0, keine Warnung zählt nicht, nur rc), die .obj mit der Ablage
#      Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj vergleichen (muss gleich sein).
#   1. Leere Trommel, BIS-Minimalprogramm laden (KEP laden, das KEP liest BIS-Minimalprogramm.kep von Leser 2: testscripte/bis_ueber_kep_laden.sh). Band = Vorspann 212000. (Hauptleitadresse 2000) + bst4_4.obj.
#      Test "laden": Start bei 1000 (030 4600 = Kanal 1, 025 0263 = B 1.1, 020 0). Der Hilfscode init_44 wird mit Aufruf gestartet (Sofortbefehl 11 init_44 025) und kehrt mit 000 rs in die Folgezelle der Ausführungszelle PX1 zurück: das Laden endet im Stopp sx (Zelle 0040, BZ 0041, US 1; Normalverhalten, Festlegung des Inhabers 02.12.2026; das Bandende wird nicht gelesen);
#      geprüft: Ansprungzelle 7557 mit dem unbedingten Sprung 000 auf HLA + Einsprung (Festlegung des Inhabers 05.12.2026; aufgerufen wird sie immer mit 025).
#   2. Zusatzprüfung: Zelle für Zelle der Trommel gegen die Assemblerliste (.dmp; Wörter mit K2 = 1 um die HLA verschoben);
#      außerhalb des Bausteins, des Hilfscodes, der Anschlusszellen, der Starterzellen 1000 bis 1002, der Ausführungszelle ae_ex 0313 (bis Stand 097: 0166) und des Arbeitsbereichs 7600 bis 7777
#      darf sich gegenüber der Trommel mit dem Minimalprogramm nichts geändert haben.
#   3. Test "betrieb": Starter ruft die Ansprungzelle 7557 (+44VN) wie ein Externbefehl im Programm (Aufrufwort 0 V N 7557 025 in der Aufrufzelle, Zahl vorher in R1 = 7773)
#      und druckt auf K2 (Schreibwerk) 23 Fälle, je mit Zeilenschaltung dahinter; die Schreibwerk-Ausgabe wird mit einer Sollliste verglichen (--pruefe-sw-ausgabe).
#      Sollwerte von Hand hergeleitet: Zahl = 10 Ziffern d9 bis d0, von d9 an V Ziffern, Komma, N Ziffern (abgeschnitten, nicht gerundet), führende Nullen als
#      Leerschritt, die letzte Stelle vor dem Komma immer als Ziffer, Vorzeichen am Ende (Minus oder Leerschritt); Wort = 2 * Z (FIPS-Festkomma).
set -u
export LC_ALL=C.UTF-8
STA=${B44_STA:-}                            # Lage des Starters (Zellen STA bis STA+2) und der Zahlen (ab STA+0500); Vorgabe 1000, bei HLA unter 2000 4000 (der Baustein belegt dort 1000)
HLA=${B44_HLA:-2000}                       # Hauptleitadresse, Vielfaches von 040 (oktal); B44_HLA=0400 für den Read-only-Test unter Spur 2000 (dort sind die Bahnsperrenschalter wirksam)

[ -n "$STA" ] || { [ $((8#$HLA)) -lt $((8#2000)) ] && STA=4000 || STA=1000; }
STA1=$(printf '%04o' $((8#$STA + 1))); STA2=$(printf '%04o' $((8#$STA + 2)))
ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py \
         Tests/BIS-laden_ueber_KEP.test testscripte/bis_ueber_kep_laden.sh "$ORT/bst4_4.asm"; do
    [ -e "$f" ] || { echo "bst4_4_ladetest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B44_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B44_ARBEIT" && cd "$B44_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst4_4_ladetest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>: Text in ein binär codiertes Lochband umwandeln (eine Zeile ohne Zeilenende)
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar> (Wort = 4 Stellen 0000, Adresse, Code)
lauf() {  # lauf <name>: Test <W>/bst4_4_<name>.test auf der Arbeitstrommel ausführen, Rückgabecode des Interpreters liefern
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/bst4_4_$1.test" > "$W/$1.ausgabe" 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0)"
    fi
    return $rc
}

# 0. Assemblieren (Kopie, damit der Baustein-Ordner sauber bleibt) und Ablage vergleichen
cp "$ORT/bst4_4.asm" "$W/asm/bst4_4.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst4_4.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
OBJ="$W/asm/bst4_4.obj"
ABLAGE="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj"
if [ -e "$ABLAGE" ] && cmp -s "$OBJ" "$ABLAGE"; then
    meld "Assembler rc 0, bst4_4.obj gleich der Ablage $ABLAGE"
elif [ "${B44_ABLAGE_EGAL:-0}" = 1 ]; then
    meld "Hinweis: bst4_4.obj weicht von der Ablage $ABLAGE ab (B44_ABLAGE_EGAL=1: zaehlt nicht als Fehler, z. B. fuer die Zeitmessung vor der Abnahme)"
else
    meld "FEHLER: bst4_4.obj weicht von der Ablage $ABLAGE ab (oder fehlt); neu ablegen mit: cp $OBJ $ABLAGE"
    fehler=1
fi

# Einsprünge aus der Symboldatei des Assemblers (Name,Adresse)
sym() { sed -n "s/^$1,\([0-7]*\)$/\1/p" "$W/asm/bst4_4.sym"; }
for n in einspr44 rs init_44; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst4_4.sym"; exit 3; }
done
sprung() { printf '0000%04o000' "$((8#$HLA + 8#$(sym $1)))"; }   # Wort "000 HLA+Einsprung" (unbedingter Sprung, Inhalt der Anschlusszellen K1)

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst4_4.obj, Test "laden"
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
    echo "#DOK-0001 B 4.4 Laden: Trommel = BIS-Minimalprogramm; Band 21$HLA. plus bst4_4.obj (Hauptleitadresse $HLA); das Laden endet im Stopp sx des BIS-Minimalprogramms (Start des Hilfscodes mit 025)"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE $STA"
    echo "--leser1 $W/band_laden.bin"
    zelle $STA 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)"
    zelle $STA1 0263 025 "025 0263 ; B 1.1: Band laden"
    zelle $STA2 0000 020 "020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)"
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_44 (Aufruf 11 init_44 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; das / am Bandende wird nicht gelesen"
    echo "7557: $(sprung einspr44)   # Ansprungzelle +44VN: 000 HLA+einspr44 (unbedingter Sprung; aufgerufen mit 025 7557)"
} > "$W/bst4_4_laden.test"
lauf laden

# 2. Zusatzprüfung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unverändert
cat > "$W/vgl.py" <<'PYEOF'
import re, sys
dmp, vorher, nachher, hla, rs, sta = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 8), int(sys.argv[5], 8), int(sys.argv[6], 8)
nach_betrieb = False     # (die Read-only-Prüfung läuft seit 0.01-002 über bst4_4_readonly.py: ein Vergleich nach dem Lauf sieht Zugriffe nicht, die der Baustein selbst zurücksetzt)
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
# Rest der Trommel: erlaubt sind die Zellen des Bausteins, die Rückkehrzelle rs (vom Hilfscode init_44 beschrieben), der Hilfscode,
# die Ansprungzelle 7557, die Starterzellen 1000 bis 1002, die Ausführungszelle ae_ex (0313; bis Stand 097: 0166) von B 1.1
# (der Sofortbefehl des Bandes läuft über sie) und der Arbeitsbereich 7600 bis 7777
erlaubt = set(erw) | {hla + rs, 0o7557, sta, sta + 1, sta + 2, 0o313}
fremd = [] if nach_betrieb else [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst4_4_ladetest: %s: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % ('Read-only-Pruefung nach dem Betrieb (Zellen des Bausteins unveraendert)' if nach_betrieb else 'Vergleich mit der Assemblerliste', len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
python3 -I "$W/vgl.py" "$W/asm/bst4_4.dmp" "$W/trommel_minimal.txt" "$W/trommel.txt" "$HLA" 0 "$STA"
[ $? -eq 0 ] || fehler=1

# 3. Test "betrieb": Aufruf der Ansprungzelle 7557 wie ein Externbefehl +44VN, Ausgabe auf K2, Vergleich mit der Sollliste
python3 -I - "$W" "$HLA" "$STA" <<'PYEOF'
import sys
W, hla, sta = sys.argv[1], int(sys.argv[2], 8), int(sys.argv[3], 8)
# (Z, V, N, Soll); in Soll steht x für einen Leerschritt; Sollwerte von Hand aus den Ziffern d9 bis d0 hergeleitet
faelle = [
    (-34715000, 3, 2, 'xx3,47-'),            # Beispiel der Dokumentation (Ziffern 0034715000)
    (-34715000, 2, 1, 'x0,3-'),              # Beispiel der Dokumentation
    (241036000, 3, 4, 'x24,1036x'),          # Beispiel der Dokumentation (Ziffern 0241036000)
    (0, 1, 0, '0x'),                         # Null, nur eine Stelle
    (0, 3, 0, 'xx0x'),                       # führende Nullen als Leerschritt, die letzte Stelle vor dem Komma immer
    (0, 3, 2, 'xx0,00x'),
    (0, 0, 0, 'x'),                          # V = N = 0: nur das Vorzeichen
    (7, 0, 0, 'x'),
    (1234567890, 0, 3, ',123x'),             # V = 0: Komma und N Ziffern ab d9
    (2147483647, 10, 0, '2147483647x'),      # größte Zahl
    (-2147483647, 10, 0, '2147483647-'),     # kleinste Zahl
    (2147483647, 5, 5, '21474,83647x'),
    (-5, 10, 0, 'xxxxxxxxx5-'),              # negative Zahl, neun führende Leerschritte
    (123, 6, 6, 'xxxxx0,012300x'),           # V + N > 10: die Stellen hinter d0 sind 0
    (100200300, 9, 0, 'x10020030x'),         # Nullen in der Mitte, d0 abgeschnitten
    (-100200300, 4, 5, 'x100,20030-'),
    (5, 0, 2, ',00x'),
    (1000000000, 10, 0, '1000000000x'),
    (-1, 1, 1, '0,0-'),
    (99, 10, 0, 'xxxxxxxx99x'),
    (1000001, 10, 0, 'xxx1000001x'),
    (2000000000, 1, 9, '2,000000000x'),      # Rest 0 nach der ersten Stelle
    (123789000, 2, 2, 'x1,23x'),             # abgeschnitten, nicht gerundet (nächste Ziffer 7)
]
cells = {}
a = sta
def put(adr, op, opnd): cells[adr] = (opnd << 9) | op
put(a, 0o030, 0o4500); a += 1                    # K2 (Schreibwerk) anwählen
kon = sta + 0o500
for z, v, n, soll in faelle:
    cells[kon] = (2 * z) & ((1 << 33) - 1)       # Wort = 2 * Z (Zweierkomplement über 33 Stellen)
    put(a, 0o211, kon); a += 1                   # AC := Zahl
    put(a, 0o240, 0o7773); a += 1                # R1 := Zahl
    cells[a] = (v << 25) | (n << 21) | (0o7557 << 9) | 0o25; a += 1   # Aufrufwort 0 V N 7557 025
    put(a, 0o030, 0o2720); a += 1                # Zeilenschaltung (dz $wrzl)
    kon += 1
put(a, 0o020, 0); a += 1                         # Stopp
with open(W + '/bst4_4_betrieb.test', 'w', encoding='utf-8') as f:
    f.write('Trommeldatei:\n#DOK-0001 B 4.4 Betrieb: Trommel mit geladenem Baustein (Leitadresse %04o); Starter ruft 7557 (+44VN) mit %d Fällen, Ausgabe auf K2\n' % (hla, len(faelle)))
    f.write('#PROT STUFE=2\n#TROMMEL=KEEP\n#STARTE %04o\n--sw-ausgabe %s/sw\n' % (sta, W))
    for adr in sorted(cells):
        f.write('%04o: %011o # Starter, Aufrufwort oder Zahl (gehört nicht zum Baustein)\n' % (adr, cells[adr]))
    f.write('\nPrüfungen:\nBZ=%04o US=1\n--pruefe-sw-ausgabe %s/betrieb_soll.txt\n' % (a, W))
open(W + '/betrieb_soll.txt', 'w', encoding='utf-8').write(''.join(s.replace('x', ' ') + '\n' for *_, s in faelle))
PYEOF
mkdir -p "$W/sw"
cp "$W/trommel.txt" "$W/trommel_geladen.txt"        # Stand nach dem Laden: Ausgangspunkt auch der Read-only-Pruefung
lauf betrieb
# 4. Read-only-Pruefung (Bahnsperrenschalter gesetzt: der Baustein darf zur Laufzeit keine Zelle seiner Spuren beschreiben):
#    derselbe Betrieb nochmals auf dem Stand nach dem Laden, mit Schreibsperre fuer die Spuren des Bausteins (und, bei HLA unter 2000, nach der
#    Regel der Bahnsperrenschalter --BASP 111111 fuer alle Bahnen unter Spur 2000); jeder verworfene Schreibzugriff wird gemeldet
#    und der Betrieb muss mit gesperrten Spuren dieselbe Ausgabe liefern (Test wahr).
cp "$W/trommel_geladen.txt" "$W/trommel_ro.txt"
python3 -I "$ORT/bst4_4_readonly.py" --basp 111111 --eigene-spuren --dmp "$W/asm/bst4_4.dmp" --hla "$HLA" -- \
    --MODUS=TEST --trommel "$W/trommel_ro.txt" "$W/bst4_4_betrieb.test" > "$W/readonly.ausgabe" 2>&1
rc=$?
tail -n 12 "$W/readonly.ausgabe" | grep -E "bst4_4_readonly|VERSTOSS|ausserhalb|Test " | head -n 14
[ $rc -eq 0 ] || fehler=1

if [ $fehler -eq 0 ]; then
    meld "alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)"
    exit 0
fi
meld "FEHLER (Arbeitsdateien: B44_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)"
exit 1
