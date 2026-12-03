; equ100_block_zahl_all.asm - Test: equ100 mit Wertausdruck als erste Anweisung eines Blocks mit RELOC-ALL (c82ass ab 1.04-017, Doku 3.3.12a): der Block wird immer verschoben, der Wert entfaellt, die Ausrichtung auf 100 bleibt
                start                ; Zaehlung beginnt bei 0000
                dw      1            ; Zelle 0000
                begin   RELOC-ALL
blk:            equ100  0500         ; Wert entfaellt: Block wird nach 07500 verschoben (ausgerichtet auf 100)
                dw      2            ; Zelle 07500 im Block
                bend
                dw      3            ; Zelle 0001
                end
