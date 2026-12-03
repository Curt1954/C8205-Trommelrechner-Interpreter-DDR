#!/usr/bin/env bash
# anschlusszellentest-BIS_vom_LS.sh -- BIS-Anschlusstest mit Lochstreifen-Eingabe, ohne Pult, Auswertung mit diff
#
# Gegenstück zu anschlusszellentest-BIS.sh (dort wird von Hand am Pult eingegeben). Hier laufen alle Schritte von selbst:
#   1. Leertrommel, KEP laden (Test-Interpreter), BIS-Minimalprogramm laden (GRAFIK ohne Fenster)
#   2. Lauf A: Programmband BIS-Anschlusstest_vom_LS.obj in Leser 1, Tasten H G K1 R:
#              das BIS lädt den Test-Baustein, fill_anschl belegt die Anschlusszellen und schreibt den Hinweistext
#   3. Lauf B: Kennzeichenband (3 4 5 6 7 8 9 + B D /) in Leser 2, Tasten H G K2 R:
#              das BIS liest die Kennzeichen K1 vom Lochstreifen, jede Anschlusszelle druckt "K1 = <Zeichen>"
#   4. Lauf C (Ladeadressen): eigenes Band BIS-Anschlusstest_vom_LS-Ladeadressen.obj in Leser 1, Tasten H G K1 R.
#              Das Band lautet   212340.  sechs Wörter  203000.  fünf Wörter  /
#              (21 setzt die Hauptleitadresse HLA = 2340, 20 die Relativadresse RA = 3000; ein Wort kommt auf die Zelle
#              HLA + RA: die ersten sechs Wörter auf 2340 bis 2345, die fünf Wörter nach 203000. auf 2340 + 3000 = 5340 bis 5344).
#              Lauf C läuft auf dem gesicherten Trommelstand nach dem BIS-Laden: nach Lauf A und B stehen auf 2340 bis 2344
#              Werte des Anschlusstests (sein Band reicht von 2000 bis 2334).
#              Achtung: 3000 bis 3004 sind Konstanten des KEP (ab dem Laden des KEP belegt); das Ladeband berührt sie nicht.
#              Danach werden die belegten Zellen mit grep und sed aus Trommel/trommel.txt gezogen und mit diff verglichen.
#   5. Lauf D (.obj-Band auf 4000): Band BIS-Anschlusstest_vom_LS-obj_auf_4000.obj in Leser 1, Tasten H G K1 R, Bahnsperren wie Lauf C.
#              Das Band lautet   214000.  011234 5671.  01744,56.  01.  010.  0100.  /
#              (21 setzt HLA = 4000; fünf Wörter mit K1 = 0, K2 = 1: K2 = 1 addiert die Hauptleitadresse HLA * 01000 über das ganze
#              Wort zum Wert; das Leerzeichen (ZR) und das Komma stehen mitten in den Ziffern des ersten und zweiten Worts).
#              Erwartet wird die Belegung der fünf Zellen 4000 bis 4004 mit den Werten (5671 | 74456 | 0 | 0 | 0) zuzüglich
#              4000 * 01000 = 04000000 je Zelle; die Zelle 4005 hinter dem Block bleibt leer.
#              Lauf D läuft wie Lauf C auf dem gesicherten Trommelstand nach dem BIS-Laden. Die Zellen werden mit bash (grep, sed und
#              Rechnen mit $(( 8#... ))) aus Trommel/trommel.txt geholt und gegen das Feld OBJ_SOLL verglichen (keine Sollwert-Datei).
#   6. Auswertung mit diff gegen die Sollwerte in Test-Ergebnisvergleiche/:
#        BIS-Anschlusstest_vom_LS-sw-ausgabe.txt       Schreibwerk-Ausgabe von Lauf A und B
#        BIS-Anschlusstest_vom_LS-anschlusszellen.txt  Inhalt der Anschlusszellen 0203 .. 0224 in der Trommel (nach Lauf A)
#        BIS-Anschlusstest_vom_LS-ladeadressen.txt     Zellen 2340 .. 2346 und 5340 .. 5345 in der Trommel (nach Lauf C;
#                                                      2346 und 5345 sind die Zellen hinter den Blöcken und bleiben leer)
#      und für Lauf D die Zellen 4000 bis 4005 mit bash gegen OBJ_SOLL (siehe 5.).
#
# Eingabelochstreifen (R300-Code, acht Ziffern je Zeichen):
#   Leser 1: $LOCHSTREIFEN/im_BIS-Format/Sonstige/BIS-Anschlusstest_vom_LS.obj  (wird hier immer frisch assembliert;
#            der abgelegte Streifen dient nur zum Vergleich)
#   Leser 1: $LOCHSTREIFEN/im_BIS-Format/Sonstige/BIS-Anschlusstest_vom_LS-Ladeadressen.obj  (Lauf C; fehlt er, wird er aus
#            dem Text LA_TEXT in diesem Skript erzeugt; ist er da, wird er gelesen und mit LA_TEXT verglichen)
#   Leser 1: $LOCHSTREIFEN/im_BIS-Format/Sonstige/BIS-Anschlusstest_vom_LS-obj_auf_4000.obj  (Lauf D; wie bei Lauf C aus dem Text
#            OBJ_TEXT erzeugt, wenn er fehlt, sonst gelesen und mit OBJ_TEXT verglichen)
#   Leser 2: $LOCHSTREIFEN/Datenformat/BIS-Anschlusstest_vom_LS/kennzeichen_alle.ls  (fehlt er, wird er aus dem Text 3456789+bd/ erzeugt)
#
# Es wird kein Pult-Fenster geöffnet (--ohne-fenster). GRAFIK schaltet das Netz selbst ein und nach 15 s Wartezeit im Eingabe-Halt
# wieder aus; jeder Lauf dauert deshalb rund 15 s, das ganze Skript etwa eine Minute.
#
# Aufruf:  anschlusszellentest-BIS_vom_LS.sh [-y]      (-y: ohne Rückfrage, Trommel wird gelöscht)
# Rückgabe: 0 = alle Vergleiche stimmen, 1 = Abweichung (diff steht im Ergebnisordner), 2 = Fehler beim Ablauf
# Ergebnisordner: $BASIS/Test-Protokolle/anschlusstest_vom_LS/  (Läufe *.out/*.err, *.ist, *.diff)


