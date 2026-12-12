#!/bin/bash
# bst2_2_ladetest.sh - Lade- und Betriebstest des BIS-Bausteins B 2.2 (bst2_2.asm), Version 0.01-006
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst2.2/bst2_2_ladetest.sh
#   B22_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Ablauf (nach dem Muster von bst2_3_ladetest.sh):
#   0. bst2_2.asm in einer Kopie assemblieren (--BAUSTEIN --OHNE-ENDEKZ), die .obj mit der Ablage Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_2.obj vergleichen.
#      Lage-Prüfung: die abs-Zellen RA, PS, LAC in bst2_2.asm müssen die des BIS-Minimalprogramms sein (dessen .asm, bei jeder Neuplatzierung nachziehen).
#   1. Leere Trommel, BIS-Minimalprogramm laden (testscripte/bis_ueber_kep_laden.sh), Band 212000. (Hauptleitadresse 2000) + bst2_2.obj.
#      Test "laden": Das Laden endet im Stopp sx (BZ 0041, US 1). Geprüft: Anschluss- und Ansprungzellen 0205, 0211, 7573, 7565 mit dem unbedingten Sprung 000 auf HLA + Einsprung (Festlegung des Inhabers 05.12.2026; aufgerufen wird sie immer mit 025; 7573 und 0205 führen zum selben Einsprung einspr_k5, einspr61 ist nur ein Name darauf).
#   2. Zusatzprüfung: Zelle für Zelle der Trommel gegen die Assemblerliste (.dmp); außerhalb des Bausteins darf sich nichts geändert haben.
#   3. Test "einzel": +61 (Ansprungzelle 7573) und K1 = 5 (Anschlusszelle 0205): eine Zahl bis zum Punkt, Ergebnis im AC (+61) bzw. auf HLA + RA (K1 = 5).
#   4. Test "satz9": K1 = 9, vier Sätze mit Satzende ":", SM, BM und ein Satz aus einer Zahl, dazwischen K1 = 0 (Wort speichern): die Ablage ist lückenlos,
#      RA und PS stimmen nach den Sätzen (B 1.1 speichert das letzte Wort des Satzes selbst), LAC bleibt.
#   5. Test "satz65": +65 (Ansprungzelle 7565, Leitadresse in R4 = 7745): jede Zahl wird gespeichert, auch die letzte, am Ende R4 := nächste Zielzelle,
#      im AC die letzte Zahl (ANNAHME des Inhabers, ungeprüft: +65 speichert über den Befehl in R4 und erhöht dessen Adresse je Wort um 01000).
#   6. Test "satz9b": Satzende als 1. Zeichen einer Zahl ohne Wort-Daten (Festlegung des Inhabers 04.12.2026): nach ZR in der neu begonnenen Zahl (":", SM, BM),
#      Punkt als 1. Zeichen einer weiteren Zahl (Wert 0), ZR vor dem Satzende, Satz ohne Zahl (liefert 0), ZR-Satzende in der ersten Zahl; danach K1 = 5 mit ":"
#      als 1. Zeichen (außerhalb des Satzes Wert 0, smod ist nach dem Satz zurückgesetzt). Zellen, in die 0 gespeichert wird, sind vorbelegt (Marke 07777777).
#   7. Test "satz65b": +65 zweimal hintereinander: Satzende nach ZR in der neu begonnenen Zahl, dann ein Satz ohne Zahl (speichert 0, R4 rückt um 1 vor).
#   Sollwerte von Hand hergeleitet: Wort = 2 * Z (dwf), negativ im Zweierkomplement über 33 Bit (2^33 - 2 * |Z|), Satzende : (015), SM (032), BM (072).
set -u
export LC_ALL=C.UTF-8
HLA=2000                                   # Hauptleitadresse, Vielfaches von 0100 (oktal)

ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
MPASM="Assembler/Claude/BIS-Minimalprogramm/BIS-Minimalprogramm.asm"
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py testscripte/bis_band_erzeugen.py \
         Tests/BIS-laden_ueber_KEP.test testscripte/bis_ueber_kep_laden.sh "$MPASM" "$ORT/bst2_2.asm"; do
    [ -e "$f" ] || { echo "bst2_2_ladetest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B22_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B22_ARBEIT" && cd "$B22_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst2_2_ladetest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>: Text in ein binär codiertes Lochband umwandeln (Leerzeichen = ZR, Zeilenende = SM)
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
bm() {    # bm <bandausgabe>: ein BM (Blockmarke 072, Lochbild 11101010) als Band
    python3 -I testscripte/bis_band_erzeugen.py '~' -o "$1" > "$W/umwandlung.log" 2>&1 || { cat "$W/umwandlung.log" >&2; meld "BM nicht erzeugt"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar>
lauf() {  # lauf <name>: Test <W>/bst2_2_<name>.test auf einer Kopie der geladenen Trommel ausführen
    cp "$W/trommel_baustein.txt" "$W/trommel.txt"
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/bst2_2_$1.test" > "$W/$1.ausgabe" 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0)"
    fi
    return $rc
}

# 0. Assemblieren (Kopie) und Ablage vergleichen
cp "$ORT/bst2_2.asm" "$W/asm/bst2_2.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst2_2.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
OBJ="$W/asm/bst2_2.obj"
ABLAGE="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_2.obj"
if [ -e "$ABLAGE" ] && cmp -s "$OBJ" "$ABLAGE"; then
    meld "Assembler rc 0, bst2_2.obj gleich der Ablage $ABLAGE"
else
    meld "FEHLER: bst2_2.obj weicht von der Ablage $ABLAGE ab (oder fehlt); neu ablegen mit: cp $OBJ $ABLAGE"
    fehler=1
fi

# Lage-Prüfung: abs-Zellen des Bausteins gegen das Minimalprogramm
for n in RA PS LAC; do
    a="$(sed -n "s/^$n: *abs *\\(0[0-7]*\\).*/\\1/p" "$ORT/bst2_2.asm" | head -n 1)"
    b="$(sed -n "s/^$n: *abs *\\(0[0-7]*\\).*/\\1/p" "$MPASM" | head -n 1)"
    if [ -n "$a" ] && [ "$a" = "$b" ]; then
        meld "Lage $n = $a (Baustein und Minimalprogramm gleich)"
    else
        meld "FEHLER: Zelle $n im Baustein '$a', im Minimalprogramm '$b': in bst2_2.asm nachziehen"; fehler=1
    fi
done
RAZ="$(sed -n 's/^RA: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
PSZ="$(sed -n 's/^PS: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"
LACZ="$(sed -n 's/^LAC: *abs *0*\([0-7]*\).*/\1/p' "$MPASM" | head -n 1)"

# Einsprünge aus der Symboldatei des Assemblers (Name,Adresse)
sym() { sed -n "s/^$1,\\([0-7]*\\)$/\\1/p" "$W/asm/bst2_2.sym"; }
for n in einspr61 einspr65 einspr_k5 einspr_k9 init_22 rs t sgn rs_s wz ic smod ex ex2 ex3; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst2_2.sym"; exit 3; }
done
sprung() { printf '0000%04o000' "$((8#$HLA + 8#$(sym $1)))"; }   # Wort "000 HLA+Einsprung" (unbedingter Sprung, Inhalt der Anschluss- und Ansprungzellen)

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst2_2.obj, Test "laden"
python3 testscripte/erzeuge_leere_trommel.py --aus "$W/trommel.txt" > /dev/null || exit 3
bash testscripte/bis_ueber_kep_laden.sh --trommel "$W/trommel.txt" > "$W/minimalprogramm.ausgabe" 2>&1 \
    || { tail -n 5 "$W/minimalprogramm.ausgabe"; meld "BIS-Minimalprogramm nicht geladen"; exit 3; }
cp "$W/trommel.txt" "$W/trommel_minimal.txt"
printf '21%s.' "$HLA" > "$W/vorspann.txt"
bin "$W/vorspann.txt" "$W/vorspann.bin"
cat "$W/vorspann.bin" "$OBJ" > "$W/band_laden.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Laden: Trommel = BIS-Minimalprogramm; Band 21$HLA. plus bst2_2.obj (Hauptleitadresse $HLA); das Laden endet im Stopp sx des BIS-Minimalprogramms"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/band_laden.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)"
    zelle 1001 0263 025 "025 0263 ; B 1.1: Band laden"
    zelle 1002 0000 020 "020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)"
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_22 (Aufruf 11 init_22 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1"
    echo "0205: $(sprung einspr_k5)   # Anschlusszelle K1 = 5: 000 HLA+einspr_k5 (unbedingter Sprung; B 1.1 ruft sie mit 025 0205 auf)"
    echo "0211: $(sprung einspr_k9)   # Anschlusszelle K1 = 9: 000 HLA+einspr_k9 (unbedingter Sprung; B 1.1 ruft sie mit 025 0211 auf)"
    echo "7573: $(sprung einspr61)   # Ansprungzelle +61: 000 HLA+einspr61 (unbedingter Sprung; aufgerufen mit 025 7573)"
    echo "7565: $(sprung einspr65)   # Ansprungzelle +65: 000 HLA+einspr65 (unbedingter Sprung; aufgerufen mit 025 7565)"
} > "$W/bst2_2_laden.test"
cp "$W/trommel_minimal.txt" "$W/trommel_baustein.txt"        # lauf kopiert zuerst: Ausgangspunkt des Ladens
cp "$W/trommel_minimal.txt" "$W/trommel.txt"
python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/bst2_2_laden.test" > "$W/laden.ausgabe" 2>&1
rc=$?
if [ $rc -ne 0 ]; then meld "Test laden: rc $rc (Ausgabe $W/laden.ausgabe, Auszug):"; tail -n 12 "$W/laden.ausgabe"; fehler=1; else meld "Test laden: Test wahr (rc 0)"; fi
cp "$W/trommel.txt" "$W/trommel_baustein.txt"                # ab hier: Trommel mit geladenem Baustein

# 2. Zusatzprüfung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unverändert
python3 -I - "$W/asm/bst2_2.dmp" "$W/trommel_minimal.txt" "$W/trommel.txt" "$HLA" <<'PYEOF'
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
# Rest der Trommel: erlaubt sind die Zellen des Bausteins (auch die reservierten db-Zellen), die Anschlusszellen 0205, 0211, 7573, 7565,
# die Starterzellen 1000 bis 1002 und die Ausführungszelle 0313 von B 1.1 (der Sofortbefehl des Bandes läuft über sie)
erlaubt = set(erw) | {0o205, 0o211, 0o7573, 0o7565, 0o1000, 0o1001, 0o1002, 0o313}
erlaubt |= {hla + a for a in range(0o1000)}                              # der ganze Bereich des Bausteins (db-Zellen liegen dazwischen)
fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst2_2_ladetest: Vergleich mit der Assemblerliste: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % (len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
[ $? -eq 0 ] || fehler=1

# 3. Test "einzel": +61 und K1 = 5
#    Band: 12675. (+61), 213000. (HLA 3000), 200. (RA := 0), dann K1 = 5 mit Zahlen; Ende /
#    dazu am Ende: 5 ":" (Satzende als 1. Zeichen ohne Satz = Wert 0), danach 5 7. (die Ablage bleibt lückenlos)
printf '%s' '12675.213000.200.53,025.5,7.5-14.52147483647.5.512 9.5-1 6.5-.5-2147483647.5:57./' > "$W/einzel.txt"
bin "$W/einzel.txt" "$W/einzel.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Einzelzahlen: +61 ueber die Ansprungzelle 7573 (Ergebnis im AC), dann K1 = 5 ueber die Anschlusszelle 0205 (Ergebnis auf HLA 3000 + RA)"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/einzel.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 1200 211 "211 1200 ; AC := Aufruf 025 7573 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr61 und wird mit 025 aufgerufen)"
    zelle 1002 1003 240 "240 1003 ; als Aufruf nach 1003 (wie ein Externbefehl +61 im Programm)"
    zelle 1003 0000 000 "(von 1002 mit dem Aufruf +61 überschrieben) ; liest 12675., Rückkehr nach 1004"
    zelle 1004 1100 240 "240 1100 ; Ergebnis +61 speichern"
    zelle 1005 0263 025 "025 0263 ; B 1.1: 213000. 200. und K1 = 5 ueber die Anschlusszelle, Ende mit /"
    zelle 1006 0000 020 "020 0 ; Stopp"
    zelle 1200 7573 025 "Konstante: Aufruf 025 7573 (Ansprungzelle +61)"
    zelle 3011 7777 777 "Vorbelegung (Marke): damit eine gespeicherte 0 erkennbar ist"
    echo
    echo "Prüfungen:"
    echo "BZ=1007 US=1"
    echo "1100: 00000061406   # +61: 12675. = 2 * 12675 = 25350"
    echo "3000: 00000013642   # K1 = 5: 3,025. (Komma nach der 1. Ziffer ueberlesen) = 6050"
    echo "3001: 00000000016   # K1 = 5: ,7. (Komma vor der 1. Ziffer ueberlesen) = 14"
    echo "3002: 77777777744   # K1 = 5: -14. = 2^33 - 28"
    echo "3003: 37777777776   # K1 = 5: 2147483647. = 2^32 - 2"
    echo "3004: 00000000000   # K1 = 5: Punkt allein = 0"
    echo "3005: 00000000022   # K1 = 5: 12 ZR 9. (ZR loescht die Zahl) = 18"
    echo "3006: 00000000014   # K1 = 5: -1 ZR 6. (ZR loescht auch das Minus) = 12"
    echo "3007: 00000000000   # K1 = 5: -. (Minus und Punkt) = 0"
    echo "3010: 40000000002   # K1 = 5: -2147483647. = 2^33 - (2^32 - 2) = 2^32 + 2"
    echo "3011: 00000000000   # K1 = 5: ':' als 1. Zeichen (Satzende ohne Wort-Daten, kein Satz) wirkt wie der Punkt = 0 (Marke ueberschrieben)"
    echo "3012: 00000000016   # K1 = 5: 7. = 14 (lueckenlos nach der 0)"
} > "$W/bst2_2_einzel.test"
lauf einzel

# 4. Test "satz9": K1 = 9, vier Saetze, dazwischen K1 = 0 (Wort speichern)
#    Satz A 9 5. -3. 12,5. :        -> 3000..3002 (10, -6, 250); danach 0 0 123.  -> 3003
#    Satz B 9 7. [ZR] 8. , 9. SM    -> 3004..3006 (14, 16, 18); danach 0 0 124.   -> 3007
#    Satz C 9 -1. 2. BM             -> 3010, 3011 (-2, 4); danach 0 0 125.        -> 3012
#    Satz D 9 77. :                 -> 3013 (154); danach 0 0 126.                -> 3014;  Ende /
printf '%s' '213000.200.95.-3.12,5.:00123.' > "$W/s9_a.txt"
printf '%s' '97. 8.,9.
00124.' > "$W/s9_b.txt"
printf '%s' '9-1.2.' > "$W/s9_c.txt"
printf '%s' '00125.977.:00126./' > "$W/s9_d.txt"
bin "$W/s9_a.txt" "$W/s9_a.bin"; bin "$W/s9_b.txt" "$W/s9_b.bin"; bin "$W/s9_c.txt" "$W/s9_c.bin"; bin "$W/s9_d.txt" "$W/s9_d.bin"; bm "$W/s9_bm.bin"
cat "$W/s9_a.bin" "$W/s9_b.bin" "$W/s9_c.bin" "$W/s9_bm.bin" "$W/s9_d.bin" > "$W/satz9.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Satz K1 = 9: vier Saetze mit Satzende :, SM, BM und einer einzelnen Zahl, dazwischen K1 = 0; Ablage auf HLA 3000 + RA, RA und PS danach richtig"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/satz9.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 0263 025 "025 0263 ; B 1.1: alles Weitere liest B 1.1, Ende mit /"
    zelle 1002 0000 020 "020 0 ; Stopp"
    echo
    echo "Prüfungen:"
    echo "BZ=1003 US=1"
    echo "3000: 00000000012   # Satz A: 5. = 10"
    echo "3001: 77777777772   # Satz A: -3. = 2^33 - 6"
    echo "3002: 00000000372   # Satz A: 12,5. = 250 (letztes Wort, von B 1.1 gespeichert)"
    echo "3003: 00000000123   # K1 = 0 nach Satz A: lueckenlos auf 3003"
    echo "3004: 00000000016   # Satz B: 7. = 14"
    echo "3005: 00000000020   # Satz B: ZR zwischen den Zahlen, 8. = 16"
    echo "3006: 00000000022   # Satz B: Komma zwischen den Zahlen, 9. = 18 (Satzende SM)"
    echo "3007: 00000000124   # K1 = 0 nach Satz B"
    echo "3010: 77777777776   # Satz C: -1. = 2^33 - 2"
    echo "3011: 00000000004   # Satz C: 2. = 4 (Satzende BM)"
    echo "3012: 00000000125   # K1 = 0 nach Satz C"
    echo "3013: 00000000232   # Satz D: 77. = 154 (Satz aus einer Zahl)"
    echo "3014: 00000000126   # K1 = 0 nach Satz D"
    echo "$RAZ: 00000015000   # RA = 13 Worte * 01000"
    echo "$PSZ: 00003015240   # PS = 240 auf 3015 (naechstes Wort)"
    echo "$LACZ: 00003000240   # LAC = LA1 + 0240 unveraendert"
} > "$W/bst2_2_satz9.test"
lauf satz9

# 5. Test "satz65": +65, R4 = 7745 = 240 3100; Satz 5. [ZR] -3. , 12,5. [ZR] , :
printf '%s' '5. -3.,12,5. ,:' > "$W/s65.txt"
bin "$W/s65.txt" "$W/s65.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Satz +65: Leitadresse in R4 (7745) = 240 3100; Ansprungzelle 7565; jede Zahl wird gespeichert, auch die letzte, R4 danach = 240 3103"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/s65.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 1200 211 "211 1200 ; AC := Transportbefehl 240 3100"
    zelle 1002 7745 240 "240 7745 ; R4 := Transportbefehl"
    zelle 1003 1201 211 "211 1201 ; AC := Aufruf 025 7565 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr65 und wird mit 025 aufgerufen)"
    zelle 1004 1005 240 "240 1005 ; als Aufruf nach 1005 (wie ein Externbefehl +65 im Programm)"
    zelle 1005 0000 000 "(von 1004 mit dem Aufruf +65 überschrieben) ; liest den Satz, Rückkehr nach 1006"
    zelle 1006 1100 240 "240 1100 ; AC (letzte Zahl) speichern"
    zelle 1007 7745 211 "211 7745 ; AC := R4"
    zelle 1010 1101 240 "240 1101 ; R4 nach dem Satz speichern"
    zelle 1011 0000 020 "020 0 ; Stopp"
    zelle 1200 3100 240 "Konstante: Befehl 240 3100"
    zelle 1201 7565 025 "Konstante: Aufruf 025 7565 (Ansprungzelle +65)"
    echo
    echo "Prüfungen:"
    echo "BZ=1012 US=1"
    echo "3100: 00000000012   # 5. = 10"
    echo "3101: 77777777772   # -3. = 2^33 - 6 (ZR und Komma zwischen den Zahlen)"
    echo "3102: 00000000372   # 12,5. = 250 (auch die letzte Zahl wird gespeichert)"
    echo "1100: 00000000372   # im AC: letzte Zahl"
    echo "1101: 00003103240   # R4 = 240 3103 (naechste Zielzelle)"
} > "$W/bst2_2_satz65.test"
lauf satz65

