#!/bin/bash
# bst2_5_ladetest.sh - Lade- und Betriebstest des BIS-Bausteins B 2.5 (bst2_5.asm), Version 0.01-005
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst2.5/bst2_5_ladetest.sh
#   B25_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
#   B25_ZEITLIMIT=<s>    Zeitlimit je Interpreterlauf in Sekunden (Vorgabe 120; ein Haenger endet mit rc 124 statt den Test zu blockieren)
#   B25_BASP=<abcdef>    Bahnsperrenschalter der Betriebstests (Vorgabe 111111 = Betrieb, Regel des Inhabers; der Test "laden" läuft immer ohne Sperre)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Ablauf (Verfahren wie bst2_3_ladetest.sh, Anhang B, Abschnitt "Ladeversuch im Interpreter"):
#   0. bst2_5.asm in einer Kopie assemblieren (--BAUSTEIN --OHNE-ENDEKZ, rc 0), die .obj mit der Ablage
#      Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj vergleichen (muss gleich sein).
#   1. Leere Trommel, BIS-Minimalprogramm laden (testscripte/bis_ueber_kep_laden.sh), Band = bst2_5.obj (enthält 210000. = Hauptleitadresse 0
#      und den Start des Hilfscodes init_25 als Sofortbefehl). Test "laden": Start bei 1000; das Laden endet im Stopp sx.
#      Geprüft: Anschlusszellen 0220, 0222, 0224 (000 + Einsprung, unbedingter Sprung) und die mit Stopp (020 + eigene Adresse) gefüllten Zellen
#      7540 bis 7577, 0403 bis 0410, 0430 bis 0437.
#   2. Zusatzprüfung: Zelle für Zelle der Trommel gegen die Assemblerliste (.dmp); sonst darf sich nichts ändern.
#   3. Test "betrieb": 13 Externbefehle über B 1.1 (K1 = +), Sollwerte von Hand hergeleitet (Kopf des Tests).
#   4. Tests "bd": D4 und B1 mit eingetragenen Sprungbefehlen 000 (aufgerufen mit 025), D1 (Stopp auf 7562), "d2" (Stopp 7557), "d3" und "b7" (Stopp-Füllung in
#      den Anschlusszellen: der Aufruf 025 führt den Stopp in der Zelle selbst aus), "d0" (Druck von 7777 als Triaden, Schreibwerk-Ausgabe).
set -u
export LC_ALL=C.UTF-8

ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py \
         Tests/BIS-laden_ueber_KEP.test testscripte/bis_ueber_kep_laden.sh "$ORT/bst2_5.asm"; do
    [ -e "$f" ] || { echo "bst2_5_ladetest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B25_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B25_ARBEIT" && cd "$B25_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst2_5_ladetest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar>
lauf() {  # lauf <name>: Test auf der Arbeitstrommel (Kopie der Trommel nach dem Laden) ausführen
    cp "$W/trommel_geladen.txt" "$W/trommel.txt"
    local basp=""; [ "$1" = laden ] || basp="--BASP ${B25_BASP:-111111}"   # Laden ohne Sperre (init_25 schreibt in den B/D-Teil), alle Betriebstests unter 111111 (Regel des Inhabers; B25_BASP=000000 schaltet ab)
    timeout -k 5 "${B25_ZEITLIMIT:-120}" python3 -I c8205_interp.py --MODUS=TEST $basp --trommel "$W/trommel.txt" "$W/bst2_5_$1.test" > "$W/$1.ausgabe" 2>&1   # rc 124 = Zeitlimit (Haenger)
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0)"
    fi
    return $rc
}
kopf() {  # kopf <name> <text> <bandbin>: Kopfzeilen einer Testdatei
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.5 $1: $2"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $3"
}

# 0. Assemblieren (Kopie) und Ablage vergleichen
cp "$ORT/bst2_5.asm" "$W/asm/bst2_5.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst2_5.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
OBJ="$W/asm/bst2_5.obj"
ABLAGE="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_5.obj"
if [ -e "$ABLAGE" ] && cmp -s "$OBJ" "$ABLAGE"; then
    meld "Assembler rc 0, bst2_5.obj gleich der Ablage $ABLAGE"