# pfade.include liegt neben diesem Skript (Benutzer-Scripte/), ersatzweise eine Ebene darüber.
# Sie setzt BASIS, TROMMEL, LESER1, LOCHSTREIFEN.
SKRIPTDIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ -f "$SKRIPTDIR/pfade.include" ]; then
    . "$SKRIPTDIR/pfade.include"
elif [ -f "$SKRIPTDIR/../pfade.include" ]; then
    . "$SKRIPTDIR/../pfade.include"
else
    echo "Fehler: pfade.include nicht gefunden (gesucht in $SKRIPTDIR und darüber)."
    exit 2
fi

# Leser 2 liegt neben Leser 1 (virtuelle_Geraete/Leser2), falls pfade.include ihn nicht selbst setzt.
LESER2="${LESER2:-$(dirname "$LESER1")/Leser2}"

PROGRAMM="BIS-Minimalprogramm"
TEST="BIS-Anschlusstest_vom_LS"
KZ_STREIFEN="$LOCHSTREIFEN/Datenformat/$TEST/kennzeichen_alle.ls"
KZ_TEXT='3456789+bd/'                 # Kennzeichen K1 in Lage KB; b und d sind die BIS-Zeichen B und D; Ende mit /
SOLL_SW="$BASIS/Test-Ergebnisvergleiche/$TEST-sw-ausgabe.txt"
SOLL_ZELLEN="$BASIS/Test-Ergebnisvergleiche/$TEST-anschlusszellen.txt"
ERG="$BASIS/Test-Protokolle/anschlusstest_vom_LS"
BASP_TEST=100000                      # Bahnsperren wie im Handlauf des Anschlusstests (BIS-Laden: 000000)

