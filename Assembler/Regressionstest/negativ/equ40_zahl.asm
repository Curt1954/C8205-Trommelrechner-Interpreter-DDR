; equ40_zahl.asm - Test: equ100, equ40 und equ10 mit Wertausdruck als Operand (c82ass ab 1.04-015, Doku 3.3.12a bis 3.3.12c): der Wert wird aufgerundet
                start                ; Zaehlung beginnt bei 0000
                dw      1            ; Zelle 0000
l1:             equ100  0150         ; 0150 -> 0200
                dw      2            ; Zelle 0200
l2:             equ40   0245         ; 0245 -> 0300
                dw      3            ; Zelle 0300
l3:             equ10   0301         ; 0301 -> 0310
                dw      4            ; Zelle 0310
l4:             equ40   0400         ; schon ausgerichtet, bleibt 0400
                da      l1           ; Zelle 0400: Adresse der Marke l1 (0200)
                end
