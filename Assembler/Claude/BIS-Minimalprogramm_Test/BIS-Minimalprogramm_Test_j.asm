; BIS-Minimalprogramm_Test_j.asm - Test-MP, Band j: Komma in den Ziffern bei K2 <> 0 (nach einer Ziffer, direkt nach K2, vor dem Wortende)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_j.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Zellen 1000 bis 1002 := 0777 (zeigt, ob ein Wort wirklich gespeichert wird), LA1 = 01000, RA := 0, dann UP-LPR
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
                241     RA               ; 2005: RA := 0, AC := 0
                211     c_ha1            ; 2006: AC := 01000 * 01000
                240     LA1              ; 2007: LA1
                025     lpr              ; 2010: UP-LPR aufrufen (Rückkehrwort 000 2011)
                .STOP   0                ; 2011: Rücksprung bei / landet hier (BZ 2012)
c_ha1:          dw      01000000         ; 2012: Hauptleitadresse 01000 (Adresse mal 01000)
c_777:          dw      0777             ; 2013
;
; Sollwerte von Hand hergeleitet. Band j (LA1 = 01000, RA = 0): 2 3 7000 . | 0 3 1 , 2 . | 0 3 , 1 2 . | 0 3 1 2 , . | /
;   2 3 7000 .: LA3 := 7000 * 01000 = 07000000, nichts gespeichert, RA bleibt 0.
;   Ein Komma wird überlesen, als wäre es nicht da (Aufgabenstellung, Komma wird überlesen); K2 = 3 <> 0 (Zweig k2ok), danach muss der Vergleicher V3 (Ziffernphase) stehen.
;   Wort 1 (1000): 0 3 1 , 2 .: Komma zwischen den Ziffern, 1 2 = 012, 1000 = LA3 + 012 = 07000012. Wort 2 (1001): 0 3 , 1 2 .: Komma direkt nach K2, ebenso 07000012.
;   Wort 3 (1002): 0 3 1 2 , .: Komma direkt vor dem Wortende, ebenso 07000012. /: K1 = / verlässt UP-LPR ohne zu speichern, Stopp 2011 (BZ 2012).
;   RA = 3 * 01000 = 03000 (3 Wörter gespeichert), PS = 240 auf die nächste Zelle 1003 = 01003240, LA3 = 07000000.
;#PRUEFE-START
; BZ=2012 US=1
; 1000: 00007000012   # 0 3 1 , 2 .: Komma zwischen den Ziffern bei K2 = 3
; 1001: 00007000012   # 0 3 , 1 2 .: Komma direkt nach K2
; 1002: 00007000012   # 0 3 1 2 , .: Komma vor dem Wortende
; 7717: 00000003000   # RA
; 7740: 00001003240   # PS (240 auf die nächste Zelle 1003)
; 7722: 00007000000   # LA3
;#PRUEFE-ENDE
