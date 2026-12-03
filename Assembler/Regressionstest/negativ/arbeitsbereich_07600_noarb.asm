; Schalter -WARN=NOARB: dieselben Zeilen wie arbeitsbereich_07600, aber keine Warnung (Ausgabe unveraendert)
        start
anfang: 211     w1              ; laden
        240     w2              ; speichern
        020     0               ; halt
w1:     dw      5               ; Datenwort unterhalb 07600: keine Warnung
        equ     07576           ; Zaehler auf 07576
w2:     dw      0               ; 07576: keine Warnung
w3:     dw      0               ; 07577: keine Warnung
w4:     dw      0               ; 07600: Warnung
        db      2               ; reserviert nur, keine Warnung
w5:     dw      0               ; 07603: Warnung
        dbn     3               ; 07604 bis 07606: Warnung
x1:     abs     07700           ; absolut, belegt nichts: keine Warnung
        end
