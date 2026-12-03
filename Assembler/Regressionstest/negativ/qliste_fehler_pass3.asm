; qliste_fehler_pass3.asm - Negativtest zu --QLISTE (Befund B7): ein Fehler in Pass 3 (undefiniertes Symbol) darf keine .qlst hinterlassen
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017              ; Zelle 0001: Konstante
haupt:          211     wert             ; Zelle 0002: AC := (wert)
                240     nirgends         ; Zelle 0003: Symbol 'nirgends' ist nicht definiert
                020     0                ; Zelle 0004: Halt
ende:           end
