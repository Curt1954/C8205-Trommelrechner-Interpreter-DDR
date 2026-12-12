; probe616.asm - Probe: 616 ueber eine Nullspur dreht den AC zyklisch links um die Zahl der Zellen ab dem Operanden bis zum Spurende (Stand 06.12.2026)
                start
                000     anf
                equ     0020
anf:            211     w1               ; AC := V * 2^25 mit V = 9
                616     z17              ; 17 mal links drehen: soll 9 * 2^9 = 011000
                240     e1               ; Ergebnis 1
                211     w2               ; AC := N * 2^21 mit N = 6
                616     z21              ; 21 mal links drehen: soll 6 * 2^9 = 03000
                240     e2               ; Ergebnis 2
                211     w3               ; AC := 1
                616     z4               ; 4 mal links drehen: soll 020
                240     e3               ; Ergebnis 3
                020     0
w1:             dw      02200000000
w2:             dw      060000000
w3:             dw      01
e1:             dw      0
e2:             dw      0
e3:             dw      0
                equ     0400
                dw      0
                dw      0
                dw      0
z17:            dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
z4:             dw      0
                dw      0
                dw      0
z21:            dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
                dw      0
ende:           end
;#PRUEFE-START
; US=1
; 0035: 00000011000   # e1 = 9 * 2^9 (V = 9 um 17 Stellen gedreht)
; 0036: 00000006000   # e2 = 6 * 2^9 (N = 6 um 21 Stellen gedreht)
; 0037: 00000000020   # e3 = 1 um 4 Stellen gedreht
;#PRUEFE-ENDE
