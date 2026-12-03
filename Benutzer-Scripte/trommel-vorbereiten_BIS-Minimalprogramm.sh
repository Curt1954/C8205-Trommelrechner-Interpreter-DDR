#!/usr/bin/env bash
# Trommel leeren, KEP laden, BIS-Minimalprogramm laden, Grafikinterpreter starten.
# Pfade kommen aus pfade.include (BASIS, TROMMEL, LESER1, LOCHSTREIFEN).

# pfade.include liegt neben diesem Skript (Benutzer-Scripte/), ersatzweise eine Ebene darüber.
# Sie setzt BASIS, TROMMEL, LESER1, LOCHSTREIFEN.
SKRIPTDIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ -f "$SKRIPTDIR/pfade.include" ]; then
    . "$SKRIPTDIR/pfade.include"
elif [ -f "$SKRIPTDIR/../pfade.include" ]; then
    . "$SKRIPTDIR/../pfade.include"
else
    echo "Fehler: pfade.include nicht gefunden (gesucht in $SKRIPTDIR und darüber)."
    exit 1
fi

# Name des Programms (Quelle: Lochstreifen/im_KEP-Format/BIS-Minimalprogramm/<name>.kep)
PROGRAMM=BIS-Minimalprogramm
QUELLE="$LOCHSTREIFEN/im_KEP-Format/BIS-Minimalprogramm/$PROGRAMM.kep"
ZIEL="$LESER1/$PROGRAMM.kep"


echo
echo "Automatik:  BIS mittels KEP laden"
echo

echo
echo "Achtung: Trommel wird gelöscht."
echo "Fortsetzen [y/N]?"
read -r _frage

if [ "$_frage" != "y" ]; then
    echo "Abgebrochen."
    exit 0
fi

rm  "$LESER1"/*.obj  "$LESER1"/*.kep 

# Leertrommel bereitstellen
if [ ! -f "$TROMMEL/Trommelvorlagen/Leertrommel.txt" ]; then
    echo "Fehler: Trommelvorlagen/Leertrommel.txt fehlt."
    exit 1
fi

cp "$TROMMEL/Trommelvorlagen/Leertrommel.txt" "$TROMMEL/trommel.txt" || exit 1
echo
echo "Trommel LEER"
head -n1 "$TROMMEL/trommel.txt"


# KEP Laden
KEPTEST="$LOCHSTREIFEN/das_KEP_im_TEST-Format/bsp_5_18_kep.test"
cd "$BASIS" || exit 1
./c8205_interpreter.sh "$KEPTEST"
echo
echo "Trommel KEP"
head -n1 "$TROMMEL/trommel.txt"


# BIS Laden: fertigen Lochstreifen in Leser 1 legen, sonst neu assemblieren
cp "$QUELLE" "$ZIEL" 2>/dev/null
if [ ! -f "$ZIEL" ]; then
    # c82ass läuft nur aus Assembler/; --ABSPR schreibt <name>.kep in den mit -o genannten Ordner
    ( cd "$BASIS/Assembler" && \
      ./c82ass.sh -p Claude/BIS-Minimalprogramm -s "$PROGRAMM.asm" -o "$LESER1" --ABSPR ) || {
        echo "Fehler: Assemblieren von $PROGRAMM.asm fehlgeschlagen."
        exit 1
    }
    echo "BIS neu assembliert"
    if [ -f "$ZIEL" ]; then
        cp "$ZIEL" "$QUELLE"
    fi
fi

if [ ! -f "$ZIEL" ]; then
    echo "Fehler: $ZIEL fehlt."
    exit 1
fi
echo "$ZIEL  vorhanden"
##"$BASIS"/Hilfsprogramme/c8205_lochstreifen_anzeige.py --text --LS-LESER "$LESER1" | cut -c1-100 | head -n 10


echo "Starte Grafikinterpreter"
echo "./c8205_grafik.sh --ohne-fenster --STUMM --entwickler-tasten \"H G M+ E E M- K1 R\" --trommelzeit schnell --LS-LESER-TYP=FS751"
echo
echo "Nach 15 s wird der Grafik-Interpreter automatisch beendet"
echo
# Grafikprogramm starten
./c8205_grafik.sh \
    --ohne-fenster \
    --STUMM \
    --entwickler-tasten "H G M+ E E M- K1 R" \
    --trommelzeit schnell \
    --LS-LESER-TYP=FS751 \
    --BASP 000000
rc=$?

./Hilfsprogramme/c8205_basp_setzen.py --BASP=111100

echo
echo "Trommel BIS"
head -n1 "$TROMMEL/trommel.txt"
exit $rc
