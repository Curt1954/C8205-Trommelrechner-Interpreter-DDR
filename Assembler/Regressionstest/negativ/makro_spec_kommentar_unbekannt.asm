; $SPEC bei benannten Parametern ist erlaubt; ein unbekanntes $name im Kommentar bleibt ein Fehler (Doku 4.26)
KOPIE:  MACRO   quelle ziel
        $SPEC   TYP=Aufruf CLASS=TRANSPORT
        ; Kopie von $quelle nach $unbekannt
        211     $quelle
        240     $ziel
        MEND
        start
        KOPIE   a b
a:      dw      1
b:      dw      0
        end
