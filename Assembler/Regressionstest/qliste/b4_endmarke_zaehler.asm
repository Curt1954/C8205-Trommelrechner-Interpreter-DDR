; b4_endmarke_zaehler.asm - Probe zu --QLISTE, Befund B4: Marke auf der end-Zeile = Zaehlerstand bei end, nicht die hoechste Adresse
; Hier springt der Zaehler zurueck: ende = 0011, die hoechste belegte Adresse ist 0100.
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
                equ     0100             ; Zaehler vor auf 0100
wert:           dw      017              ; Zelle 0100: Konstante
                equ     010              ; Zaehler zurueck auf 0010
haupt:          211     ende             ; Zelle 0010: AC := (ende)
ende:           end                      ; Zaehlerstand 0011
