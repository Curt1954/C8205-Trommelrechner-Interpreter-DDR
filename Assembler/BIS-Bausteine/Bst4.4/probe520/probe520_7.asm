; probe520_7.asm - Probe GX-Befehl 520 mit Ziffer d = 7: Rest R = 7 * 2000 + 123, Potenz p = 2000 (erzeugt von gen/probe520_gen.py, nicht von Hand aendern)
                start                    ; Zaehlung beginnt bei 0000
                000     anf              ; Zelle 0000: Sprung zum Anfang
                equ     0100             ; Markenzellen m0 bis m9 (Blatt d speichert den AC nach dem 520)
m0:             dw      0                ; Marke Blatt 0
m1:             dw      0                ; Marke Blatt 1
m2:             dw      0                ; Marke Blatt 2
m3:             dw      0                ; Marke Blatt 3
m4:             dw      0                ; Marke Blatt 4
m5:             dw      0                ; Marke Blatt 5
m6:             dw      0                ; Marke Blatt 6
m7:             dw      0                ; Marke Blatt 7
m8:             dw      0                ; Marke Blatt 8
m9:             dw      0                ; Marke Blatt 9
rest:           dw      033453             ; Rest R = 14123 dezimal
erg:            dw      0                ; Ergebnis: wiederhergestellter Rest (r0)
zwp:            dw      07640             ; 2 * p = 4000 dezimal
                equ     0020             ; Anfang des Programms (Sektor 020)
anf:            211     rest             ; AC := R
                000     stufe            ; Sprung zur Stufe in Spur T
fin:            240     erg              ; Rest nach der Wiederherstellung sichern
                020     0                ; Halt
                equ     0400             ; Potenzspur P: alle 32 Zellen = p
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                dw      03720             ; Potenz p = 2000 dezimal
                equ     0603             ; Stufe: 520 in b (Sektor 3 von T)
stufe:          520     0400             ; GX-Subtraktion ab Zelle a (Sektor S0 = 0 der Potenzspur): d + 2 Zellen
                dw      0                ; b + 1 wird uebersprungen
                210     zwp              ; b + 2: AC := AC + 2p (Rest wiederherstellen)
                000     fin              ; b + 3: Sprung
                equ     0607             ; Blatt 0 auf Sektor 7 (S0 + 13 * (d + 3) mod 32)
                240     m0              ; Blatt 0: AC speichern (Marke)
                equ     0624             ; Blatt 1 auf Sektor 20 (S0 + 13 * (d + 3) mod 32)
                240     m1              ; Blatt 1: AC speichern (Marke)
                equ     0601             ; Blatt 2 auf Sektor 1 (S0 + 13 * (d + 3) mod 32)
                240     m2              ; Blatt 2: AC speichern (Marke)
                equ     0616             ; Blatt 3 auf Sektor 14 (S0 + 13 * (d + 3) mod 32)
                240     m3              ; Blatt 3: AC speichern (Marke)
                equ     0633             ; Blatt 4 auf Sektor 27 (S0 + 13 * (d + 3) mod 32)
                240     m4              ; Blatt 4: AC speichern (Marke)
                equ     0610             ; Blatt 5 auf Sektor 8 (S0 + 13 * (d + 3) mod 32)
                240     m5              ; Blatt 5: AC speichern (Marke)
                equ     0625             ; Blatt 6 auf Sektor 21 (S0 + 13 * (d + 3) mod 32)
                240     m6              ; Blatt 6: AC speichern (Marke)
                equ     0602             ; Blatt 7 auf Sektor 2 (S0 + 13 * (d + 3) mod 32)
                240     m7              ; Blatt 7: AC speichern (Marke)
                equ     0617             ; Blatt 8 auf Sektor 15 (S0 + 13 * (d + 3) mod 32)
                240     m8              ; Blatt 8: AC speichern (Marke)
                equ     0634             ; Blatt 9 auf Sektor 28 (S0 + 13 * (d + 3) mod 32)
                240     m9              ; Blatt 9: AC speichern (Marke)
ende:           end

; Sollwerte von Hand hergeleitet: Marke m7 = R - (d + 2) * p = 14123 - 18000 = -3877 (33 Bit Zweierkomplement); erg = r0 = 123; alle anderen Marken 0; Halt auf 0023, also BZ = 0024.
;#PRUEFE-START
; BZ=0024 AC=00000000173 US=1
; 0107: 77777770333   # m7
; 0113: 00000000173   # erg
; 0100: 00000000000   # m0 bleibt 0
; 0101: 00000000000   # m1 bleibt 0
; 0102: 00000000000   # m2 bleibt 0
; 0103: 00000000000   # m3 bleibt 0
; 0104: 00000000000   # m4 bleibt 0
; 0105: 00000000000   # m5 bleibt 0
; 0106: 00000000000   # m6 bleibt 0
; 0110: 00000000000   # m8 bleibt 0
; 0111: 00000000000   # m9 bleibt 0
;#PRUEFE-ENDE
