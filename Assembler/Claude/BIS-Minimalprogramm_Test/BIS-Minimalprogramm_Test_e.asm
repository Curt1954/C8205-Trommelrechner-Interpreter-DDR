; BIS-Minimalprogramm_Test_e.asm - Test-MP, Band e: 0262 direkt (mehrere Wörter, K2 = 2, K1 = /), K1 = 2 mit K2 = 8, 9, + in K2 mit / danach,
; zwei Aufrufe von UP-LPR hintereinander (RA bleibt), Sofortbefehl als Ende (die Fortsetzung nach dem Start prüft Band f)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_e.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Zellen 1004, 1005, 1013 := 0777 und 1200, 1201 := 5 (zeigt, ob etwas gespeichert oder ausgeführt wird), LA1 = 01000, LA2 = 02000000, RA := 0;
; viermal 0262 direkt (kein Speichern), dann zweimal UP-LPR (025 lpr); der Sofortbefehl im zweiten Aufruf hält im Stopp sx
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                211     c_777            ; 2001: AC := 0777
                240     01004            ; 2002: Vorbelegung 1004
                240     01005            ; 2003: Vorbelegung 1005
                240     01013            ; 2004: Vorbelegung 1013
                211     c_5              ; 2005: AC := 5
                240     01200            ; 2006: Vorbelegung 1200
                240     01201            ; 2007: Vorbelegung 1201
                211     c_la2            ; 2010: AC := 02000 * 01000
                240     LA2              ; 2011: LA2 (für K2 = 2 im direkten Aufruf 0262)
                241     RA               ; 2012: RA := 0, AC := 0
                211     c_ha1            ; 2013: AC := 01000 * 01000
                240     LA1              ; 2014: LA1
                025     0262             ; 2015: Wort 1: 0 0 123 . (AC = 0123, nicht gespeichert)
                240     01010            ; 2016: Ergebnis 1 nach 1010
                025     0262             ; 2017: Wort 2: 0 0 456 . (zweiter Aufruf hintereinander)
                240     01011            ; 2020: Ergebnis 2 nach 1011
                025     0262             ; 2021: Wort 3: 0 2 7 . (K2 = 2: LA2 + 7)
                240     01012            ; 2022: Ergebnis 3 nach 1012
                025     0262             ; 2023: K1 = /: Rückkehr ohne Wort (AC undefiniert, nicht gespeichert)
                211     c_1              ; 2024: AC := 1
                240     01013            ; 2025: Merkzelle 1013 := 1: der Aufruf 0262 ist nach / zurückgekehrt
                025     lpr              ; 2026: UP-LPR, 1. Aufruf: Band 2 bis 0 + / (K2 = /)
                025     lpr              ; 2027: UP-LPR, 2. Aufruf: Band 3, RA läuft weiter, endet im Sofortbefehl (Stopp sx)
                .STOP   0                ; 2030: nicht erreicht
c_ha1:          dw      01000000         ; 2031: Hauptleitadresse 01000 (Adresse mal 01000)
c_la2:          dw      02000000         ; 2032: LA2 = 02000 * 01000
c_777:          dw      0777             ; 2033
c_5:            dw      5                ; 2034
c_1:            dw      1                ; 2035
;
; Sollwerte von Hand hergeleitet. Band e (LA1 = 01000, LA2 = 02000000, RA = 0):
;   0262 direkt: 0 0 123 . | 0 0 456 . | 0 2 7 . | /   (nichts wird gespeichert, RA bleibt 0)
;   UP-LPR 1:    2 8 4000 . | 0 8 7 . | 2 9 6000 . | 0 9 3 . | 0 + 8 5 . | 0 + /
;     K1 = 2: LA8 := 04000000, LA9 := 06000000; 0 8 7 . = LA8 + 7 auf 1000, 0 9 3 . = LA9 + 3 auf 1001, 0 + 8 5 . = LA8 + 5 auf 1002;
;     + in K2 überlesen, / als K2 beendet den Aufruf ohne Speichern
;   UP-LPR 2:    0 0 11 . | 1 0 1200241 .   (011 auf 1003 mit RA = 3 * 01000 vom 1. Aufruf; Sofortbefehl 241 1200 hält im Stopp sx)
;   Danach RA = 4 * 01000 = 04000, PS = 240 auf die nächste Zelle 1004 = 01004240 (1004 bleibt 0777), PX = 241 1200 = 01200241, kzz = 000 h0 (0247), ende_c = 000 rueck_kz (7745).
;#PRUEFE-START
; BZ=0041 US=1
; 1000: 00004000007   # 0 8 7 .: K2 = 8
; 1001: 00006000003   # 0 9 3 .: K2 = 9
; 1002: 00004000005   # 0 + 8 5 .: + in K2 überlesen
; 1003: 00000000011   # 0 0 11 . im 2. Aufruf von UP-LPR (RA lief weiter)
; 1004: 00000000777   # nach dem Sofortbefehl nichts mehr gespeichert
; 1005: 00000000777   # unberührt
; 1010: 00000000123   # 0262 direkt: Wort 1
; 1011: 00000000456   # 0262 direkt: Wort 2
; 1012: 00002000007   # 0262 direkt: K2 = 2, LA2 + 7
; 1013: 00000000001   # nach K1 = / im Aufruf 0262 zurückgekehrt
; 1200: 00000000000   # Sofortbefehl 241 1200
; 1201: 00000000005   # unberührt (die Fortsetzung nach dem Start prüft Band f)
; 7717: 00000004000   # RA
; 7740: 00001004240   # PS (240 auf die nächste Zelle 1004)
; 7755: 00001200241   # PX: der ausgeführte Sofortbefehl
; 7702: 00000367000   # kzz = 000 h0 (0367)
; 7710: 00007715000   # ende_c = 000 rueck_kz (7715)
; 7721: 00002000000   # LA2
; 7727: 00004000000   # LA8
; 7730: 00006000000   # LA9
;#PRUEFE-ENDE
