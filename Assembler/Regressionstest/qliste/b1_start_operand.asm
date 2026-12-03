; b1_start_operand.asm - Probe zu --QLISTE, Befund B1/B3: start mit Operand (Leitbefehl 21 0000 0100)
; Die .qlst muss 'start 0100' behalten und darf den Leitbefehl nicht als Marke ohne Zelle lesen (kein zusaetzliches equ).
                start   0100             ; Startadresse 0100, die Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017              ; Zelle 0001: Konstante
erg:            dw      0                ; Zelle 0002: Ergebnis
                equ     0100             ; Zaehler auf 0100
haupt:          211     wert             ; Zelle 0100: AC := (wert)
                240     erg              ; Zelle 0101: (erg) := AC
                020     0                ; Zelle 0102: Halt
ende:           end
