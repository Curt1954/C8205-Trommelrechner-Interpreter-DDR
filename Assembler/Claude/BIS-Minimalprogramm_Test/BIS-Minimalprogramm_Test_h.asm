; BIS-Minimalprogramm_Test_h.asm - Test-MP, Band h: ZWR in den Ziffern (nach K2 = 0 und K2 <> 0, ohne Ziffer), Komma zwischen den Ziffern (auch hintereinander), + und Komma in K2, + in K2 vor dem Wortende, ZWR in 0316
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_h.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: Zellen 1006, 1010 und 1011 := 0777 (zeigt, ob ein Wort wirklich gespeichert wird), Anschlusszelle K1 = 4 (Test-UP mit Adreßeingabe 0316), LA1 = 01000, RA := 0, dann UP-LPR
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                211     c_777            ; 2001: AC := 0777
                240     01006            ; 2002: Vorbelegung 1006 (Wort 7 = 0)
                240     01010            ; 2003: Vorbelegung 1010 (hinter dem letzten Wort, bleibt stehen)
                240     01011            ; 2004: Vorbelegung 1011 (bleibt stehen)
                241     RA               ; 2005: RA := 0, AC := 0
                211     c_ha1            ; 2006: AC := 01000 * 01000
                240     LA1              ; 2007: LA1
                211     bef4             ; 2010: AC := 000 up4
                240     0204             ; 2011: Anschlusszelle K1 = 4
                025     lpr              ; 2012: UP-LPR aufrufen (Rückkehrwort 000 2013)
                .STOP   0                ; 2013: Rücksprung bei / landet hier (BZ 2014)
c_ha1:          dw      01000000         ; 2014: Hauptleitadresse 01000 (Adresse mal 01000)
c_777:          dw      0777             ; 2015
bef4:           000     up4              ; 2016: Inhalt der Anschlusszelle (Sprung zum Test-UP) K1 = 4
;
; Test-UP K1 = 4: Rückkehrwort sichern, Adreßeingabe 0316 (liest 1 2 ZWR 3 4 .), Ergebnis im AC, Rückkehr über die gesicherte Zelle
up4:            240     rs4              ; 2017: Rückkehrwort sichern
                025     0316             ; 2020: Ergebnis im AC: 1234 * 01000
                000     rs4              ; 2021: zurück
rs4:            db      1                ; 2022
;
; Sollwerte von Hand aus den Zeichentabellen der Aufgabenstellung (Abschnitt 11) hergeleitet.
; Seit 01.12.2026 (Entscheidung des Inhabers) prüft die Ziffernschleife nicht auf + / B D: ein + zwischen den Ziffern hat keine festgelegte Wirkung und wird nicht getestet;
; ZWR, Komma und das + in K2 bleiben festgelegt.
; Band h (LA1 = 01000, RA = 0):
;   2 3 7000 . | 0 0 1 2 ZWR 0 0 4 5 6 . | 0 3 1 ZWR 0 0 7 . | 0 0 ZWR 0 0 1 2 . | 0 0 1 , 2 , , 3 , . | 0 + , 0 4 . | 0 3 1 2 . | 0 + . | 4 1 2 ZWR 3 4 . | /
;   2 3 7000 .: LA3 := 7000 * 01000 = 07000000, nichts gespeichert, RA bleibt 0.
;   Wort 1 (1000): ZWR in den Ziffern verwirft 1 2, die Eingabe beginnt wieder bei K1: 0 0 4 5 6 = 0456. Wort 2 (1001): K2 = 3 und Ziffer 1, dann ZWR: K2 und LA3 sind verworfen, 0 0 7 = 07 (ohne LA3).
;   Wort 3 (1002): ZWR gleich nach K2 = 0 (noch keine Ziffer), dann 0 0 1 2 = 012. Wort 4 (1003): Komma zwischen den Ziffern, auch zwei hintereinander und vor dem Wortende: 1 2 3 = 0123.
;   Wort 5 (1004): K1 = 0, + und Komma in K2, dann K2 = 0, Ziffer 4: 04. Wort 6 (1005): K2 = 3, Ziffern 1 2: LA3 + 012 = 07000012.
;   Wort 7 (1006): 0 + .: + in K2 überlesen, dann WE als K2 = K2 fehlt, Wort 0 (darf keinen Rest des Plus speichern; Vorbelegung 0777 wird überschrieben).
;   Wort 8 (1007): K1 = 4, Test-UP, Adreßeingabe 0316 liest 1 2 ZWR 3 4 . : ZWR verwirft 1 2, neue Adresse 3 4 = 34 * 01000 = 00000034000.
;   /: K1 = / verlässt UP-LPR ohne zu speichern, Stopp 2013 (BZ 2014); 1010 und 1011 bleiben 0777.
;   RA = 8 * 01000 = 010000 (8 Wörter gespeichert), PS = 240 auf die nächste Zelle 1010 = 01010240, LA3 = 07000000.
;#PRUEFE-START
; BZ=2014 US=1
; 1000: 00000000456   # 0 0 1 2 ZWR 0 0 4 5 6 .: ZWR in den Ziffern, Neubeginn bei K1
; 1001: 00000000007   # 0 3 1 ZWR 0 0 7 .: K2 und LA3 verworfen
; 1002: 00000000012   # 0 0 ZWR 0 0 1 2 .: ZWR vor der ersten Ziffer
; 1003: 00000000123   # 0 0 1 , 2 , , 3 , .: Komma zwischen den Ziffern
; 1004: 00000000004   # 0 + , 0 4 .: + und Komma in K2
; 1005: 00007000012   # 0 3 1 2 .: LA3 + 012
; 1006: 00000000000   # 0 + .: + in K2, dann Wortende (Wort 0)
; 1007: 00000034000   # 4 1 2 ZWR 3 4 .: Adreßeingabe 0316 mit ZWR
; 1010: 00000000777   # hinter dem letzten Wort: / speichert nichts
; 1011: 00000000777   # bleibt stehen
; 7717: 00000010000   # RA
; 7740: 00001010240   # PS (240 auf die nächste Zelle 1010)
; 7722: 00007000000   # LA3
;#PRUEFE-ENDE