# 6. Test "satz9b": Satzende als 1. Zeichen einer Zahl (ohne Wort-Daten), HLA 3000, acht Saetze, dazwischen K1 = 0 (Wort, Ziffern oktal)
#    Satz E 9 5. 6. 7 ZR :        -> 3000 (10), 3001 (12, von B 1.1); die 7 entfaellt; K1 = 0 0127            -> 3002
#    Satz F 9 -1. 7 ZR SM         -> 3003 (-2, von B 1.1); K1 = 0 0130                                          -> 3004
#    Satz G 9 3. 4. 8 ZR BM       -> 3005 (6), 3006 (8, von B 1.1); K1 = 0 0131                                 -> 3007
#    Satz H 9 5. ZR . ZR 6. :     -> 3010 (10), 3011 (0: Punkt als 1. Zeichen einer weiteren Zahl), 3012 (12); K1 = 0 0132 -> 3013
#    Satz I 9 5. ZR :             -> 3014 (10, von B 1.1; ZR vor dem Satzende); K1 = 0 0133                      -> 3015
#    Satz J 9 :                   -> 3016 (0: Satz ganz ohne Zahl); K1 = 0 0134                                  -> 3017
#    Satz J2 9 7 ZR :             -> 3020 (0: ZR-Satzende in der ersten Zahl); K1 = 0 0135                       -> 3021
#    dann K1 = 5 mit ":" als 1. Zeichen: 0 -> 3022 (smod ist nach dem Satz zurueckgesetzt); K1 = 0 0136         -> 3023;  Ende /
#    Dann RA = 024 * 01000 (20 Worte), PS = 240 3024. Zellen mit gespeicherter 0 sind vorbelegt (Marke), sonst waere die 0 nicht von "nicht geschrieben" zu unterscheiden.
printf '%s' '213000.200.95. 6. 7 :00127.9-1. 7 ' > "$W/s9b_a.txt"
printf '\n' > "$W/s9b_sm.txt"
printf '%s' '00130.93. 4. 8 ' > "$W/s9b_b.txt"
printf '%s' '00131.95. . 6.:00132.95. :00133.9:00134.97 :00135.5:00136./' > "$W/s9b_c.txt"
bin "$W/s9b_a.txt" "$W/s9b_a.bin"; bin "$W/s9b_sm.txt" "$W/s9b_sm.bin"; bin "$W/s9b_b.txt" "$W/s9b_b.bin"; bin "$W/s9b_c.txt" "$W/s9b_c.bin"
bm "$W/s9b_bm.bin"
cat "$W/s9b_a.bin" "$W/s9b_sm.bin" "$W/s9b_b.bin" "$W/s9b_bm.bin" "$W/s9b_c.bin" > "$W/satz9b.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Satz K1 = 9, Satzende als 1. Zeichen einer Zahl ohne Wort-Daten (nach ZR, Punkt, leerer Satz) und K1 = 5 mit ':' als 1. Zeichen danach"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/satz9b.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 0263 025 "025 0263 ; B 1.1: alles Weitere liest B 1.1, Ende mit /"
    zelle 1002 0000 020 "020 0 ; Stopp"
    for a in 3011 3016 3020 3022; do zelle $a 7777 777 "Vorbelegung (Marke): damit eine gespeicherte 0 erkennbar ist"; done
    echo
    echo "Prüfungen:"
    echo "BZ=1003 US=1"
    echo "3000: 00000000012   # Satz E: 5. = 10"
    echo "3001: 00000000014   # Satz E: 6. = 12 (letzte Zahl, von B 1.1 gespeichert); die 7 vor ZR und ':' entfaellt"
    echo "3002: 00000000127   # K1 = 0 nach Satz E"
    echo "3003: 77777777776   # Satz F: -1. = 2^33 - 2 (letzte Zahl); die 7 vor ZR und SM entfaellt"
    echo "3004: 00000000130   # K1 = 0 nach Satz F"
    echo "3005: 00000000006   # Satz G: 3. = 6"
    echo "3006: 00000000010   # Satz G: 4. = 8 (letzte Zahl); die 8 vor ZR und BM entfaellt"
    echo "3007: 00000000131   # K1 = 0 nach Satz G"
    echo "3010: 00000000012   # Satz H: 5. = 10"
    echo "3011: 00000000000   # Satz H: Punkt als 1. Zeichen einer weiteren Zahl = 0 (Marke ueberschrieben)"
    echo "3012: 00000000014   # Satz H: 6. = 12 (letzte Zahl)"
    echo "3013: 00000000132   # K1 = 0 nach Satz H"
    echo "3014: 00000000012   # Satz I: 5. = 10; ZR vor dem Satzende ist ueberlesen"
    echo "3015: 00000000133   # K1 = 0 nach Satz I"
    echo "3016: 00000000000   # Satz J: Satz ganz ohne Zahl liefert 0, B 1.1 speichert sie (Marke ueberschrieben)"
    echo "3017: 00000000134   # K1 = 0 nach Satz J"
    echo "3020: 00000000000   # Satz J2: 7 ZR ':' in der ersten Zahl, die 7 entfaellt, Satz ohne Zahl = 0 (Marke ueberschrieben)"
    echo "3021: 00000000135   # K1 = 0 nach Satz J2"
    echo "3022: 00000000000   # K1 = 5 nach den Saetzen: ':' als 1. Zeichen = 0 (Marke ueberschrieben; smod steht wieder auf 000 fk_vz)"
    echo "3023: 00000000136   # K1 = 0 nach K1 = 5"
    echo "$RAZ: 00000024000   # RA = 20 Worte * 01000"
    echo "$PSZ: 00003024240   # PS = 240 auf 3024 (naechstes Wort)"
    echo "$LACZ: 00003000240   # LAC = LA1 + 0240 unveraendert"
} > "$W/bst2_2_satz9b.test"
lauf satz9b

