; BIS-Minimalprogramm_Test.asm - Test-MP: bindet das echte BIS-Minimalprogramm ein und startet es mit einem Hauptprogramm ab 02000 (nur zum Testen, nie zum Inhaber)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier. Band a: Eingabeteil (K1 = 0, 1, 2, K2, Komma, ZR, /).
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_a.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Leitadressen LA1 = 01000 bis LA9 (Abstand 0100), RA := 0, dann UP-LPR (025 0263), nach dem Rücksprung (K1 = /) Stopp
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                241     RA               ; 2001: RA := 0, AC := 0
                211     c_ha1            ; 2002: AC := Adresse 01000 mal 01000 (Hauptleitadresse)
                240     LA1              ; 2003: LA1 := 01000000
                210     c_hd             ; 2004: plus 0100 Adresseinheiten
                240     LA2              ; 2005: LA2
                210     c_hd             ; 2006
                240     LA3              ; 2007: LA3
                210     c_hd             ; 2010
                240     LA4              ; 2011: LA4
                210     c_hd             ; 2012
                240     LA5              ; 2013: LA5
                210     c_hd             ; 2014
                240     LA6              ; 2015: LA6
                210     c_hd             ; 2016
                240     LA7              ; 2017: LA7
                210     c_hd             ; 2020
                240     LA8              ; 2021: LA8
                210     c_hd             ; 2022
                240     LA9              ; 2023: LA9
                025     lpr              ; 2024: UP-LPR aufrufen (Rückkehrwort 000 2025)
                .STOP   0                ; 2025: Rücksprung bei K1 = / landet hier (BZ 2026)
c_ha1:          dw      01000000         ; 2026: Hauptleitadresse 01000 (Adresse mal 01000)
c_hd:           dw      0100000          ; 2027: Abstand der Leitadressen: 0100 Adresseinheiten
;
; Sollwerte von Hand hergeleitet. Band a: 0 0 1234567 . | 0 1 . | 0 3 17 . | 2 0 2000 . | 0 0 5 . | 2 1 4000 . | 0 0 6 . | ,0,0,12,3. | 0 0 1 2 _ 0 0 7 . | /
;   LA1 = 01000000, LA3 = LA1 + 2 * 0100000 = 01200000. Wort 1 auf 1000, Wort 2 (K2 = 1, Wort 0) = LA1 auf 1001, Wort 3 (K2 = 3) = LA3 + 017 auf 1002.
;   2 0 2000 .: RA := 02000 * 01000 -> nächstes Wort auf 1000 + 2000 = 3000 (Wert 5). 2 1 4000 .: LA1 := 4000 * 01000, RA := 0 -> Worte auf 4000 (6), 4001 (123, Kommas überlesen), 4002 (7, ZR verwirft 0012).
;   Danach RA = 3 * 01000; der Leitbefehl PS läuft mit (240 auf LA1 + RA, nach dem Speichern um eine Adresseinheit erhöht): letztes Wort auf 4002, PS = 240 auf die nächste Zelle 4003 = 04003240, PS1 = 000 inc; / beendet UP-LPR.
; Lage seit Stand 094 (Platzierung bis_platzierung.py BG-014, Seed 41, Datei BIS-Minimalprogramm/lage_zs3_frei_seed41.json; maßgeblich ist die .sym):
; RA 7717, LA1 7720 bis LA9 7730, PS 7740, PS1 7741, LAC 7762, kzz 7702, PX 7755, PX1 7756, ende_c 7710, rueck_kz 7715, sx 0040, inc 0225, h0 0367.
;#PRUEFE-START
; BZ=2026 US=1
; 1000: 00001234567   # Wort 1: K1 = 0, K2 = 0
; 1001: 00001000000   # Wort 2: LA1 (K2 = 1, Wort 0)
; 1002: 00001200017   # Wort 3: LA3 + 017
; 3000: 00000000005   # nach RA := 2000 * 01000
; 4000: 00000000006   # nach LA1 := 4000 * 01000, RA := 0
; 4001: 00000000123   # Kommas in K1, K2 und Ziffern überlesen
; 4002: 00000000007   # ZR verwirft 0012
; 7717: 00000003000   # RA
; 7740: 00004003240   # PS (240 auf die nächste Zelle 4003)
; 7741: 00000225000   # PS1 = 000 inc (0225)
; 7720: 00004000000   # LA1
; 7715: 00002025000   # Rückkehrzelle des UP-LPR (rueck_kz)
;#PRUEFE-ENDE