else
    meld "FEHLER: bst2_5.obj weicht von der Ablage $ABLAGE ab (oder fehlt); neu ablegen mit: cp $OBJ $ABLAGE"
    fehler=1
fi

sym() { sed -n "s/^$1,\([0-7]*\)$/\1/p" "$W/asm/bst2_5.sym"; }
for n in einspr_plus einspr_B einspr_D einspr_D0 ausf rs_bd init_25; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst2_5.sym"; exit 3; }
done
AUSF=$(sym ausf)
aufruf() { printf '0000%04o025' "$((8#$(sym $1)))"; }   # Zeigerbefehl "025 Einsprung" (HLA = 0)
sprung() { printf '0000%04o000' "$((8#$(sym $1)))"; }   # Sprung "000 Einsprung" (HLA = 0), Inhalt der Anschlusszellen K1
stopp() { printf '0000%04o020' "$((8#$1))"; }            # Stoppwort einer Zelle: 020 <eigene Adresse>

# 1. Trommel mit BIS-Minimalprogramm, Band = bst2_5.obj, Test "laden"
python3 testscripte/erzeuge_leere_trommel.py --aus "$W/trommel.txt" > /dev/null || exit 3
bash testscripte/bis_ueber_kep_laden.sh --trommel "$W/trommel.txt" > "$W/minimalprogramm.ausgabe" 2>&1 \
    || { tail -n 5 "$W/minimalprogramm.ausgabe"; meld "BIS-Minimalprogramm nicht geladen"; exit 3; }