# 7. Test "satz65b": +65 zweimal hintereinander, R4 = 240 3200; erster Satz 5. 6. 7 ZR :, zweiter Satz nur ':'
printf '%s' '5. 6. 7 ::' > "$W/s65b.txt"
bin "$W/s65b.txt" "$W/s65b.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.2 Satz +65 zweimal: Satzende nach ZR in der neu begonnenen Zahl, dann ein Satz ohne Zahl (speichert 0); R4 danach = 240 3203"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/s65b.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 1200 211 "211 1200 ; AC := Transportbefehl 240 3200"
    zelle 1002 7745 240 "240 7745 ; R4 := Transportbefehl"
    zelle 1003 1201 211 "211 1201 ; AC := Aufruf 025 7565 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr65 und wird mit 025 aufgerufen)"
    zelle 1004 1005 240 "240 1005 ; als Aufruf nach 1005"
    zelle 1005 0000 000 "(von 1004 mit dem Aufruf +65 überschrieben) ; liest 5. 6. 7 ZR :, Rückkehr nach 1006"
    zelle 1006 1100 240 "240 1100 ; AC (letzte Zahl des 1. Satzes) speichern"
    zelle 1007 1201 211 "211 1201 ; AC := Aufruf 025 7565 (Konstante)"
    zelle 1010 1011 240 "240 1011 ; als Aufruf nach 1011"
    zelle 1011 0000 000 "(von 1010 mit dem Aufruf +65 überschrieben) ; liest ':' (Satz ohne Zahl), Rückkehr nach 1012"
    zelle 1012 1101 240 "240 1101 ; AC (0) speichern"
    zelle 1013 7745 211 "211 7745 ; AC := R4"
    zelle 1014 1102 240 "240 1102 ; R4 nach beiden Saetzen speichern"
    zelle 1015 0000 020 "020 0 ; Stopp"
    zelle 1200 3200 240 "Konstante: Befehl 240 3200"
    zelle 1201 7565 025 "Konstante: Aufruf 025 7565 (Ansprungzelle +65)"
    zelle 1101 7777 777 "Vorbelegung (Marke): damit eine gespeicherte 0 erkennbar ist"
    zelle 3202 7777 777 "Vorbelegung (Marke): damit eine gespeicherte 0 erkennbar ist"
    echo
    echo "Prüfungen:"
    echo "BZ=1016 US=1"
    echo "3200: 00000000012   # 1. Satz: 5. = 10"
    echo "3201: 00000000014   # 1. Satz: 6. = 12 (auch die letzte Zahl wird gespeichert); die 7 vor ZR und ':' entfaellt"
    echo "3202: 00000000000   # 2. Satz ohne Zahl speichert 0 (Marke ueberschrieben)"
    echo "1100: 00000000014   # AC nach dem 1. Satz: letzte Zahl"
    echo "1101: 00000000000   # AC nach dem 2. Satz: 0 (Marke ueberschrieben)"
    echo "1102: 00003203240   # R4 = 240 3203 (naechste Zielzelle)"
} > "$W/bst2_2_satz65b.test"
lauf satz65b

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler, solange der Baustein nicht read-only nachgewiesen ist:
# das Band bei HLA 0400 laden (--BASP=100000) und 110272025. im Betrieb unter 111111 laufen lassen (testscripte/lochstreifen_basp_pruefen.sh)
if [ -f testscripte/lochstreifen_basp_pruefen.sh ]; then
    bp="$(bash testscripte/lochstreifen_basp_pruefen.sh "$OBJ" 0400 - BETRIEB='110272025.' BZ1=0041 BZ=0041 2>&1 | grep -E 'lauf[12]_|ABWEICHUNG|in Ordnung' | tr '\n' ' ')"
    meld "Hinweis Bahnsperre (HLA 0400, Betrieb 111111; kein Fehler): $bp"
fi

if [ $fehler -eq 0 ]; then
    meld "alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Einzelzahlen, Satz K1 = 9, Satz +65, Satzende als 1. Zeichen)"
    exit 0
fi
meld "FEHLER (Arbeitsdateien: B22_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)"
exit 1
