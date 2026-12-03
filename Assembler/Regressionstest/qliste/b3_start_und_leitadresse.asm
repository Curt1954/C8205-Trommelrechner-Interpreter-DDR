; b3_start_und_leitadresse.asm - Probe zu --QLISTE, Befund B3: start mit Operand UND Pragma LEITADRESSE (nur dann steht der Leitbefehl im Listing)
;#; LEITADRESSE 03
                start   0100             ; Startadresse 0100
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017              ; Zelle 0001: Konstante
erg:            dw      0                ; Zelle 0002: Ergebnis
                equ     0100             ; Zaehler auf 0100
haupt:          211     wert             ; Zelle 0100: AC := (wert)
                240     erg              ; Zelle 0101: (erg) := AC
                020     0                ; Zelle 0102: Halt
ende:           end
