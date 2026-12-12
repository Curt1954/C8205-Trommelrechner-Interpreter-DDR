#!/bin/bash
# bst2_2_nach_b25_satztest.sh - Ladereihenfolge- und Satztest B 2.5 -> B 2.2, Version 0.01-004
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst2.2/bst2_2_nach_b25_satztest.sh
#   B22B25_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Zweck: Der Test, den bst2_2_ladetest.sh nicht enthält: B 2.2 wird NACH B 2.5 geladen (Regel des Inhabers: Bausteine, die über B 2.5
#   angesprochen werden, kommen immer nach B 2.5), und der Satz (K1 = 9) liest 10 Zahlen auf einen freien Speicherbereich (04000).
# Ablauf:
#   0. bst2_2.asm in einer Kopie assemblieren (--BAUSTEIN --OHNE-ENDEKZ), die .obj mit der Ablage Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_2.obj vergleichen
#      (nur für die Symbole der Einsprünge; geladen werden die Bänder der Ablage selbst: bst2_5.obj und bst2_2.obj).
#   1. Trommel = Trommel/Trommelvorlagen/MP.txt (KEP + BIS-Minimalprogramm, "MP-Trommel"), unverändert als Ausgangspunkt (Kopie).
#   2. Test "laden25": Band bst2_5.obj (enthält 210000. und den Start von init_25) laden: Stopp sx (BZ 0041, US 1); die Ansprungzellen 7540..7577
#      und die Anschlusszellen 0403..0410, 0430..0437 tragen den Stopp 020 <eigene Adresse>.
#   3. Test "laden22": Band 212000. + bst2_2.obj auf dieselbe Trommel: Stopp sx; 0205 und 0211 (Anschlusszellen K1) sowie 7573 und 7565 (Ansprungzellen) tragen den unbedingten Sprung 000 HLA+Einsprung (Festlegung des Inhabers 05.12.2026: Anschlusszellen 07540 bis 07577 enthalten Sprungbefehle, der Aufruf geschieht immer mit 025); die übrigen B-2.5-Stoppzellen bleiben.
#      Zusatzprüfung: Zelle für Zelle gegen die Assemblerliste (.dmp); außer B 2.2 selbst und den Anschlusszellen darf sich nichts geändert haben (B 2.5 bleibt heil).
#   4. Test "satz": Band 214000. (LA1 := 04000, RA := 0), dann K1 = 9 mit 10 Zahlen (positiv, negativ, mit Komma, mit ZR und Komma zwischen den Zahlen,
#      größte Zahl 2147483647, 10 Ziffern), Satzende ":", dann "/" (Ende). Geprüft: 04000..04011 = die 10 Zahlen im dwf-Format (Wort = 2 * Z, negativ im
#      Zweierkomplement über 33 Bit), 04012 und 03777 unberührt (0), RA = 10 * 01000, PS = 240 auf 04012, LAC = LA1 + 0240, LA1 = 04000.
#   Sollwerte werden unabhängig vom Baustein aus den Zahlen gerechnet (dwf: 2 * Z, 2^33 - 2 * |Z|), nicht aus dessen Ausgabe.
set -u
export LC_ALL=C.UTF-8
HLA=2000                                   # Hauptleitadresse von B 2.2, Vielfaches von 0100 (oktal)
ZIEL=4000                                  # Ablage der Satzzahlen (oktal), freier Bereich (B 2.5: 0400.. und 7xxx, B 2.2: 2000..2305)

ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
MPTROMMEL="Trommel/Trommelvorlagen/MP.txt"
MPASM="Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm"
ABL="Lochstreifen/im_BIS-Format/BIS-Bausteine"
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py "$MPTROMMEL" "$MPASM" \
         "$ABL/bst2_5.obj" "$ABL/bst2_2.obj" "$ORT/bst2_2.asm"; do
    [ -e "$f" ] || { echo "bst2_2_nach_b25_satztest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B22B25_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B22B25_ARBEIT" && cd "$B22B25_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst2_2_nach_b25_satztest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>: Text in ein binär codiertes Lochband umwandeln (Leerzeichen = ZR, Zeilenende = SM)
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar>
stopp() { printf '0000%04o020' "$((8#$1))"; }                  # Stoppwort einer Zelle: 020 <eigene Adresse>
dwf() { printf '%011o' $(( (2 * $1 + (1 << 33)) % (1 << 33) )); }   # dwf: Wort = 2 * Z, negativ im Zweierkomplement über 33 Bit
kopf() {  # kopf <name> <text> <band>: Kopfzeilen einer Testdatei (Trommel bleibt wie sie ist: KEEP)
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 nach B 2.5, $1: $2"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $3"
}
starter() {  # Starter: Kanal 1 (Leser 1) anwählen, B 1.1 aufrufen, Stopp
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zu den Bausteinen)"
    zelle 1001 0263 025 "025 0263 ; B 1.1: alles Weitere liest B 1.1 vom Band"
    zelle 1002 0000 020 "020 0 ; Stopp (beim Laden wird er nicht erreicht: das Laden hält vorher im Stopp sx)"
}
lauf() {  # lauf <name>: Test <W>/b22b25_<name>.test auf der Arbeitstrommel <W>/trommel.txt ausführen (die Trommel ändert sich dabei)
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/b22b25_$1.test" > "$W/$1.ausgabe" 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0), ${SECONDS} s seit Start"
    fi
    return $rc
}

