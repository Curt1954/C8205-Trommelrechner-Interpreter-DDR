;#VERSCHIEBEGRENZE=07520
; verschiebegrenze_literal.asm - Pragma ;#VERSCHIEBEGRENZE=07520 gilt auch fuer die Literalverlegung (Assemblerdokumentation 3.3.16 und 5.1, ab c82ass 1.04-018)
; Block A (RELOC-EQU FILL, equ40, 1 Zelle) liegt bei 07500; seine Luecke 07501 bis 07537 endet an der Grenze 07520: nur 07501 bis 07517 (15 Zellen) nehmen Literale.
; Das 16. Literal bleibt hinter end. Die Zelle 07520 bleibt leer (ohne Grenze laege dort das 16. Literal).
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
erg:            dw      0                ; Zelle 0001: Ergebnis
haupt:          211     #1               ; Zelle 0002: AC := 1 (Literal)
                210     #2              ; Zelle 0003: AC := AC + 2 (Literal)
                210     #3              ; Zelle 0004: AC := AC + 3 (Literal)
                210     #4              ; Zelle 0005: AC := AC + 4 (Literal)
                210     #5              ; Zelle 0006: AC := AC + 5 (Literal)
                210     #6              ; Zelle 0007: AC := AC + 6 (Literal)
                210     #7              ; Zelle 0010: AC := AC + 7 (Literal)
                210     #8              ; Zelle 0011: AC := AC + 8 (Literal)
                210     #9              ; Zelle 0012: AC := AC + 9 (Literal)
                210     #10             ; Zelle 0013: AC := AC + 10 (Literal)
                210     #11             ; Zelle 0014: AC := AC + 11 (Literal)
                210     #12             ; Zelle 0015: AC := AC + 12 (Literal)
                210     #13             ; Zelle 0016: AC := AC + 13 (Literal)
                210     #14             ; Zelle 0017: AC := AC + 14 (Literal)
                210     #15             ; Zelle 0020: AC := AC + 15 (Literal)
                210     #16             ; Zelle 0021: AC := AC + 16 (Literal)
                240     erg              ; Zelle 0022: (erg) := AC
                020     0                ; Zelle 0023: Halt
                begin   RELOC-EQU FILL   ; Block A: Gruppe 2, 1 Zelle
blkA:           equ40   *                ; Ausrichtung auf 040
a1:             dw      0                ; einzige Zelle von Block A
                bend                     ; Ende Block A
ende:           end

; Sollwerte von Hand hergeleitet: Summe 1 bis 16 = 136 dezimal = 0210 oktal. Halt auf 0023, BZ = 0024. Block A bei 07500; Literale 1 bis 15 in 07501 bis 07517;
; 07520 bleibt leer (Grenze); das 16. Literal liegt hinter end auf 0024.
;#PRUEFE-START
; BZ=0024 AC=00000000210 US=1
; 0001: 00000000210   # erg
; 7501: 00000000001   # Literal 1 in der Luecke von A
; 7517: 00000000017   # Literal 15, letzte Zelle unter der Grenze
; 7520: 00000000000   # Grenze: bleibt leer
; 0024: 00000000020   # Literal 16 hinter end
;#PRUEFE-ENDE
