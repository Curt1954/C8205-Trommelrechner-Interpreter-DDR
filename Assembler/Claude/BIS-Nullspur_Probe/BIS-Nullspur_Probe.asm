; BIS-Nullspur_Probe.asm - Probe zur Idee "verkürzte Nullspur" (aufgabe 4h): W-Befehle 641 und 616 brauchen nur die Nullzellen vom Operanden bis zum Spurende (Lage 19..31 = 13 Zellen)
                start
                000     haupt
cfill:          dw      0777             ; Fuellwert (ungleich 0)
cx:             dw      0113             ; Probewert fuer die Drehung
nullspur:       abs     07640
nz_13:          abs     07667
nz_6:           abs     07662
erg1:           dw      0
erg2:           dw      0
haupt:          211     cfill            ; AC := 0777
                440     nullspur         ; alle 32 Zellen der Spur := 0777 (G-Transport ohne Loeschen)
                641     nz_13            ; W-Transport mit Loeschen ab Lage 19: nur 13 Zellen := 0
                211     cx               ; AC := 0113
                616     nz_13            ; 13 Bit links
                616     nz_13            ; 13 Bit links
                616     nz_6             ; 6 Bit links: zusammen 32 = 1 Bit rechts
                240     erg1             ; Ergebnis der Kette
                211     cx
                616     nz_13            ; 13 Bit links (nur Probe: 13 Bit)
                240     erg2
                020     0                ; Halt
ende:           end
;#PRUEFE-START
; BZ=0021 AC=00002260000 US=1
; 7640: 00000000777   # Sektor 0 Lage 0
; 7641: 00000000777   # Sektor 1 Lage 5
; 7642: 00000000777   # Sektor 2 Lage 10
; 7643: 00000000777   # Sektor 3 Lage 15
; 7644: 00000000000   # Sektor 4 Lage 20
; 7645: 00000000000   # Sektor 5 Lage 25
; 7646: 00000000000   # Sektor 6 Lage 30
; 7647: 00000000777   # Sektor 7 Lage 3
; 7650: 00000000777   # Sektor 8 Lage 8
; 7651: 00000000777   # Sektor 9 Lage 13
; 7652: 00000000777   # Sektor 10 Lage 18
; 7653: 00000000000   # Sektor 11 Lage 23
; 7654: 00000000000   # Sektor 12 Lage 28
; 7655: 00000000777   # Sektor 13 Lage 1
; 7656: 00000000777   # Sektor 14 Lage 6
; 7657: 00000000777   # Sektor 15 Lage 11
; 7660: 00000000777   # Sektor 16 Lage 16
; 7661: 00000000000   # Sektor 17 Lage 21
; 7662: 00000000000   # Sektor 18 Lage 26
; 7663: 00000000000   # Sektor 19 Lage 31
; 7664: 00000000777   # Sektor 20 Lage 4
; 7665: 00000000777   # Sektor 21 Lage 9
; 7666: 00000000777   # Sektor 22 Lage 14
; 7667: 00000000000   # Sektor 23 Lage 19
; 7670: 00000000000   # Sektor 24 Lage 24
; 7671: 00000000000   # Sektor 25 Lage 29
; 7672: 00000000777   # Sektor 26 Lage 2
; 7673: 00000000777   # Sektor 27 Lage 7
; 7674: 00000000777   # Sektor 28 Lage 12
; 7675: 00000000777   # Sektor 29 Lage 17
; 7676: 00000000000   # Sektor 30 Lage 22
; 7677: 00000000000   # Sektor 31 Lage 27
; 0003: 40000000045   # erg1: 0113 nach 13 + 13 + 6 Bit links = 1 Bit rechts (040000000045)
; 0004: 00002260000   # erg2: 0113 nach 13 Bit links
;#PRUEFE-ENDE