# 0. B 2.2 assemblieren (Kopie, nur für die Symbole) und Ablage vergleichen
cp "$ORT/bst2_2.asm" "$W/asm/bst2_2.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst2_2.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
if cmp -s "$W/asm/bst2_2.obj" "$ABL/bst2_2.obj"; then
    meld "Assembler rc 0, bst2_2.obj gleich der Ablage $ABL/bst2_2.obj"
else
    meld "FEHLER: bst2_2.obj weicht von der Ablage $ABL/bst2_2.obj ab (die Ablage ist veraltet oder nicht eingespielt; sie wird geladen, die Symbole stammen aus dem Quelltext)."
    meld "  md5 Ablage: $(md5sum < "$ABL/bst2_2.obj" | cut -d' ' -f1)   md5 aus bst2_2.asm: $(md5sum < "$W/asm/bst2_2.obj" | cut -d' ' -f1)"
    if [ -n "${B22B25_ARBEIT:-}" ]; then
        meld "  Neu ablegen mit: cp $W/asm/bst2_2.obj $ABL/bst2_2.obj"
    else
        meld "  Der Arbeitsordner wird am Ende gelöscht: Skript mit B22B25_ARBEIT=<Ordner> wiederholen und dann cp <Ordner>/asm/bst2_2.obj $ABL/bst2_2.obj, oder die Ablage aus der Lieferung einspielen."
    fi
    fehler=1
fi
sym() { sed -n "s/^$1,\\([0-7]*\\)$/\\1/p" "$W/asm/bst2_2.sym"; }
for n in einspr61 einspr65 einspr_k5 einspr_k9; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst2_2.sym"; exit 3; }
done
sprung() { printf '0000%04o000' "$((8#$HLA + 8#$(sym $1)))"; }   # Wort "000 HLA+Einsprung" (unbedingter Sprung, Inhalt der Anschluss- und Ansprungzellen)
RAZ="$(sed -n 's/^RA: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
LA1Z="$(sed -n 's/^LA1: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
PSZ="$(sed -n 's/^PS: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
LACZ="$(sed -n 's/^LAC: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
for v in RAZ LA1Z PSZ LACZ; do [ -n "${!v}" ] || { meld "Lage von ${v%Z} im Minimalprogramm nicht gefunden"; exit 3; }; done

# 1. Ausgangspunkt: die MP-Trommel
cp "$MPTROMMEL" "$W/trommel.txt"
cp "$MPTROMMEL" "$W/trommel_mp.txt"
meld "Ausgangspunkt: $MPTROMMEL (KEP + BIS-Minimalprogramm)"

# 2. B 2.5 laden (Band = bst2_5.obj, enthält 210000. und den Sofortbefehl für init_25)
cp "$ABL/bst2_5.obj" "$W/band_b25.bin"
{
    kopf laden25 "Band bst2_5.obj (210000., Baustein, Start von init_25); das Laden endet im Stopp sx" "$W/band_b25.bin"
    starter
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_25 kehrt nach PX1 (000 sx) zurück: Stopp sx (Zelle 0040), BZ = sx + 1"
    for o in 7540 7565 7573 7577 0403 0410 0430 0437; do echo "$o: $(stopp $o)   # B 2.5: Stopp 020 $o (Ansprung- bzw. Anschlusszelle noch ohne Baustein)"; done
} > "$W/b22b25_laden25.test"
lauf laden25
cp "$W/trommel.txt" "$W/trommel_b25.txt"

# 3. B 2.2 laden (Band 212000. + bst2_2.obj) auf die Trommel mit B 2.5
printf '21%s.' "$HLA" > "$W/vorspann.txt"
bin "$W/vorspann.txt" "$W/vorspann.bin"
cat "$W/vorspann.bin" "$ABL/bst2_2.obj" > "$W/band_b22.bin"
{
    kopf laden22 "Band 21$HLA. plus bst2_2.obj (Hauptleitadresse $HLA) nach B 2.5; das Laden endet im Stopp sx" "$W/band_b22.bin"
    starter
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_22 kehrt mit 000 rs nach PX1 (000 sx) zurück: Stopp sx"
    echo "0205: $(sprung einspr_k5)   # Anschlusszelle K1 = 5: 000 HLA+einspr_k5 (unbedingter Sprung; B 1.1 ruft sie mit 025 0205 auf)"
    echo "0211: $(sprung einspr_k9)   # Anschlusszelle K1 = 9: 000 HLA+einspr_k9 (unbedingter Sprung; B 1.1 ruft sie mit 025 0211 auf)"
    echo "7573: $(sprung einspr61)   # Ansprungzelle +61: 000 HLA+einspr61 (unbedingter Sprung; B 1.1 ruft sie mit 025 7573 auf)"
    echo "7565: $(sprung einspr65)   # Ansprungzelle +65: 000 HLA+einspr65 (unbedingter Sprung; B 1.1 ruft sie mit 025 7565 auf)"
    for o in 7540 7577 0403 0410 0430 0437; do echo "$o: $(stopp $o)   # B 2.5 bleibt: Stopp 020 $o"; done
} > "$W/b22b25_laden22.test"
lauf laden22
cp "$W/trommel.txt" "$W/trommel_b22.txt"

