; b2_leitadresse.asm - Probe zu --QLISTE, Befund B2: Pragma LEITADRESSE (3.3.21) muss in der .qlst stehen
;#; LEITADRESSE 03
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017              ; Zelle 0001: Konstante
erg:            dw      0                ; Zelle 0002: Ergebnis
haupt:          211     wert             ; Zelle 0003: AC := (wert)
                240     erg              ; Zelle 0004: (erg) := AC
                020     0                ; Zelle 0005: Halt
ende:           end
