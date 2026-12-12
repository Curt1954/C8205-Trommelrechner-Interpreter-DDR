#!/bin/bash
# bst2_3_ladetest.sh - Lade- und Betriebstest des BIS-Bausteins B 2.3 (bst2_3.asm), Version 0.01-006
#
# Aufruf (von überall):  bash Assembler/BIS-Bausteine/Bst2.3/bst2_3_ladetest.sh
#   B23_ARBEIT=<Ordner>  behält Trommeln, Bänder und Testdateien in diesem Ordner (sonst temporärer Ordner, am Ende gelöscht)
# Rückgabecode: 0 alles in Ordnung, 1 eine Prüfung ist fehlgeschlagen, 3 Umgebungsfehler.
#
# Ablauf (so wurde B 2.3 als BIS-Baustein geprüft; Verfahren nach Anhang B, Abschnitt "Ladeversuch im Interpreter"):
#   0. bst2_3.asm in einer Kopie assemblieren (mit --BAUSTEIN --OHNE-ENDEKZ; rc 0, keine Warnung zählt nicht, nur rc), die .obj mit der Ablage
#      Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_3.obj vergleichen (muss gleich sein).
#   1. Leere Trommel, BIS-Minimalprogramm laden (KEP laden, das KEP liest BIS-Minimalprogramm.kep von Leser 2: testscripte/bis_ueber_kep_laden.sh). Band = Vorspann 212000. (Hauptleitadresse 2000) + bst2_3.obj.
#      Test "laden": Start bei 1000 (030 4600 = Kanal 1, 025 0263 = B 1.1, 020 0). Der Hilfscode init_23 wird mit Aufruf gestartet (Sofortbefehl 11 init_23 025) und kehrt mit 000 rs in die Folgezelle der Ausführungszelle PX1 zurück: das Laden endet im Stopp sx (Zelle 0040, BZ 0041, US 1; Normalverhalten, Festlegung des Inhabers 02.12.2026; das Bandende wird nicht gelesen);
#      geprüft: Anschluss- und Ansprungzellen 0206, 0207, 7570, 7571 mit dem unbedingten Sprung 000 auf HLA + Einsprung (Festlegung des Inhabers 05.12.2026; aufgerufen wird sie immer mit 025).
#   2. Zusatzprüfung: Zelle für Zelle der Trommel gegen die Assemblerliste (.dmp; Wörter mit K2 = 1 um die HLA verschoben);
#      außerhalb des Bausteins, des Hilfscodes, der Anschlusszellen, der Starterzellen 1000 bis 1002, der Ausführungszelle ae_ex 0313 (bis Stand 097: 0166) und des Arbeitsbereichs 7600 bis 7777
#      darf sich gegenüber der Trommel mit dem Minimalprogramm nichts geändert haben.
#   3. Test "betrieb": Starter ruft die Ansprungzellen 7570 (+62, Tetraden) und 7571 (+63, Fk8) wie ein Externbefehl im Programm,
#      dann liest B 1.1 213000. 200. (HLA 3000, RA 0) und Zahlen mit K1 = 6 und 7 über die Anschlusszellen 0206 und 0207; Ergebnis auf 1100, 1101, 3000 bis 3007.
#      Sollwerte von Hand hergeleitet: Tetraden = BCD-Ziffern rechtsbündig (12345678. = 0x12345678), Fk8 = ganze Zahl im Zweierkomplement
#      über 33 Bit (-355. = 2^33 - 355).
set -u
export LC_ALL=C.UTF-8
HLA=2000                                   # Hauptleitadresse, Vielfaches von 0100 (oktal)

ORT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$ORT/../../.." && pwd)"
cd "$ROOT" || exit 3
for f in c8205_interp.py Assembler/_Linux/c82ass Hilfsprogramme/c8205_lochstreifen_umwandlung.py testscripte/erzeuge_leere_trommel.py \
         Tests/BIS-laden_ueber_KEP.test testscripte/bis_ueber_kep_laden.sh "$ORT/bst2_3.asm"; do
    [ -e "$f" ] || { echo "bst2_3_ladetest: Datei fehlt: $f" >&2; exit 3; }
