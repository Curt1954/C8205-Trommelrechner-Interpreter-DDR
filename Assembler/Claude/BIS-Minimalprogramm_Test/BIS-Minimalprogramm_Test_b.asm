; BIS-Minimalprogramm_Test_b.asm - Test-MP, Band b: Anschlusszellen (K1 = 3, 4, 5, +, B, D), Aufruf von 0316 und 0262 aus einem Baustein, Sofortbefehl (K1 = 1)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_b.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: LA1 = 01000, RA := 0, Anschlusszellen füllen (000 <Test-UP>, unbedingter Sprung; das MP ruft sie mit 025 auf), Zelle 1200 := 5, dann UP-LPR (025 0263); der Sofortbefehl hält am Ende im Stopp sx
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                241     RA               ; 2001: RA := 0, AC := 0
                211     c_ha1            ; 2002: AC := 01000 * 01000
                240     LA1              ; 2003: LA1
                211     bef3             ; 2004: AC := 000 up3
                240     0203             ; 2005: Anschlusszelle K1 = 3
                211     bef4             ; 2006: AC := 000 up4
                240     0204             ; 2007: Anschlusszelle K1 = 4
                211     bef5             ; 2010: AC := 000 up5
                240     0205             ; 2011: Anschlusszelle K1 = 5
                211     befp             ; 2012: AC := 000 upp
                240     0220             ; 2013: Anschlusszelle K1 = +
                211     befb             ; 2014: AC := 000 upb
                240     0222             ; 2015: Anschlusszelle K1 = B
                211     befd             ; 2016: AC := 000 upd
                240     0224             ; 2017: Anschlusszelle K1 = D
                211     c_5              ; 2020: AC := 5
                240     01200            ; 2021: Zelle 1200 := 5 (der Sofortbefehl 241 1200 setzt sie auf 0)
                025     lpr              ; 2022: UP-LPR aufrufen
                .STOP   0                ; 2023: nur nach / (nicht erreicht)
c_ha1:          dw      01000000         ; 2024: Hauptleitadresse 01000 (Adresse mal 01000)
c_5:            dw      5                ; 2025
c_777:          dw      0777             ; 2026
c_555:          dw      0555             ; 2027
c_1:            dw      1                ; 2030
c_2:            dw      2                ; 2031
bef3:           000     up3              ; 2032: Inhalt der Anschlusszelle (Sprung zum Test-UP) K1 = 3
bef4:           000     up4              ; 2033
bef5:           000     up5              ; 2034
befp:           000     upp              ; 2035
befb:           000     upb              ; 2036
befd:           000     upd              ; 2037
;
; Test-UP: je Rückkehrwort sichern, Ergebnis im AC, Rückkehr über die gesicherte Zelle
up3:            240     rs3              ; 2040: K1 = 3: Rückkehrwort sichern
                211     c_777            ; 2041: AC := 0777 (wird gespeichert)
                000     rs3              ; 2042: zurück
rs3:            db      1                ; 2043
upp:            240     rsp              ; 2044: K1 = +
                211     c_555            ; 2045: AC := 0555 (wird gespeichert)
                000     rsp              ; 2046
rsp:            db      1                ; 2047
upb:            240     rsb              ; 2050: K1 = B: Merkzelle 1100 := 1, nichts speichern
                211     c_1              ; 2051
                240     01100            ; 2052
                000     rsb              ; 2053
rsb:            db      1                ; 2054
upd:            240     rsd              ; 2055: K1 = D: Merkzelle 1101 := 2, nichts speichern
                211     c_2              ; 2056
                240     01101            ; 2057
                000     rsd              ; 2060
rsd:            db      1                ; 2061
up4:            240     rs4              ; 2062: K1 = 4: Adreßeingabe 0316 aus dem Baustein (liest 1234 .)
                025     0316             ; 2063: Ergebnis im AC: 1234 * 01000
                000     rs4              ; 2064
rs4:            db      1                ; 2065
up5:            240     rs5              ; 2066: K1 = 5: Wort mit Kennzeichen 0262 aus dem Baustein (liest 0 0 5 .)
                025     0262             ; 2067: Ergebnis im AC: 5
                000     rs5              ; 2070
rs5:            db      1                ; 2071
;
; Sollwerte von Hand hergeleitet. Band b: 3 | B | 0 0 1 . | + | 4 1234 . | 5 0 0 5 . | D | 0 0 7 . | 1 0 1200241 .  (LA1 = 01000, RA = 0)
;   3: Test-UP liefert 0777 -> speichern auf 1000. B: Merkzelle 1100 := 1, kein Speichern. 0 0 1 .: 1001 = 1. +: 0555 auf 1002. 4: Adreßeingabe liest 1234 . -> 1234 * 01000 = 01234000 auf 1003.
;   5: Aufruf 0262 liest 0 0 5 . -> AC = 5 (nicht gespeichert vom Aufruf), der Baustein gibt ihn zurück: 1004 = 5; kzz und ende_c sind danach wieder die des UP-LPR. D: Merkzelle 1101 := 2.
;   0 0 7 .: 1005 = 7 (beweist, dass UP-LPR nach dem Aufruf von 0262 weiter speichert). 1 0 1200241 .: Sofortbefehl 241 1200 (Zelle 1200 := 0, AC := 0), danach Stopp sx (BZ = sx + 1 = 0041).
;   RA = 6 * 01000 = 06000, PS = 240 auf die nächste Zelle 1006 = 01006240 (PS läuft mit), PS1 = 000 inc (0225) = 00000225000,
;   PX = 241 1200 = 01200241, kzz = 000 h0 (0367) = 00000367000, ende_c = 000 rueck_kz (7715) = 00007715000.
; Lage seit Stand 094 (Platzierung bis_platzierung.py BG-014, Seed 41, Datei BIS-Minimalprogramm/lage_zs3_frei_seed41.json; maßgeblich ist die .sym):
; RA 7717, LA1 7720 bis LA9 7730, PS 7740, PS1 7741, LAC 7762, kzz 7702, PX 7755, PX1 7756, ende_c 7710, rueck_kz 7715, sx 0040, inc 0225, h0 0367.
; Stopp sx auf 0040, daher BZ = 0041.
;#PRUEFE-START
; BZ=0041 US=1
; 1000: 00000000777   # K1 = 3: Test-UP liefert 0777
; 1001: 00000000001   # 0 0 1 .
; 1002: 00000000555   # K1 = +
; 1003: 00001234000   # K1 = 4: Adreßeingabe 1234 * 01000
; 1004: 00000000005   # K1 = 5: Aufruf 0262 liest 5
; 1005: 00000000007   # 0 0 7 . nach dem Aufruf von 0262
; 1100: 00000000001   # K1 = B
; 1101: 00000000002   # K1 = D
; 1200: 00000000000   # Sofortbefehl 241 1200
; 7717: 00000006000   # RA
; 7740: 00001006240   # PS (240 auf die nächste Zelle 1006)
; 7741: 00000225000   # PS1 = 000 inc (0225)
; 7755: 00001200241   # PX: der ausgeführte Sofortbefehl
; 7702: 00000367000   # kzz = 000 h0 (0367)
; 7710: 00007715000   # ende_c = 000 rueck_kz (7715)
;#PRUEFE-ENDE
