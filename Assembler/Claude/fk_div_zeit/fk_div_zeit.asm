; fk_div_zeit.asm - Messprogramm fuer die Bitschleife von fk_div (Makro FK_MATH): 8 Divisionen mit gemischten Bitmustern; zugleich Wertetest.
; Messen: bash testscripte/fk_div_messen.sh
                start
                000     haupt        ; ueber die Daten
a0:             dw      011326416   ; a = 1234567
b0:             dw      0262   ; b = 89
e0:             dw      0            ; Quotient
a1:             dw      035632624000   ; a = 2000000000
b1:             dw      06   ; b = 3
e1:             dw      0            ; Quotient
a2:             dw      016557150542   ; a = 987654321
b2:             dw      01655715052   ; b = 123456789
e2:             dw      0            ; Quotient
a3:             dw      025252525252   ; a = 1431655765
b3:             dw      016   ; b = 7
e3:             dw      0            ; Quotient
a4:             dw      012   ; a = 5
b4:             dw      035632623776   ; b = 1999999999
e4:             dw      0            ; Quotient
a5:             dw      076405036762   ; a = -100000007
b5:             dw      0172556   ; b = 31415
e5:             dw      0            ; Quotient
a6:             dw      012525252524   ; a = 715827882
b6:             dw      077777777774   ; b = -2
e6:             dw      0            ; Quotient
a7:             dw      02   ; a = 1
b7:             dw      06   ; b = 3
e7:             dw      0            ; Quotient
r1:             abs     07773        ; R1
r2:             abs     07776        ; R2
haupt:          211     a0           ; a
                240     r1           ; R1
                211     b0           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e0           ; ablegen
                211     a1           ; a
                240     r1           ; R1
                211     b1           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e1           ; ablegen
                211     a2           ; a
                240     r1           ; R1
                211     b2           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e2           ; ablegen
                211     a3           ; a
                240     r1           ; R1
                211     b3           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e3           ; ablegen
                211     a4           ; a
                240     r1           ; R1
                211     b4           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e4           ; ablegen
                211     a5           ; a
                240     r1           ; R1
                211     b5           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e5           ; ablegen
                211     a6           ; a
                240     r1           ; R1
                211     b6           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e6           ; ablegen
                211     a7           ; a
                240     r1           ; R1
                211     b7           ; b
                240     r2           ; R2
                025     fk_div       ; dividieren
                240     e7           ; ablegen
                020     0            ; Halt
                FK_MATH div          ; UP
                end                  ; Ende
;#PRUEFE-START
; US=1
; 0003: 00000066137   # 1234567 / 89
; 0006: 11736206525   # 2000000000 / 3
; 0011: 00000000020   # 987654321 / 123456789
; 0014: 03030303030   # 1431655765 / 7
; 0017: 00000000000   # 5 / 1999999999
; 0022: 77777763442   # -100000007 / 31415
; 0025: 72525252526   # 715827882 / -2
; 0030: 00000000000   # 1 / 3
;#PRUEFE-ENDE