# Zusatzprüfung: B-2.2-Zellen gegen die Assemblerliste; gegenüber der Trommel mit B 2.5 darf sich sonst nichts geändert haben
python3 -I - "$W/asm/bst2_2.dmp" "$W/trommel_b25.txt" "$W/trommel_b22.txt" "$HLA" <<'PYEOF'
import re, sys
dmp, vorher, nachher, hla = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 8)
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
        m = re.match(r'^([0-7]{4}): (\d\d) ([0-7]{11})\b', z)             # Datenwort dw, dwf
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
# erlaubt sind die Zellen von B 2.2 (auch die reservierten db-Zellen), die Anschlusszellen 0205, 0211, 7573, 7565, die Starterzellen 1000 bis 1002
# und die Ausführungszelle 0313 von B 1.1 (der Sofortbefehl des Bandes läuft über sie); B 2.5 darf sich nirgends ändern
erlaubt = set(erw) | {0o205, 0o211, 0o7573, 0o7565, 0o1000, 0o1001, 0o1002, 0o313}
erlaubt |= {hla + a for a in range(0o1000)}
fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb von B 2.2 geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst2_2_nach_b25_satztest: Vergleich mit der Assemblerliste: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen (B 2.5 unversehrt)' % (len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
[ $? -eq 0 ] || fehler=1

# 4. Test "satz": LA1 := 04000, K1 = 9 mit 10 Zahlen
#    Band: 214000. (K1 = 2, K2 = 1: LA1 := 04000, RA := 0), 9 (Satz) und die Zahlen, Satzende ":", "/" (Ende)
ZAHLEN=(1 12 123 1234 12345 -123456 31415 2147483647 -2147483647 1234567890)
TEXTE=('1.' '12.' ',123.' ' 1234.' '12345.' '-123456.' '3,1415.' '2147483647.' '-2147483647.' '1234567890.')   # Komma und ZR zwischen den Zahlen werden überlesen
BANDTEXT="21${ZIEL}.9"
for t in "${TEXTE[@]}"; do BANDTEXT="$BANDTEXT$t"; done
BANDTEXT="$BANDTEXT:/"
printf '%s' "$BANDTEXT" > "$W/satz.txt"
bin "$W/satz.txt" "$W/satz.bin"
cp "$W/trommel_b22.txt" "$W/trommel.txt"
{
    kopf satz "Band $BANDTEXT : LA1 := 0$ZIEL, K1 = 9 mit 10 Zahlen, Satzende :, Ablage ab 0$ZIEL im dwf-Format" "$W/satz.bin"
    starter
    echo
    echo "Prüfungen:"
    echo "BZ=1003 US=1   # B 1.1 endet bei / im Stopp 1002"
    for i in $(seq 0 9); do
        a="$(printf '%04o' $((8#$ZIEL + i)))"
        echo "$a: $(dwf ${ZAHLEN[$i]})   # Zahl $((i + 1)): ${TEXTE[$i]} = ${ZAHLEN[$i]}, dwf = 2 * Z (negativ: 2^33 - 2 * |Z|)$([ $i -eq 9 ] && echo ' (letzte Zahl des Satzes, von B 1.1 gespeichert)')"
    done
    echo "$(printf '%04o' $((8#$ZIEL + 10))): 00000000000   # hinter der 10. Zahl nichts geschrieben (Zelle war 0)"
    echo "$(printf '%04o' $((8#$ZIEL - 1))): 00000000000   # vor der 1. Zahl nichts geschrieben (Zelle war 0)"
    echo "$LA1Z: $(printf '0000%04o000' $((8#$ZIEL)))   # LA1 = 0$ZIEL * 01000"
    echo "$RAZ: $(printf '%011o' $((10 * 8#1000)))   # RA = 10 Worte * 01000 (B 2.2 setzt RA nach dem Satz)"
    echo "$PSZ: $(printf '0000%04o240' $((8#$ZIEL + 10)))   # PS = 240 auf das nächste Wort"
    echo "$LACZ: $(printf '0000%04o240' $((8#$ZIEL)))   # LAC = LA1 + 0240 unverändert"
} > "$W/b22b25_satz.test"
lauf satz

if [ $fehler -eq 0 ]; then meld "ALLES IN ORDNUNG (${SECONDS} s)"; exit 0; else meld "FEHLER (siehe oben)"; exit 1; fi