# Lauf C: Ladeband mit Hauptleitadresse und Relativadresse ------------------------------------------------------------
LADEN="$TEST-Ladeadressen"            # Name des Ladebands und Teil des Namens der Sollwert-Datei
LA_STREIFEN="$LOCHSTREIFEN/im_BIS-Format/Sonstige/$LADEN.obj"
SOLL_LADEN="$BASIS/Test-Ergebnisvergleiche/$TEST-ladeadressen.txt"
BASP_LADEN=111100                     # Bahnsperren beim Laden einer .obj (Anhang B): sperrt 0000 bis 0377, die Zielzellen bleiben frei
# Text des Ladebands (eine Zeile ohne Zeilenende). Jedes Wort lautet K1 K2 Ziffern . mit K1 = 0, K2 = 0 (keine Leitadresse addiert):
#   212340.            Hauptleitadresse HLA = 2340, RA = 0
#   0012345670123.     2340 : 12345670123
#   001.               2341 : 00000000001
#   0077777777777.     2342 : 77777777777   (alle 33 Bit)
#   0.                 2343 : 00000000000   (Nullwort, rückt RA weiter)
#   0052525252525.     2344 : 52525252525
#   0025252525252.     2345 : 25252525252
#   203000.            Relativadresse RA = 3000, die nächste Zelle ist HLA + RA = 2340 + 3000 = 5340
#   0003146314631.     5340 : 03146314631
#   007.               5341 : 00000000007
#   0070000000000.     5342 : 70000000000
#   00700000.          5343 : 00000700000
#   0010101010101.     5344 : 10101010101
#   /                  Ende des Ladens
LA_TEXT='212340.0012345670123.001.0077777777777.0.0052525252525.0025252525252.203000.0003146314631.007.0070000000000.00700000.0010101010101./'
# geprüft werden die belegten Zellen und je die Zelle hinter dem Block (bleibt 0)
LA_ZELLEN="2340 2341 2342 2343 2344 2345 2346 5340 5341 5342 5343 5344 5345"

# Lauf D: .obj-Band auf 4000 mit ZR und Komma, Prüfung der fünf Zellen mit bash -----------------------------------------
OBJ="$TEST-obj_auf_4000"              # Name des Bands und Teil der Namen der Ergebnisdateien
OBJ_STREIFEN="$LOCHSTREIFEN/im_BIS-Format/Sonstige/$OBJ.obj"
BASP_OBJ=$BASP_LADEN                  # Bahnsperren wie beim Laden einer .obj (Lauf C)
OBJ_HLA=4000                          # Hauptleitadresse des Bands (oktal): 21 4000 .
# Text des Bands (eine Zeile ohne Zeilenende); jedes Wort lautet K1 K2 Ziffern . mit K1 = 0, K2 = 1 (HLA wird addiert):
#   214000.            Hauptleitadresse HLA = 4000, RA = 0
#   0117 0112345671.   Wort 1: das Leerzeichen (ZR) verwirft das angefangene Wort 0117 (K1, K2, Ziffern), danach beginnt Wort 1 neu
#   01744,56.          Wort 2 mit Komma mitten in den Ziffern (Komma wird ueberlesen)
#   01.  010.  0100.   Wörter 3 bis 5 ohne Ziffern, mit einer Null und mit zwei Nullen
#   /                  Ende des Ladens
OBJ_TEXT='214000.0117 0112345671.01744,56.01.010.0100./'
# erwartete Belegung der fünf Zellen ab OBJ_HLA, oktal, ohne den Anteil der Hauptleitadresse (K2 = 1 addiert HLA * 01000)
OBJ_SOLL=(12345671 74456 0 0 0)

GRAFIK_GRUND=(--ohne-fenster --STUMM --trommelzeit schnell --LS-LESER-TYP=FS751)


# Hilfsfunktionen -------------------------------------------------------------------------------------------------

