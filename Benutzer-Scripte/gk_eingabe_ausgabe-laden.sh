#!/usr/bin/env bash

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

echo
echo "Automatik:  gk_eingabe_ausgabe laden"
echo

cd "$BASIS" || exit 1

QUELLE="$LOCHSTREIFEN/im_BIS-Format/Sonstige/gk_ausgabe.obj"
ZIEL="$LESER1/gk_ausgabe.obj"

# Alte Bänder aus Leser 1 entfernen, damit nur dieses Band gelesen wird
rm -f "$LESER1"/*.obj "$LESER1"/*.kep

if [ ! -f "$QUELLE" ]; then
    echo "Fehler: $QUELLE fehlt."
    exit 1
fi
cp "$QUELLE" "$ZIEL" || exit 1
if [ ! -f "$ZIEL" ]; then
    echo "Fehler: $ZIEL fehlt."
    exit 1
fi
echo "$ZIEL  vorhanden"
echo
echo "Starte Grafikinterpreter"
echo "./c8205_grafik.sh  --trommelzeit echt --LS-LESER-TYP=FS751"
echo H G K0 SW R 212000. K1
echo "Am Streifenanfang liegen die Unterprogramme, UP ab 2000, Hauptprogramm ab 4000 (relativ 02000)"
echo "Nach dem Einlesen des Streifens mit: K0 104000000. K2"
echo "Eingabe von:   56,789.  Es wird eine Zahl in Gleitkommadarstellung ausgeschrieben und Stopp."
echo "Weiter mt ENTER"
read _weiter

# Grafikprogramm starten
./c8205_grafik.sh \
    --trommelzeit echt \
    --BASP=111100 \
    --LS-LESER-TYP=FS751
exit $?