done

if [ -n "${B23_ARBEIT:-}" ]; then
    W="$(mkdir -p "$B23_ARBEIT" && cd "$B23_ARBEIT" && pwd)"
else
    W="$(mktemp -d)"
    trap 'rm -rf "$W"' EXIT
fi
mkdir -p "$W/asm"
fehler=0
meld() { echo "bst2_3_ladetest: $*"; }
bin() {   # bin <textdatei> <bandausgabe>: Text in ein binär codiertes Lochband umwandeln (eine Zeile ohne Zeilenende)
    python3 -I Hilfsprogramme/c8205_lochstreifen_umwandlung.py --LS-LESER "$1" --LS-STANZER "$2" --IN-BIN > "$W/umwandlung.log" 2>&1 \
        || { cat "$W/umwandlung.log" >&2; meld "Umwandlung von $1 fehlgeschlagen"; exit 3; }
}
zelle() { printf '%s: 0000%s%s # %s\n' "$1" "$2" "$3" "$4"; }   # zelle <Adresse> <Operandadresse> <Operationscode> <Kommentar> (Wort = 4 Stellen 0000, Adresse, Code)
lauf() {  # lauf <name>: Test <W>/bst2_3_<name>.test auf der Arbeitstrommel ausführen, Rückgabecode des Interpreters liefern
    python3 -I c8205_interp.py --MODUS=TEST --trommel "$W/trommel.txt" "$W/bst2_3_$1.test" > "$W/$1.ausgabe" 2>&1
    rc=$?
    if [ $rc -ne 0 ]; then
        meld "Test $1: rc $rc (Ausgabe $W/$1.ausgabe, Auszug):"; tail -n 12 "$W/$1.ausgabe"; fehler=1
    else
        meld "Test $1: Test wahr (rc 0)"
    fi
    return $rc
}

# 0. Assemblieren (Kopie, damit der Baustein-Ordner sauber bleibt) und Ablage vergleichen
cp "$ORT/bst2_3.asm" "$W/asm/bst2_3.asm"
( cd Assembler && ./_Linux/c82ass -p "$W/asm" -s bst2_3.asm -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --no-color > "$W/asm/assembler.ausgabe" 2>&1 )
rc=$?
[ $rc -eq 0 ] || { tail -n 20 "$W/asm/assembler.ausgabe"; meld "Assembler rc $rc"; exit 1; }
OBJ="$W/asm/bst2_3.obj"
ABLAGE="Lochstreifen/im_BIS-Format/BIS-Bausteine/bst2_3.obj"
if [ -e "$ABLAGE" ] && cmp -s "$OBJ" "$ABLAGE"; then
    meld "Assembler rc 0, bst2_3.obj gleich der Ablage $ABLAGE"
else
    meld "FEHLER: bst2_3.obj weicht von der Ablage $ABLAGE ab (oder fehlt); neu ablegen mit: cp $OBJ $ABLAGE"
    fehler=1
fi

# Einsprünge aus der Symboldatei des Assemblers (Name,Adresse)
sym() { sed -n "s/^$1,\([0-7]*\)$/\1/p" "$W/asm/bst2_3.sym"; }
for n in einspr62 einspr63 einspr_k6 einspr_k7 init_23; do
    [ -n "$(sym $n)" ] || { meld "Symbol $n fehlt in bst2_3.sym"; exit 3; }
done
sprung() { printf '0000%04o000' "$((8#$HLA + 8#$(sym $1)))"; }   # Wort "000 HLA+Einsprung" (unbedingter Sprung, Inhalt der Anschlusszellen K1)

