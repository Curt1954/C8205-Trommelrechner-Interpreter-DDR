; BIS-Minimalprogramm_Test_c.asm - Test-MP, Band c: Wortende-Zeichen (. : BM Tab), fehlendes K1 und K2, + in K2, K1 = 2 mit K2 = 2, 3, 9 und fehlendem K2, / als K2
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_c.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Zellen 1000 bis 1004 und 1006 := 0777 (zeigt, ob ein Wort wirklich gespeichert wird), LA1 = 01000, RA := 0, dann UP-LPR
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                211     c_777            ; 2001: AC := 0777
                240     01000            ; 2002: Vorbelegung 1000
                240     01001            ; 2003: Vorbelegung 1001
                240     01002            ; 2004: Vorbelegung 1002
                240     01003            ; 2005: Vorbelegung 1003
                240     01004            ; 2006: Vorbelegung 1004
                240     01006            ; 2007: Vorbelegung 1006
                241     RA               ; 2010: RA := 0, AC := 0
                211     c_ha1            ; 2011: AC := 01000 * 01000
                240     LA1              ; 2012: LA1
                025     lpr              ; 2013: UP-LPR aufrufen (Rückkehrwort 000 2014)
                .STOP   0                ; 2014: Rücksprung bei / landet hier (BZ 2015)
c_ha1:          dw      01000000         ; 2015: Hauptleitadresse 01000 (Adresse mal 01000)
c_777:          dw      0777             ; 2016
;
; Sollwerte von Hand hergeleitet. Band c (LA1 = 01000, RA = 0): . | : | ~ | ^ | 0 . | 0 + 0 5 . | 2 3 7000 . | 0 3 1 . | 2 . | 0 0 11 . | 2 9 6000 . | 0 9 2 . | 2 2 5000 . | 0 2 . | 0 /
;   . : ~ ^ (Wortende ohne K1) und 0 . (ohne K2): je Wort 0 auf 1000 bis 1004. 0 + 0 5 .: + als K2 überlesen, 1005 = 5. 2 3 7000 .: LA3 := 7000 * 01000 = 07000000, RA bleibt.
;   0 3 1 .: 1006 = LA3 + 1 = 07000001, RA = 07000. 2 .: K2 fehlt = K2 0: RA := 0. 0 0 11 .: 1000 = 011. 2 9 6000 .: LA9 := 06000000. 0 9 2 .: 1001 = 06000002. 2 2 5000 .: LA2 := 05000000.
;   0 2 .: 1002 = LA2 = 05000000. RA = 03000, PS = 240 auf das zuletzt gespeicherte Wort 1002 = 01002240 (PS wird erst beim Speichern gebaut). 0 /: K2 = / verlässt UP-LPR ohne zu speichern, Stopp 2014 (BZ 2015).
;#PRUEFE-START
; BZ=2015 US=1
; 1000: 00000000011   # 0 0 11 . nach RA := 0
; 1001: 00006000002   # 0 9 2 .: LA9 + 2
; 1002: 00005000000   # 0 2 .: LA2
; 1003: 00000000000   # ^ (Tab) als Wortende
; 1004: 00000000000   # 0 . (K2 fehlt)
; 1005: 00000000005   # 0 + 0 5 .
; 1006: 00007000001   # 0 3 1 .: LA3 + 1
; 7717: 00000003000   # RA
; 7740: 00001003240   # PS (240 auf die nächste Zelle 1003)
; 7722: 00007000000   # LA3
; 7721: 00005000000   # LA2
; 7730: 00006000000   # LA9
;#PRUEFE-ENDE