cp "$W/trommel.txt" "$W/trommel_minimal.txt"
cp "$OBJ" "$W/band_laden.bin"
{
    kopf laden "Trommel = BIS-Minimalprogramm; Band bst2_5.obj (210000., Baustein, Start des Hilfscodes init_25); das Laden endet im Stopp sx" "$W/band_laden.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)"
    zelle 1001 0263 025 "025 0263 ; B 1.1: Band laden"
    zelle 1002 0000 020 "020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)"
    echo
    echo "Prüfungen:"
    echo "BZ=${SX_BZ:-0041} US=1   # init_25 kehrt nach PX1 (000 sx) zurück: Stopp sx, BZ = sx + 1"
    echo "0220: $(sprung einspr_plus)   # Anschlusszelle K1 = +: 000 einspr_plus (unbedingter Sprung; B 1.1 ruft sie mit 025 0220 auf)"
    echo "0222: $(sprung einspr_B)   # Anschlusszelle K1 = B: 000 einspr_B (unbedingter Sprung)"
    echo "0224: $(sprung einspr_D)   # Anschlusszelle K1 = D: 000 einspr_D (unbedingter Sprung)"
    for a in $(seq $((8#7540)) $((8#7577))); do o=$(printf '%04o' $a); echo "$o: $(stopp $o)   # Ansprungzelle $o: Stopp 020 $o"; done
    for a in $(seq $((8#0403)) $((8#0410))); do o=$(printf '%04o' $a); echo "$o: $(stopp $o)   # Anschlusszelle D$((a - 8#0400)) ($o): Stopp 020 $o"; done
    for a in $(seq $((8#0430)) $((8#0437))); do o=$(printf '%04o' $a); echo "$o: $(stopp $o)   # Anschlusszelle B$((a - 8#0430)) ($o): Stopp 020 $o"; done
} > "$W/bst2_5_laden.test"
cp "$W/trommel_minimal.txt" "$W/trommel_geladen.txt"
lauf laden
cp "$W/trommel.txt" "$W/trommel_geladen.txt"          # ab hier: Trommel mit geladenem Baustein

# 2. Zusatzprüfung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unverändert
python3 -I - "$W/asm/bst2_5.dmp" "$W/trommel_minimal.txt" "$W/trommel_geladen.txt" <<'PYEOF'
import re, sys
dmp, vorher, nachher = sys.argv[1], sys.argv[2], sys.argv[3]
def trommel(p):
    d = {}
    for z in open(p, encoding='utf-8'):
        a, w = z.split(':')
        d[int(a, 8)] = int(w.strip(), 8)
    return d
t0, t1 = trommel(vorher), trommel(nachher)
erw = {}
for z in open(dmp, encoding='utf-8'):
    m = re.match(r'^([0-7]{4}):\s+(\S+)\s+(\S+)(?:\s+(\S+))?', z)
    if not m:
        continue
    a = int(m.group(1), 8)
    if len(m.group(2)) == 2 and re.fullmatch(r'[0-7]+', m.group(3)):
        k2 = int(m.group(2))
        if re.fullmatch(r'[0-7]{4}', m.group(3)) and m.group(4) and re.fullmatch(r'[0-7]{3}', m.group(4)):
            w = (int(m.group(3), 8) << 9) | int(m.group(4), 8)               # Befehl aaaa BAZ
        else:
            w = int(m.group(3), 8)                                            # dw, da, dbn-Folgezeile
    elif re.fullmatch(r'[0-7]', m.group(2)):
        k2, w = 0, int(m.group(2), 8)                                         # erste Zeile eines dw/db mit Marke (K2-Spalte leer)
    else:
        continue
    if k2 not in (0, 1):
        continue
    erw[a] = w                                                                # HLA = 0: keine Verschiebung
symadr = {}
for z in open(dmp.replace('.dmp', '.sym'), encoding='utf-8'):
    n, _, v = z.strip().partition(',')
    if v and re.fullmatch(r'[0-7]+', v):
        symadr[n] = int(v, 8)
# beim Laden veraenderte Zellen: Hilfscode-Arbeitszellen, mit Stopp gefuellte Anschlusszellen (je eigene Pruefung im Test "laden")
arbeit = set()
for n in ('rs_init', 'rs_f', 'cnt', 'lim', 'ex'):
    erw.pop(symadr[n], None)
    arbeit.add(symadr[n])                                                     # beim Laden veraendert, aber erlaubt
for a in list(range(0o403, 0o411)) + list(range(0o430, 0o440)):
    erw.pop(a, None)
bad = [(a, w, t1[a]) for a, w in sorted(erw.items()) if t1[a] != w]
for a, w, ist in bad:
    print('  Zelle %04o: soll %011o ist %011o' % (a, w, ist))
# erlaubt ausserhalb des Bausteins: Anschlusszellen 0220, 0222, 0224, gefuellte Zellen 7540..7577, 0403..0410, 0430..0437 (sind im Baustein
# teilweise mit dbn belegt), Starterzellen 1000 bis 1002, die Ausfuehrungszelle des Sofortbefehls von B 1.1 (0313) und der Arbeitsbereich ab 7600
erlaubt = set(erw) | arbeit | {0o220, 0o222, 0o224, 0o1000, 0o1001, 0o1002, 0o313} | set(range(0o7540, 0o7600)) | set(range(0o403, 0o411)) | set(range(0o430, 0o440))
fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst2_5_ladetest: Vergleich mit der Assemblerliste: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % (len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
[ $? -eq 0 ] || fehler=1

# 3. Test "betrieb": Externbefehle K1 = + (Anschlusszelle 0220); Band: 213000. 200. (LA1 := 3000, RA := 0), danach 13 Externbefehle, Ende /
#    Sollwerte von Hand: Wort = Quellzelle + Parameter; p3 p2 p1 als Tetraden in die ersten 12 Bit (Oktalziffern 1 bis 4), q als Triade in die
#    erste Oktalziffer; Codes auf Ansprungzellen 7540 bis 7577 liefern den Aufruf 025 <Ansprungzelle> (Aenderung 06.12.2026), nicht den Inhalt der Zelle.
printf '%s' '213000.200.+01123.+73.+21.+153.+3512.+17.+17123.+78.+08.+256.+04999.+70./' > "$W/betrieb.txt"
bin "$W/betrieb.txt" "$W/betrieb.bin"
{
    kopf betrieb "Externbefehle über K1 = + (Anschlusszelle 0220) bei geladenem Baustein, Ergebnis über B 1.1 nach 3000 ff." "$W/betrieb.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 0263 025 "025 0263 ; B 1.1: 213000. 200. und 12 Externbefehle, Ende mit /"
    zelle 1002 0000 020 "020 0 ; Stopp"
    echo
    echo "Prüfungen:"
    echo "BZ=1003 US=1"
    echo "3000: 04437773240   # +01123.: 240 7773 (R1 := AC) + Tetraden 1 2 3 = 0x123 in Oktalziffern 1 bis 4 (0443)"
    echo "3001: 00002720030   # +73.: 030 2720 (WRZL), kein Parameter"
    echo "3002: 00007553025   # +21.: Aufruf 025 7553 (Ansprungzelle, nicht deren Inhalt)"
    echo "3003: 30007542025   # +153.: +15 (q): Aufruf 025 7542, q = 3 als Triade in die erste Oktalziffer"
    echo "3004: 00227560025   # +3512.: +35 = Aufruf 025 7560, p2 p1 = 1 2 = 0x012 = 0022"
    echo "3005: 00000000164   # +17.: ungültiger Code, Leerbefehl 164 0000"
    echo "3006: 00000000164   # +17123.: ungültig, Rest bis zum Punkt überlesen"
    echo "3007: 00000000164   # +78.: Ziffer 8 als O2, Index über 077, Leerbefehl"
    echo "3010: 00000000164   # +08.: Ziffer 8 als O2 bei O1 = 0 (Index 010 = ungültig), Leerbefehl"
    echo "3011: 60007543025   # +256.: +25 (q): Aufruf 025 7543, q = 6"
    echo "3012: 46317745240   # +04999.: 240 7745, p3 p2 p1 = 9 9 9 = 0x999 = Oktalziffern 4631"
    echo "3013: 00004700030   # +70.: 030 4700 (Anwahl Kanal 0)"
} > "$W/bst2_5_betrieb.test"
lauf betrieb

# 4. B/D-Teil: Hilfsroutine 2100 zählt Aufrufe in 2301 (je Aufruf + 1), Eintrag D4 (0404) und B1 (0431) = 000 2100 (Sprung; B 2.5 ruft die Dienstzelle mit 025 auf)
#    Band "d4b1d1" (b und d immer klein: KB, kein Umschaltzeichen vor der Ziffer K2; Festlegung des Inhabers 03.12.2026): D4 und B1 rufen die Routine (Zähler 2), D1 springt auf 7562 (Stopp 020 7562, BZ = 7563)
cat > "$W/bd_zellen.txt" <<ZEOF
$(zelle 2100 2105 240 "240 2105 ; Hilfsroutine (Ersatz für ein Serviceprogramm): Rückkehrwort sichern")
$(zelle 2101 2301 211 "211 2301 ; Zähler laden")
$(zelle 2102 2302 210 "210 2302 ; + 1")
$(zelle 2103 2301 240 "240 2301 ; Zähler speichern")
$(zelle 2104 2105 000 "000 2105 ; Rückkehr")
2105: 00000000000 # Rückkehrwort
2302: 00000000001 # Konstante 1
ZEOF
einsp="$(printf '0000%04o000' $((8#2100)))"   # Inhalt der Dienstzellen D4 und B1: Sprung 000 2100 (Festlegung des Inhabers 05.12.2026; B 2.5 ruft die Zelle mit 025 auf, das Rückkehrwort liegt im AC)
band_test() {   # band_test <name> <bandtext> <Text> <Pruefzeilen...>: eigenes Band, Eintraege D4 und B1 als Anfangswerte der Testdatei
    local n="$1" t="$2" txt="$3"; shift 3
    printf '%s' "$t" > "$W/$n.txt"; bin "$W/$n.txt" "$W/$n.bin"
    {
        kopf "$n" "$txt" "$W/$n.bin"
        zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
        zelle 1001 0263 025 "025 0263 ; B 1.1: Band lesen"
        zelle 1002 0000 020 "020 0 ; Stopp (nur erreicht, wenn das Band mit / endet)"
        echo "0404: $einsp # D4 := 000 2100 (Anfangswert der Testdatei wie ein Serviceprogramm beim Laden; im Betrieb unter BASP 111111 darf kein Programm dort schreiben)"
        echo "0431: $einsp # B1 := 000 2100 (Anfangswert, wie D4)"
        cat "$W/bd_zellen.txt"
        echo
        echo "Prüfungen:"
        printf '%s\n' "$@"
    } > "$W/bst2_5_$n.test"
    lauf "$n"
}
band_test bd 'd4b1d1' "D4 und B1 rufen die Hilfsroutine (Zähler 2), D1 springt auf 7562 (Stopp)" \
    "BZ=7563 US=1   # D1: 025 7562, Zelle 7562 = Stopp 020 7562: Halt, BZ = 7563" \
    "2301: 00000000002   # D4 und B1 haben je einmal die Routine 2100 gerufen" \
    "7773: 00000000000   # D1 hat 7777 (0) nach R1 kopiert"
band_test d2 'd2' "D2 springt auf 7557 (Stopp 020 7557)" "BZ=7560 US=1   # D2: 025 7557, Zelle 7557 = Stopp: BZ = 7560"
band_test d3 'd3' "D3: Anschlusszelle 0403 mit Stopp gefüllt, der Aufruf 025 0403 führt den Stopp in der Zelle selbst aus" \
    "BZ=0404 US=1   # Aufruf 025 0403 (ausf), Zelle 0403 = Stopp 020 0403: BZ = 0404"
band_test b7 'b7' "B7: Anschlusszelle 0437 mit Stopp gefüllt (der Aufruf 025 0437 führt den Stopp in der Zelle selbst aus)" \
    "BZ=0440 US=1   # Aufruf 025 0437 (ausf), Zelle 0437 = Stopp 020 0437: BZ = 0440"

# 5. D0 mit Schreibwerk: 7777 = 01234567012, direkter Aufruf der Anschlusszelle 0400 mit gesetztem Rückkehrwort rs_bd
mkdir -p "$W/sw"
printf '0123 4567 012\n' > "$W/d0_soll.txt"
RSBD=$(sym rs_bd)
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.5 d0: D0 druckt 7777 als Triaden (direkter Aufruf der Anschlusszelle 0400, Rückkehrwort in rs_bd), Schreibwerk-Ausgabe geprüft"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--sw-ausgabe $W/sw"
    zelle 1000 4500 030 "030 04500 ; Kanal 2 (Schreibwerk) anwählen"
    zelle 1001 1201 211 "211 1201 ; AC := 01234567012"
    zelle 1002 7777 240 "240 7777 ; 7777 setzen"
    zelle 1003 1202 211 "211 1202 ; AC := 000 1007 (Rückkehrwort)"
    zelle 1004 $RSBD 240 "240 $RSBD ; rs_bd setzen (wie B 1.1 es bei K1 = D tut)"
    zelle 1005 0400 025 "025 0400 ; D0"
    zelle 1006 0000 020 "020 0 ; (nicht erreicht)"
    zelle 1007 2720 030 "030 02720 ; Zeilenwechsel (D0 kehrt über rs_bd hierher zurück)"
    zelle 1010 0000 020 "020 0 ; Stopp"
    echo "1201: 01234567012 # Wort für 7777"
    zelle 1202 1007 000 "000 1007 ; Rückkehrwort"
    echo
    echo "Prüfungen:"
    echo "BZ=1011 US=1"
    echo "7777: 01234567012   # 7777 unverändert"
    echo "7773: 01234567012   # R1 = Kopie von 7777"
    echo "--pruefe-sw-ausgabe $W/d0_soll.txt"
} > "$W/bst2_5_d0.test"
lauf d0

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler, solange der Baustein nicht read-only nachgewiesen ist:
# das Band (HLA 0, absolut, PRECOMMAND 210000. im Streifen) laden (--BASP=100000) und init_25 im Betrieb unter 111111 laufen lassen (testscripte/lochstreifen_basp_pruefen.sh)
if [ -f testscripte/lochstreifen_basp_pruefen.sh ]; then
    bp="$(bash testscripte/lochstreifen_basp_pruefen.sh "$OBJ" 0000 - BETRIEB="$(printf '11%04o025.' "$((8#$(sym init_25)))")" BZ1=- 2>&1 | grep -E 'lauf[12]_|ABWEICHUNG|in Ordnung' | tr '\n' ' ')"
    meld "Hinweis Bahnsperre (HLA 0, Betrieb 111111; kein Fehler): $bp"
fi

if [ $fehler -eq 0 ]; then
    meld "alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb, B/D-Teil)"
    exit 0
fi
meld "FEHLER (Arbeitsdateien: B25_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)"
exit 1
