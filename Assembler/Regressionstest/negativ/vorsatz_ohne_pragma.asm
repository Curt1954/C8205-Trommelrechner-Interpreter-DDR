; Vorsatz x§ ohne Pragma: 5§ setzt 05 (w2 aus der Symboldatei 5), 1§ aendert nichts, Makroaufruf mit 7§ wirkt auf die erzeugten 01-Woerter (w2 aus Symboldatei 7)
;#SYMFILE5=vorsatz_ohne_pragma_1.sym
;#SYMFILE7=vorsatz_ohne_pragma_2.sym
        start
M2:     MACRO
        240 w2
        MEND
anfang: 211 w1
5§      240 w2
1§      211 w2
7§      M2
        020 0
w1:     dw 5
w2:     dw 0
        end