leser_leeren() {                      # entfernt Streifen, die dieses Skript früher in die Leser gelegt hat
    rm -f "$LESER1"/*.obj "$LESER1"/*.kep "$LESER1"/*.ls "$LESER2"/*.obj "$LESER2"/*.kep "$LESER2"/*.ls
}

sw_ausgabe_holen() {                  # $1 = Standardausgabe eines GRAFIK-Laufs; gibt den Schreibwerk-Text unverändert aus
    python3 - "$1" <<'PYEND'
import ast, sys
text = ''
for zeile in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if zeile.startswith('SW-Ausgabe: '):
        text = ast.literal_eval(zeile[len('SW-Ausgabe: '):].strip())
sys.stdout.buffer.write(text.encode('utf-8'))
PYEND
}

obj_zellen_holen() {                  # $1 = Ausgabedatei; holt die Zellen OBJ_HLA bis OBJ_HLA + n (n = Zahl der Soll-Zellen) mit bash
    local i adr zeile
    : > "$1"
    for (( i = 0; i <= ${#OBJ_SOLL[@]}; i++ )); do
        adr=$(printf '%04o' $(( 8#$OBJ_HLA + i )))
        zeile=$(grep -E "^$adr:" "$TROMMEL/trommel.txt" | sed -E 's/^([0-7]{4}): *([0-7]{11}).*/\1: \2/')
        echo "${zeile:-$adr: FEHLT}" >> "$1"
    done
}

