; dwf.asm - Test der Anweisung dwf (ganze FIPS-Festkommazahl, Doku 3.3.6; ab c82ass 1.04-003)
; Das Komma steht hinter z31, z32 bleibt frei (immer 0); das Wort ist 2 * Z, bei negativem Z 2^33 - 2 * |Z| (Zweierkomplement ueber z0 bis z31).
; Zahlenbereich -2147483647 bis 2147483647; Dezimalpunkt, Plus und Exponent sind Fehler (Negativtests dwf_*, Regressionstest).
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
f302:           dwf     302                                       ; Zelle 0001: Wort 604 = 00000001134
fm14:           dwf     -14                                       ; Zelle 0002: 2^33 - 28, Zweierkomplement, z0 = 1
f1:             dwf     1                                         ; Zelle 0003: kleinste positive Zahl, Wort 2
fm1:            dwf     -1                                        ; Zelle 0004: Wort 2^33 - 2
f0302:          dwf     0302                                      ; Zelle 0005: fuehrende 0 ist dezimal, wie 302
f0:             dwf     0                                         ; Zelle 0006: Wort 0
fm0:            dwf     -0                                        ; Zelle 0007: keine negative Null: Wort 0
fmax:           dwf     2147483647                                ; Zelle 0010: 2^31 - 1, groesster Wert, Wort 2^32 - 2
fmin:           dwf     -2147483647                               ; Zelle 0011: kleinster Wert, Wort 2^32 + 2
flang:          dwf     0000000000000000000000000000000000000000302 ; Zelle 0012: lange Ziffernfolge mit fuehrenden Nullen, wie 302
f1000:          dwf     1000                                      ; Zelle 0013: Wort 2000 = 3720 oktal
f65536:         dwf     65536                                     ; Zelle 0014: 2^16, Wort 2^17 = 400000 oktal
                begin                ; Zelle 0015 bis 0017: dwf zwischen begin und bend
bl1:            dwf     5                                         ; Zelle 0015: Wort 10 = 12 oktal
bl2:            dwf     -5                                        ; Zelle 0016: Wort 2^33 - 10
bl3:            dwf     100                                       ; Zelle 0017: Wort 200 = 310 oktal
                bend
erg:            dw      0                                         ; Zelle 0020: Ergebnis 1
erg2:           dw      0                                         ; Zelle 0021: Ergebnis 2
haupt:          211     fmax                                      ; Zelle 0022: AC := (fmax)
                240     erg                                       ; Zelle 0023: (erg) := AC
                211     dspaet                                    ; Zelle 0024: AC := (dspaet), Vorwaertsreferenz auf eine dwf-Marke
                240     erg2                                      ; Zelle 0025: (erg2) := AC
                164     0001                                      ; Zelle 0026: Diagnoseausgabe (nur im Test)
                020     0                                         ; Zelle 0027: Halt
dspaet:         dwf     7                                         ; Zelle 0030: nach dem Code, Wort 14 = 16 oktal
ende:           end

; Sollwerte von Hand hergeleitet: Wort = 2 * Z, negativ 2^33 - 2 * |Z| (2^33 = 100000000000 oktal, 2^32 = 40000000000 oktal).
; 302 -> 604 = 1134; -14 -> 100000000000 - 34 = 77777777744; -1 -> 77777777776; 2^31 - 1 -> 2^32 - 2 = 37777777776;
; -(2^31 - 1) -> 2^32 + 2 = 40000000002; 1000 -> 2000 = 3720; 65536 -> 131072 = 400000; 5 -> 12; -5 -> 100000000000 - 12; 100 -> 200 = 310; 7 -> 14 = 16.
; Halt auf 0027, also BZ = 0030. AC zuletzt das Wort von dspaet. erg = Wort von fmax, erg2 = Wort von dspaet.
;#PRUEFE-START
; BZ=0030 AC=00000000016 US=1
; 0001: 00000001134   # f302
; 0002: 77777777744   # fm14
; 0003: 00000000002   # f1
; 0004: 77777777776   # fm1
; 0005: 00000001134   # f0302
; 0006: 00000000000   # f0
; 0007: 00000000000   # fm0
; 0010: 37777777776   # fmax
; 0011: 40000000002   # fmin
; 0012: 00000001134   # flang
; 0013: 00000003720   # f1000
; 0014: 00000400000   # f65536
; 0015: 00000000012   # bl1
; 0016: 77777777766   # bl2
; 0017: 00000000310   # bl3
; 0020: 37777777776   # erg
; 0021: 00000000016   # erg2
; 0030: 00000000016   # dspaet
;#PRUEFE-ENDE