# 1. Trommel mit BIS-Minimalprogramm, Band 212000. + bst2_3.obj, Test "laden"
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
    echo "#DOK-0001 B 2.3 Laden: Trommel = BIS-Minimalprogramm; Band 21$HLA. plus bst2_3.obj (Hauptleitadresse $HLA); das Laden endet im Stopp sx des BIS-Minimalprogramms (Start des Hilfscodes mit 025)"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/band_laden.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen (Starter, gehört nicht zum Baustein)"
    zelle 1001 0263 025 "025 0263 ; B 1.1: Band laden"
    zelle 1002 0000 020 "020 0 ; Stopp (wird nicht erreicht: das Laden hält vorher im Stopp sx)"
    echo
    echo "Prüfungen:"
    echo "BZ=0041 US=1   # init_23 (Aufruf 11 init_23 025) kehrt mit 000 rs nach PX1 (000 sx) zurueck: Stopp sx (Zelle 0040), BZ = sx + 1; das / am Bandende wird nicht gelesen"
    echo "0206: $(sprung einspr_k6)   # Anschlusszelle K1 = 6: 000 HLA+einspr_k6 (unbedingter Sprung; B 1.1 ruft sie mit 025 0206 auf)"
    echo "0207: $(sprung einspr_k7)   # Anschlusszelle K1 = 7: 000 HLA+einspr_k7 (unbedingter Sprung; B 1.1 ruft sie mit 025 0207 auf)"
    echo "7570: $(sprung einspr62)   # Ansprungzelle +62: 000 HLA+einspr62 (unbedingter Sprung; aufgerufen mit 025 7570)"
    echo "7571: $(sprung einspr63)   # Ansprungzelle +63: 000 HLA+einspr63 (unbedingter Sprung; aufgerufen mit 025 7571)"
} > "$W/bst2_3_laden.test"
lauf laden

# 2. Zusatzprüfung: geladene Zellen gegen die Assemblerliste, Rest der Trommel unverändert
python3 -I - "$W/asm/bst2_3.dmp" "$W/trommel_minimal.txt" "$W/trommel.txt" "$HLA" <<'PYEOF'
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
# Rest der Trommel: erlaubt sind die Zellen des Bausteins, die Arbeitszellen rs, t, neg (nur reserviert), der Hilfscode,
# die Anschlusszellen 0206, 0207, 7570, 7571, die Starterzellen 1000 bis 1002, die Ausführungszelle ae_ex (0313; bis Stand 097: 0166) von B 1.1
# (der Sofortbefehl des Bandes läuft über sie) und der Arbeitsbereich 7600 bis 7777
erlaubt = set(erw) | {hla + 0o41, hla + 0o42, hla + 0o43, 0o206, 0o207, 0o7570, 0o7571, 0o1000, 0o1001, 0o1002, 0o313}
fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
for a in fremd:
    print('  Zelle %04o ausserhalb des Bausteins geaendert: %011o -> %011o' % (a, t0[a], t1[a]))
print('bst2_3_ladetest: Vergleich mit der Assemblerliste: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen' % (len(erw), len(bad), len(fremd)))
sys.exit(1 if bad or fremd or not erw else 0)
PYEOF
[ $? -eq 0 ] || fehler=1