obj_zellen_pruefen() {                # $1 = Datei aus obj_zellen_holen; druckt Soll und Ist je Zelle, Rückgabe 0 = gleich, 1 = Abweichung
    local i adr ist soll n=${#OBJ_SOLL[@]} abw=0 urteil
    for (( i = 0; i <= n; i++ )); do
        adr=$(printf '%04o' $(( 8#$OBJ_HLA + i )))
        ist=$(sed -n -E "s/^$adr: ([0-7]{11})$/\1/p" "$1")
        if (( i < n )); then
            soll=$(( 8#${OBJ_SOLL[i]} + 8#$OBJ_HLA * 8#1000 ))      # Wert aus dem Band plus Hauptleitadresse (K2 = 1)
        else
            soll=0                                                   # die Zelle hinter dem Block bleibt leer
        fi
        if [ -n "$ist" ] && (( 8#$ist == soll )); then
            urteil="gleich"
        else
            urteil="ABWEICHUNG"
            abw=1
        fi
        printf '    %s:  Soll %011o  Ist %s  %s\n' "$adr" "$soll" "${ist:-fehlt}" "$urteil"
    done
    return $abw
}

grafik_lauf() {                       # $1 = Name des Laufs, $2 = Tastenfolge, $3 = Bahnsperren; Ausgaben nach $ERG/<Name>.out/.err
    ./c8205_grafik.sh "${GRAFIK_GRUND[@]}" --entwickler-tasten "$2" --BASP "$3" \
        >"$ERG/$1.out" 2>"$ERG/$1.err"
    return $?
}


# Rückfrage ---------------------------------------------------------------------------------------------------------

clear
echo
echo "Automatik:  BIS-Anschlusstest mit Lochstreifen-Eingabe (Leser 2), ohne Pult, Auswertung mit diff"
echo

if [ "$1" != "-y" ]; then
    echo
    echo "Achtung: Trommel wird gelöscht."
    echo "Fortsetzen [y/N]?"
    read -r _frage
    if [ "$_frage" != "y" ]; then
        echo "Abgebrochen."
        exit 0
    fi
fi

mkdir -p "$ERG" || exit 2
rm -f "$ERG"/*.out "$ERG"/*.err "$ERG"/*.ist "$ERG"/*.diff
mkdir -p "$LESER1" "$LESER2" || exit 2


# Leertrommel bereitstellen ------------------------------------------------------------------------------------------

if [ ! -f "$TROMMEL/Trommelvorlagen/Leertrommel.txt" ]; then
    echo "Fehler: Trommelvorlagen/Leertrommel.txt fehlt."
    exit 2
fi

cp "$TROMMEL/Trommelvorlagen/Leertrommel.txt" "$TROMMEL/trommel.txt" || exit 2
echo
echo "Trommel LEER"
head -n1 "$TROMMEL/trommel.txt"


# KEP laden ----------------------------------------------------------------------------------------------------------

echo
echo
echo "Starte Test-Interpreter -- KEP laden"
KEPTEST="$LOCHSTREIFEN"/das_KEP_im_TEST-Format/bsp_5_18_kep.test
cd "$BASIS" || exit 2
./c8205_interpreter.sh "$KEPTEST" >"$ERG/kep_laden.out" 2>&1
if [ $? -ne 0 ]; then
    echo "Fehler: KEP laden fehlgeschlagen (siehe $ERG/kep_laden.out)."
    exit 2
fi
echo
echo "Trommel KEP"
head -n1 "$TROMMEL/trommel.txt"


# BIS laden ----------------------------------------------------------------------------------------------------------

leser_leeren

QUELLE="$LOCHSTREIFEN/im_KEP-Format/BIS-Minimalprogramm/$PROGRAMM.kep"
ZIEL="$LESER1/$PROGRAMM.kep"

# fertigen Lochstreifen in Leser 1 legen, sonst neu assemblieren
cp "$QUELLE" "$ZIEL" 2>/dev/null
if [ ! -f "$ZIEL" ]; then
    # c82ass läuft nur aus Assembler/; --ABSPR schreibt <name>.kep in den mit -o genannten Ordner
    ( cd "$BASIS/Assembler" && \
      ./c82ass.sh -p Claude/BIS-Minimalprogramm -s "$PROGRAMM.asm" -o "$LESER1" --ABSPR 1>/dev/null) || {
        echo "Fehler: Assemblieren von $PROGRAMM.asm fehlgeschlagen."
        exit 2
    }
    echo "BIS neu assembliert"
    [ -f "$ZIEL" ] && cp "$ZIEL" "$QUELLE"
else
    echo "BIS-Minimalprogramm aus LOCHSTREIFEN wird verwendet."
fi

cd "$BASIS" || exit 2
if [ ! -f "$ZIEL" ]; then
    echo "Fehler: $ZIEL fehlt."
    exit 2
fi
echo "$ZIEL  vorhanden"

echo
echo
echo "Starte Grafikinterpreter ohne Pult - BIS Laden  (dauert rund 15 s)"
grafik_lauf bis_laden "H G M+ E E M- K1 R" 000000
rc=$?
grep '^Ende:' "$ERG/bis_laden.out"
if [ $rc -ne 0 ]; then
    echo "Fehler: GRAFIK-Lauf BIS laden endete mit Rückgabecode $rc (siehe $ERG/bis_laden.err)."
    exit 2
fi
echo
echo "Trommel BIS"
head -n1 "$TROMMEL/trommel.txt"

# Stand nach dem BIS-Laden sichern: Lauf C (Ladeadressen) läuft darauf, nicht auf dem Stand nach Lauf A und B
cp "$TROMMEL/trommel.txt" "$ERG/trommel_nach_BIS.txt" || exit 2

leser_leeren


# Eingabelochstreifen bereitstellen ----------------------------------------------------------------------------------

# Leser 1: BIS-Anschlusstest immer frisch assemblieren (Ausgabe direkt nach Leser 1), damit keine veraltete .obj geladen wird.
# Der Anschlusstest ist ein Baustein: --BAUSTEIN prueft, dass er keine essentielle Zelle des Minimalprogramms beschreibt.
( cd "$BASIS/Assembler" && \
  ./c82ass.sh -p Claude/BIS-Anschlusstest -s "$TEST.asm" -o "$LESER1" --BAUSTEIN 1>/dev/null) || {
    echo "Fehler: Assemblieren von $TEST.asm fehlgeschlagen."
    exit 2
}
echo
echo "$TEST neu assembliert"
if [ ! -f "$LESER1/$TEST.obj" ]; then
    echo "Fehler: $LESER1/$TEST.obj fehlt."
    exit 2
fi
ABGELEGT="$LOCHSTREIFEN/im_BIS-Format/Sonstige/$TEST.obj"
if [ -f "$ABGELEGT" ] && cmp -s "$ABGELEGT" "$LESER1/$TEST.obj"; then
    echo "Programmband stimmt mit dem abgelegten Streifen überein: $ABGELEGT"
else
    echo "Hinweis: abgelegter Streifen $ABGELEGT fehlt oder weicht vom neu assemblierten ab."
fi

# Leser 2: Kennzeichenband; fehlt er, wird er aus dem Text erzeugt (Text ohne Zeilenende, sonst käme ein WRZL dazu)
if [ ! -f "$KZ_STREIFEN" ]; then
    mkdir -p "$(dirname "$KZ_STREIFEN")" || exit 2
    printf '%s' "$KZ_TEXT" > "$ERG/kennzeichen.txt"
    python3 "$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py" \
        --ls-leser "$ERG/kennzeichen.txt" --ls-stanzer "$KZ_STREIFEN" --in-bin >/dev/null || {
        echo "Fehler: Kennzeichenband konnte nicht erzeugt werden."
        exit 2
    }
    echo "Kennzeichenband neu erzeugt: $KZ_STREIFEN"
fi


# Lauf A: Anschlusstest laden ---------------------------------------------------------------------------------------

echo
echo
echo "Lauf A - Anschlußtest laden: Programmband in Leser 1, Tasten H G K1 R  (dauert rund 15 s)"
echo "  Das BIS lädt den Baustein; fill_anschl belegt die Anschlusszellen und schreibt: Kennzeichen 3 .. 9 oder + B D eintippen"
echo "  Dann ist das Lochstreifenende erreicht, der Automat wartet auf eine Eingabe, nach 15 s schaltet GRAFIK das Netz aus."
grafik_lauf lauf_A "H G K1 R" "$BASP_TEST"
rc=$?
grep '^Ende:' "$ERG/lauf_A.out"
if [ $rc -ne 0 ]; then
    echo "Fehler: GRAFIK-Lauf A endete mit Rückgabecode $rc (siehe $ERG/lauf_A.err)."
    exit 2
fi
sw_ausgabe_holen "$ERG/lauf_A.out" > "$ERG/sw_A.ist"

# Anschlusszellen nach dem Laden sichern (Lauf B ändert sie nicht, aber so steht der Zustand nach dem Laden fest)
grep -E '^(0203|0204|0205|0206|0207|0210|0211|0220|0222|0224):' "$TROMMEL/trommel.txt" \
    | sed -E 's/^([0-7]{4}): *([0-7]{11}).*/\1: \2/' > "$ERG/anschlusszellen.ist"

rm -f "$LESER1"/*.obj "$LESER1"/*.kep


# Lauf B: Kennzeichen von Leser 2 lesen -----------------------------------------------------------------------------

cp "$KZ_STREIFEN" "$LESER2/kennzeichen_alle.ls" || exit 2

echo
echo
echo "Lauf B - Kennzeichen K1 vom Lochstreifen: Kennzeichenband in Leser 2, Tasten H G K2 R  (dauert rund 15 s)"
echo "  Gelesen werden 3 4 5 6 7 8 9 + B D und das Ende /; jede Anschlusszelle druckt ihr Kennzeichen auf das Schreibwerk."
grafik_lauf lauf_B "H G K2 R" "$BASP_TEST"
rc=$?
grep '^Ende:' "$ERG/lauf_B.out"
if [ $rc -ne 0 ]; then
    echo "Fehler: GRAFIK-Lauf B endete mit Rückgabecode $rc (siehe $ERG/lauf_B.err)."
    exit 2
fi
sw_ausgabe_holen "$ERG/lauf_B.out" > "$ERG/sw_B.ist"
grep 'Leser 2:' "$ERG/lauf_B.err" && echo "Warnung: das Kennzeichenband wurde nicht bis zum Ende gelesen."

rm -f "$LESER1"/*.ls "$LESER2"/*.ls


# Lauf C: Ladeband mit Hauptleitadresse 2340 und Relativadresse 3000 --------------------------------------------------

# Nach Lauf A und B stehen auf 2340 bis 2344 Werte des Anschlusstests (sein Band reicht von 2000 bis 2334): Lauf C läuft deshalb
# auf dem gesicherten Stand nach dem BIS-Laden, dort sind 2340 bis 2346 und 5340 bis 5345 leer
cp "$ERG/trommel_nach_BIS.txt" "$TROMMEL/trommel.txt" || exit 2

# Ladeband aus dem Text LA_TEXT erzeugen (Text ohne Zeilenende, sonst käme ein WRZL dazu); fehlt das abgelegte Band, wird es angelegt
printf '%s' "$LA_TEXT" > "$ERG/ladeadressen.txt"
rm -f "$ERG/ladeadressen_neu.obj"
python3 "$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py" \
    --ls-leser "$ERG/ladeadressen.txt" --ls-stanzer "$ERG/ladeadressen_neu.obj" --in-bin >/dev/null || {
    echo "Fehler: Ladeband konnte nicht aus dem Text erzeugt werden."
    exit 2
}
if [ ! -f "$LA_STREIFEN" ]; then
    mkdir -p "$(dirname "$LA_STREIFEN")" || exit 2
    cp "$ERG/ladeadressen_neu.obj" "$LA_STREIFEN" || exit 2
    echo
    echo "Ladeband neu erzeugt: $LA_STREIFEN"
elif cmp -s "$LA_STREIFEN" "$ERG/ladeadressen_neu.obj"; then
    echo
    echo "Ladeband stimmt mit dem Text LA_TEXT überein: $LA_STREIFEN"
else
    echo
    echo "Hinweis: das abgelegte Ladeband weicht vom Text LA_TEXT im Skript ab; gelesen wird das abgelegte Band: $LA_STREIFEN"
fi

leser_leeren
cp "$LA_STREIFEN" "$LESER1/$LADEN.obj" || exit 2

echo
echo
echo "Lauf C - Ladeadressen: Ladeband in Leser 1, Tasten H G K1 R, Bahnsperren $BASP_LADEN  (dauert rund 15 s)"
echo "  212340. sechs Wörter 203000. fünf Wörter /  -- erwartet: 2340 bis 2345 und (2340 + 3000 =) 5340 bis 5344"
grafik_lauf lauf_C "H G K1 R" "$BASP_LADEN"
rc=$?
grep '^Ende:' "$ERG/lauf_C.out"
if [ $rc -ne 0 ]; then
    echo "Fehler: GRAFIK-Lauf C endete mit Rückgabecode $rc (siehe $ERG/lauf_C.err)."
    exit 2
fi
sw_ausgabe_holen "$ERG/lauf_C.out" > "$ERG/sw_C.ist"
grep 'Leser 1:' "$ERG/lauf_C.err" && echo "Warnung: das Ladeband wurde nicht bis zum Ende gelesen."

rm -f "$LESER1"/*.obj "$LESER2"/*.obj

# Die belegten Zellen (und je die Zelle dahinter) mit bash-Befehlen aus der Trommeldatei holen: "aaaa: 11 Oktalziffern"
grep -E "^(${LA_ZELLEN// /|}):" "$TROMMEL/trommel.txt" \
    | sed -E 's/^([0-7]{4}): *([0-7]{11}).*/\1: \2/' > "$ERG/ladeadressen.ist"


# Lauf D: .obj-Band auf 4000 mit ZR und Komma ------------------------------------------------------------------------

# wie Lauf C auf dem gesicherten Stand nach dem BIS-Laden (4000 bis 4005 sind dort leer)
cp "$ERG/trommel_nach_BIS.txt" "$TROMMEL/trommel.txt" || exit 2

# Band aus dem Text OBJ_TEXT erzeugen (Text ohne Zeilenende, sonst käme ein WRZL dazu); fehlt das abgelegte Band, wird es angelegt
printf '%s' "$OBJ_TEXT" > "$ERG/obj_auf_4000.txt"
rm -f "$ERG/obj_auf_4000_neu.obj"
python3 "$BASIS/Hilfsprogramme/c8205_lochstreifen_umwandlung.py" \
    --ls-leser "$ERG/obj_auf_4000.txt" --ls-stanzer "$ERG/obj_auf_4000_neu.obj" --in-bin >/dev/null || {
    echo "Fehler: Band für Lauf D konnte nicht aus dem Text erzeugt werden."
    exit 2
}
if [ ! -f "$OBJ_STREIFEN" ]; then
    mkdir -p "$(dirname "$OBJ_STREIFEN")" || exit 2
    cp "$ERG/obj_auf_4000_neu.obj" "$OBJ_STREIFEN" || exit 2
    echo
    echo "Band für Lauf D neu erzeugt: $OBJ_STREIFEN"
elif cmp -s "$OBJ_STREIFEN" "$ERG/obj_auf_4000_neu.obj"; then
    echo
    echo "Band für Lauf D stimmt mit dem Text OBJ_TEXT überein: $OBJ_STREIFEN"
else
    echo
    echo "Hinweis: das abgelegte Band für Lauf D weicht vom Text OBJ_TEXT im Skript ab; gelesen wird das abgelegte Band: $OBJ_STREIFEN"
fi

leser_leeren
cp "$OBJ_STREIFEN" "$LESER1/$OBJ.obj" || exit 2

echo
echo
echo "Lauf D - .obj-Band auf $OBJ_HLA: Band in Leser 1, Tasten H G K1 R, Bahnsperren $BASP_OBJ  (dauert rund 15 s)"
echo "  $OBJ_TEXT"
echo "  -- erwartet: ${OBJ_SOLL[*]} auf $OBJ_HLA bis $(printf '%04o' $(( 8#$OBJ_HLA + ${#OBJ_SOLL[@]} - 1 ))) (je plus HLA * 01000, K2 = 1)"
grafik_lauf lauf_D "H G K1 R" "$BASP_OBJ"
rc=$?
grep '^Ende:' "$ERG/lauf_D.out"
if [ $rc -ne 0 ]; then
    echo "Fehler: GRAFIK-Lauf D endete mit Rückgabecode $rc (siehe $ERG/lauf_D.err)."
    exit 2
fi
sw_ausgabe_holen "$ERG/lauf_D.out" > "$ERG/sw_D.ist"
grep 'Leser 1:' "$ERG/lauf_D.err" && echo "Warnung: das Band für Lauf D wurde nicht bis zum Ende gelesen."

rm -f "$LESER1"/*.obj "$LESER2"/*.obj

# Die Zellen mit bash-Befehlen aus der Trommeldatei holen: "aaaa: 11 Oktalziffern"
obj_zellen_holen "$ERG/obj_auf_4000.ist"


# Auswertung mit diff ------------------------------------------------------------------------------------------------

cat "$ERG/sw_A.ist" "$ERG/sw_B.ist" > "$ERG/sw-ausgabe.ist"

echo
echo
echo "Schreibwerk-Ausgabe (Lauf A und B):"
cat "$ERG/sw-ausgabe.ist"

echo
echo "Auswertung mit diff"
fehler=0

if diff -u "$SOLL_SW" "$ERG/sw-ausgabe.ist" > "$ERG/sw-ausgabe.diff"; then
    echo "  Schreibwerk-Ausgabe:   in Ordnung (gleich $SOLL_SW)"
else
    echo "  Schreibwerk-Ausgabe:   ABWEICHUNG"
    cat "$ERG/sw-ausgabe.diff"
    fehler=1
fi

if diff -u "$SOLL_ZELLEN" "$ERG/anschlusszellen.ist" > "$ERG/anschlusszellen.diff"; then
    echo "  Anschlusszellen:       in Ordnung (gleich $SOLL_ZELLEN)"
else
    echo "  Anschlusszellen:       ABWEICHUNG"
    cat "$ERG/anschlusszellen.diff"
    fehler=1
fi

if diff -u "$SOLL_LADEN" "$ERG/ladeadressen.ist" > "$ERG/ladeadressen.diff"; then
    echo "  Ladeadressen:          in Ordnung (gleich $SOLL_LADEN)"
else
    echo "  Ladeadressen:          ABWEICHUNG"
    cat "$ERG/ladeadressen.diff"
    fehler=1
fi

echo "  .obj-Band auf $OBJ_HLA (Lauf D, Prüfung mit bash):"
obj_zellen_pruefen "$ERG/obj_auf_4000.ist" | tee "$ERG/obj_auf_4000.pruefung"
if grep -q 'ABWEICHUNG' "$ERG/obj_auf_4000.pruefung"; then
    echo "  .obj-Band auf $OBJ_HLA:     ABWEICHUNG"
    fehler=1
else
    echo "  .obj-Band auf $OBJ_HLA:     in Ordnung"
fi

echo
if [ $fehler -eq 0 ]; then
    echo "BIS-Anschlusstest vom Lochstreifen: Test wahr"
else
    echo "BIS-Anschlusstest vom Lochstreifen: Test FALSCH (Ist-Dateien und diff in $ERG)"
fi

# Bahnsperren wie am Ende von anschlusszellentest-BIS.sh zurückstellen
./Hilfsprogramme/c8205_basp_setzen.py --BASP=111100 >/dev/null

exit $fehler
