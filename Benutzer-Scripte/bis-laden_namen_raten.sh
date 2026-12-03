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
echo "namen_raten  mittels BIS laden"
echo

cd "$BASIS" || exit 1

QUELLE="$LOCHSTREIFEN/im_BIS-Format/Spiele/namen_raten.obj"
ZIEL="$LESER1/namen_raten.obj"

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

clear
echo
echo "Das ist der manuelle Startvorgang:"
echo
echo "Starte Grafikinterpreter"
echo "./c8205_grafik.sh  --trommelzeit echt --LS-LESER-TYP=FS751 --BASP 111100"
echo
echo "Der Lochstreifen wird mit H G K0 R 212000. K1 auf 02000. geladen," 
echo
echo "Danach Start mit H G K0 SW R 102000000. "
echo
echo "ENTER für Weiter"
read _weiter

clear
echo
echo
echo     '********************************************************'
echo     '***                                                  ***'
echo     '***  Warte ein 20 Sekunden, dann wird der Loch-      ***'
echo     '***  streifen gelesen. Das Programm wird             ***'
echo     '***  automatisch durchgestartet.                     ***'
echo     '***                                                  ***'
echo     '***  Beende mit Klick auf den Netzschalter           ***'
echo     '***                                                  ***'
echo     '********************************************************'
echo

# Grafikprogramm starten
./c8205_grafik.sh \
    --trommelzeit echt \
    --LS-LESER-TYP=FS751 \
    --BASP 111100 \
    --WIEDERGABE "$SKRIPTDIR"/bis-laden_namen_raten.txt --DEBUGLOG /dev/null
#    --AUFZEICHNUNG /tmp/spur.txt
#    --WIEDERGABE /tmp/spur.txt --DEBUGLOG /dev/null
exit $?

