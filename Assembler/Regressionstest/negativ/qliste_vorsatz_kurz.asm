; qliste_vorsatz_kurz.asm - Negativtest zu --QLISTE=KURZ: die .qlst traegt den Vorsatz x§ der Zeile (c82ass ab 1.04-014), Spalte der Operation bleibt gleich
;#; LEITADRESSE 02
;#SYMFILE3=qliste_vorsatz_kurz_1.sym
;#SYMFILE1=qliste_vorsatz_kurz_2.sym
;#SYMFILE7=qliste_vorsatz_kurz_3.sym
        start
M2:     MACRO
        240 w2
        MEND
anfang: 211 w1
3§m1:   210 adr1
1§      240 w2
7§      M2
        020 0
w1:     dw 5
w2:     dw 0
        end
