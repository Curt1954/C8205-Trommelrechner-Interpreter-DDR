; BIS-Minimalprogramm_Test_f.asm - Test-MP, Band f: Fortsetzung des Sofortbefehls nach dem Start (Befehl mit Adresse + 01000 erneut ausführen)
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
; Ein zweiter Start nach einem Stopp ist in der Tastenfolge nicht darstellbar (R setzt nur Flags, #INTERRUPT wirkt nicht nach einem Stopp):
; das Hauptprogramm stellt den Zustand nach dem ersten Sofortbefehl her (PX = 241 1200, PX1 = 000 sx) und springt auf die Zelle hinter sx.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; KEP-Zelle 0025 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden): c_inc des MP
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
;
                equ     02000
haupt:          211     c_pxbef          ; 2000: AC := 241 1200 (der Sofortbefehl nach dem 1. Start)
                240     PX               ; 2001: PX := 241 1200
                211     c_jsx            ; 2002: AC := 000 sx (Konstante c_jsx des MP)
                240     PX1              ; 2003: PX1 := 000 sx (Rückkehr nach der Ausführung, wie init es setzt)
                211     c_5              ; 2004: AC := 5
                240     01200            ; 2005: 1200 := 5 (bleibt unberührt)
                240     01201            ; 2006: 1201 := 5 (der erneut ausgeführte Befehl 241 1201 setzt sie auf 0)
                211     c_777            ; 2007: AC := 0777
                240     01202            ; 2010: 1202 := 0777 (bleibt unberührt)
                000     sx_nach          ; 2011: nach dem Stopp: 211 PX, + 01000, 240 PX, 000 PX
c_pxbef:        dw      01200241         ; 2012: Befehl 241 1200
sx_nach:        000     sx+1             ; 2014: Sprung hinter den Stopp sx
c_5:            dw      5                ; 2015
c_777:          dw      0777             ; 2016
;
; Sollwerte von Hand hergeleitet: der Sprung auf sx+1 führt `211 PX`, `210 c_inc` (01000), `240 PX`, `000 PX` aus: PX = 241 1201 (01201241, Adresse + 01000),
; der Befehl 241 1201 setzt 1201 := 0 und AC := 0, PX1 = 000 sx führt nach sx: Stopp, BZ = sx + 1 = 0272. 1200 und 1202 bleiben unberührt.
;#PRUEFE-START
; BZ=0041 US=1
; 1200: 00000000005   # unberührt
; 1201: 00000000000   # 241 1201 aus der Fortsetzung
; 1202: 00000000777   # unberührt
; 7755: 00001201241   # PX: Befehl mit Adresse + 01000
; 7756: 00000040000   # PX1 = 000 sx
;#PRUEFE-ENDE
