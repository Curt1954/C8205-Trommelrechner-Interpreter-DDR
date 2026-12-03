; verschiebegrenze_zu_klein.asm - Test: Pragma VERSCHIEBEGRENZE unter 0100 (c82ass ab 1.04-018, Doku 3.3.16)
;#VERSCHIEBEGRENZE=077
                start                ; Zaehlung beginnt bei 0000
                dw      1            ; Zelle 0000
                end
