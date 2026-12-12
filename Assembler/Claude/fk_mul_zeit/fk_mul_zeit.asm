; fk_mul_zeit.asm - Messprogramm fuer fk_mul (Makro FK_MATH): 8 Multiplikationen mit gemischten Bitmustern; zugleich Wertetest.
; Messen: bash testscripte/fk_mul_messen.sh
                start
                000     haupt        ; ueber die Daten
a0:             dw      011326416   ; a = 1234567
b0:             dw      0262   ; b = 89
e0:             dw      0            ; Produkt
a1:             dw      06   ; a = 3
b1:             dw      012334447000   ; b = 700000000
e1:             dw      0            ; Produkt
a2:             dw      0265012   ; a = 46341
b2:             dw      0265010   ; b = 46340
e2:             dw      0            ; Produkt
a3:             dw      012730316   ; a = 1431655
b3:             dw      05252   ; b = 1365
e3:             dw      0            ; Produkt
a4:             dw      02   ; a = 1
b4:             dw      037777777776   ; b = 2147483647
e4:             dw      0            ; Produkt
a5:             dw      077777171262   ; a = -100007
b5:             dw      0123516   ; b = 21415
e5:             dw      0            ; Produkt
a6:             dw      012525252524   ; a = 715827882
b6:             dw      077777777774   ; b = -2
e6:             dw      0            ; Produkt
a7:             dw      0377776   ; a = 65535
b7:             dw      0177776   ; b = 32767
e7:             dw      0            ; Produkt
r1:             abs     07773        ; R1
r2:             abs     07776        ; R2
haupt:          211     a0           ; a
                240     r1           ; R1
                211     b0           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e0           ; ablegen
                211     a1           ; a
                240     r1           ; R1
                211     b1           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e1           ; ablegen
                211     a2           ; a
                240     r1           ; R1
                211     b2           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e2           ; ablegen
                211     a3           ; a
                240     r1           ; R1
                211     b3           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e3           ; ablegen
                211     a4           ; a
                240     r1           ; R1
                211     b4           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e4           ; ablegen
                211     a5           ; a
                240     r1           ; R1
                211     b5           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e5           ; ablegen
                211     a6           ; a
                240     r1           ; R1
                211     b6           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e6           ; ablegen
                211     a7           ; a
                240     r1           ; R1
                211     b7           ; b
                240     r2           ; R2
                025     fk_mul       ; multiplizieren
                240     e7           ; ablegen
                020     0            ; Halt
; ---- UP aus dem Makro FK_MATH, hinter dem Hauptprogramm
                FK_MATH mul          ; nur fk_mul
                FK_MATH div          ; dazu fk_div (Fenster, wie in Programmen mit beiden)
ende:           end                  ; Ende
;#PRUEFE-START
; 0003: 01506224736   # 1234567 * 89
; 0006: 37225565000   # 3 * 700000000
; 0011: 37777535050   # 46341 * 46340
; 0014: 35075335146   # 1431655 * 1365
; 0017: 37777777776   # 1 * 2147483647
; 0022: 40054404036   # -100007 * 21415
; 0025: 52525252530   # 715827882 * -2
; 0030: 37777200002   # 65535 * 32767
; US=1
;#PRUEFE-ENDE