# 3. Test "betrieb": +62 und +63 über die Ansprungzellen, dann K1 = 6 und 7 über B 1.1
#    Band: 65437100. (+62), -355. (+63), 213000. (HLA 3000), 200. (RA := 0; 21 setzt RA nicht zurück), 6 12345678., 7 -12345678., 6 65437100., 7 99999999.,
#          7 . (Punkt allein), 6 . (Punkt allein), 7 -5., 6 1234567., Ende /
printf '%s' '65437100.-355.213000.200.612345678.7-12345678.665437100.799999999.7.6.7-5.61234567./' > "$W/betrieb.txt"
bin "$W/betrieb.txt" "$W/betrieb.bin"
{
    echo "Trommeldatei:"
    echo "#DOK-0001 B 2.3 Betrieb: Trommel mit geladenem Baustein (Leitadresse $HLA); Starter ruft +62 und +63 über die Ansprungzellen 7570 und 7571, dann B 1.1 mit K1 = 6 und 7 über die Anschlusszellen 0206 und 0207"
    echo "#PROT STUFE=2"
    echo "#TROMMEL=KEEP"
    echo "#STARTE 1000"
    echo "--leser1 $W/betrieb.bin"
    zelle 1000 4600 030 "030 04600 ; Kanal 1 (Leser 1) anwählen"
    zelle 1001 1200 211 "211 1200 ; AC := Aufruf 025 7570 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr62 und wird mit 025 aufgerufen)"
    zelle 1002 1005 240 "240 1005 ; als Aufruf nach 1005 (wie ein Externbefehl +62 im Programm)"
    zelle 1003 1201 211 "211 1201 ; AC := Aufruf 025 7571 (Konstante; die Ansprungzelle enthält den Sprung 000 HLA+einspr63 und wird mit 025 aufgerufen)"
    zelle 1004 1007 240 "240 1007 ; als Aufruf nach 1007 (wie ein Externbefehl +63 im Programm)"
    zelle 1005 0000 000 "(von 1002 mit dem Aufruf +62 überschrieben) ; liest 65437100. als Tetraden, Rückkehr nach 1006"
    zelle 1006 1100 240 "240 1100 ; Ergebnis +62 speichern"
    zelle 1007 0000 000 "(von 1004 mit dem Aufruf +63 überschrieben) ; liest -355. als Fk8, Rückkehr nach 1010"
    zelle 1010 1101 240 "240 1101 ; Ergebnis +63 speichern"
    zelle 1011 0263 025 "025 0263 ; B 1.1: 213000. 200. und K1 = 6, 7 über die Anschlusszellen, Ende mit /"
    zelle 1012 0000 020 "020 0 ; Stopp"
    zelle 1200 7570 025 "Konstante: Aufruf 025 7570 (Ansprungzelle +62)"
    zelle 1201 7571 025 "Konstante: Aufruf 025 7571 (Ansprungzelle +63)"
    echo
    echo "Prüfungen:"
    echo "BZ=1013 US=1"
    echo "1100: 14520670400   # +62: 65437100. Tetraden = 0x65437100"
    echo "1101: 77777777235   # +63: -355. Fk8 = 2^33 - 355"
    echo "3000: 02215053170   # K1 = 6: 12345678. Tetraden = 0x12345678"
    echo "3001: 77720717262   # K1 = 7: -12345678. Fk8"
    echo "3002: 14520670400   # K1 = 6: 65437100. Tetraden"
    echo "3003: 00575360377   # K1 = 7: 99999999. Fk8"
    echo "3004: 00000000000   # K1 = 7: Punkt allein = 0"
    echo "3005: 00000000000   # K1 = 6: Punkt allein = 0"
    echo "3006: 77777777773   # K1 = 7: -5. Fk8"
    echo "3007: 00110642547   # K1 = 6: 1234567. (7 Ziffern) Tetraden = 0x1234567"
} > "$W/bst2_3_betrieb.test"
lauf betrieb

# Hinweis Bahnsperre (Festlegung 06.12.2026: Betrieb unter 111111); kein Fehler, solange der Baustein nicht read-only nachgewiesen ist:
# das Band bei HLA 0400 laden (--BASP=100000) und 110341025. im Betrieb unter 111111 laufen lassen (testscripte/lochstreifen_basp_pruefen.sh)
if [ -f testscripte/lochstreifen_basp_pruefen.sh ]; then
    bp="$(bash testscripte/lochstreifen_basp_pruefen.sh "$OBJ" 0400 - BETRIEB='110341025.' BZ1=0041 BZ=0041 2>&1 | grep -E 'lauf[12]_|ABWEICHUNG|in Ordnung' | tr '\n' ' ')"
    meld "Hinweis Bahnsperre (HLA 0400, Betrieb 111111; kein Fehler): $bp"
fi

if [ $fehler -eq 0 ]; then
    meld "alles in Ordnung (Laden, Vergleich mit der Assemblerliste, Betrieb)"
    exit 0
fi
meld "FEHLER (Arbeitsdateien: B23_ARBEIT=<Ordner> setzen und neu starten, um sie zu behalten)"
exit 1
