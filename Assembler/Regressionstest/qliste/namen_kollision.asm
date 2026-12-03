; namen_kollision.asm - Probe zu --QLISTE (Pruefung bc): eine Marke JMP neben dem Operationsnamen .JMP (getrennte Namensraeume)
                start                    ; Zaehlung beginnt bei 0000
JMP:            .JMP    weiter           ; Zelle 0000: Marke JMP, Operationsname .JMP (Code 000)
wert:           dw      017              ; Zelle 0001: Konstante
erg:            dw      0                ; Zelle 0002: Ergebnis
zeig:           da      JMP              ; Zelle 0003: Adresse der Marke JMP
weiter:         .LD     wert             ; Zelle 0004: AC := (wert)
                .STO    erg              ; Zelle 0005: (erg) := AC
                .STOP   0                ; Zelle 0006: Halt
ende:           end
