; BIS-Minimalprogramm_Test_l.asm - Test-MP, Band l: Nullwort 00. nach einem Wort 77 (K1 = 0, K2 = 0, keine Ziffer) und Sofortbefehl mit K2 = 9 (Befehl plus LA9)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
; Ersetzt die beiden Fälle der alten Schnappschuss-Tests BIS-Minimalprogramm_nullwort.test und _k1_b.test, die das neue MP sonst nicht prüft.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_l.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Zellen 1000 und 1001 := 0777 (zeigt, ob ein Wort wirklich gespeichert wird), Zelle 1300 := 5, LA1 = 01000, RA := 0, dann UP-LPR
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
                211     c_5              ; 2004: AC := 5
                240     01300            ; 2005: Zelle 1300 := 5 (der Sofortbefehl 241 1300 setzt sie auf 0)
                241     RA               ; 2006: RA := 0, AC := 0
                211     c_ha1            ; 2007: AC := 01000 * 01000
                240     LA1              ; 2010: LA1
                025     lpr              ; 2011: UP-LPR aufrufen (Rückkehrwort 000 2012)
                .STOP   0                ; 2012: nur nach / (nicht erreicht, der Sofortbefehl hält im Stopp sx)
c_ha1:          dw      01000000         ; 2013: Hauptleitadresse 01000 (Adresse mal 01000)
c_777:          dw      0777             ; 2014
c_5:            dw      5                ; 2015
;
; Sollwerte von Hand aus Zeichentabellen.md und den Festlegungen des Inhabers hergeleitet (K1 = 2 setzt LAk, K1 = 0 speichert auf LA1 + RA, K1 = 1 führt Wort + LAk aus).
; Band l (LA1 = 01000, RA = 0): 2 9 1300 . | 0 0 77 . | 0 0 . | 1 9 241 .
;   2 9 1300 .: LA9 := 1300 * 01000 = 01300000, nichts gespeichert, RA bleibt 0.
;   0 0 77 .: 1000 = 077 (LA1 + RA = 1000), RA = 01000. 0 0 .: K2 = 0, keine Ziffer: Nullwort, 1001 = 0 (nicht 077, nicht der Vorbelegungswert 0777), RA = 02000.
;   1 9 241 .: Sofortbefehl 241 + LA9 = 241 1300 (01300241) mit AC = 0: Zelle 1300 := 0 (vorher 5), danach Stopp sx (BZ = 0041).
;   Danach RA = 2 * 01000 = 02000, PS = 240 auf die nächste Zelle 1002 = 01002240, PS1 = 000 inc (0225), PX = 01300241, LA9 = 01300000.
;#PRUEFE-START
; BZ=0041 US=1
; 1000: 00000000077   # 0 0 77 .: Wort 77
; 1001: 00000000000   # 0 0 . : Nullwort nach dem Wort 77
; 1300: 00000000000   # Sofortbefehl 1 9 241 .: 241 + LA9 = 241 1300
; 7717: 00000002000   # RA
; 7740: 00001002240   # PS (240 auf die nächste Zelle 1002)
; 7741: 00000225000   # PS1 = 000 inc (0225)
; 7755: 00001300241   # PX: der ausgeführte Sofortbefehl (Wort plus LA9)
; 7730: 00001300000   # LA9
;#PRUEFE-ENDE
