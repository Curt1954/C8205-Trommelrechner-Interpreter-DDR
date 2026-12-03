; equ_block_zahl.asm - Test: equ40 mit Wertausdruck als erste Anweisung eines Blocks mit RELOC-EQU (c82ass ab 1.04-015, Doku 3.3.12b): der Block bleibt an seiner Stelle, der Zaehler wird auf den aufgerundeten Wert gesetzt
                start                ; Zaehlung beginnt bei 0000
                dw      1            ; Zelle 0000
                begin   RELOC-EQU
                equ40   0500         ; Wert: kein Verschieben, Zaehler auf 0500
                dw      2            ; Zelle 0500 im Block
                bend
                dw      3            ; Zelle 0501
                end
