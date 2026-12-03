;#VERSCHIEBEGRENZE=07540
; Warnung Arbeitsbereich mit Verschiebegrenze 07540 (ab 1.04-023): die Warnung beginnt an der Verschiebegrenze statt bei 07600
        start
        equ     07536           ; Zaehler auf 07536
w1:     dw      1               ; 07536: keine Warnung
w2:     dw      2               ; 07537: keine Warnung
w3:     dw      3               ; 07540: Warnung (Verschiebegrenze)
        equ     07575           ; Zaehler auf 07575
a1:     dbn     4               ; 07575 bis 07600: Warnung fuer 07575 bis 07600
        end
