; BIS-Minimalprogramm_Test_i.asm - Test-MP, Band i: Adreßeingabe 0316 (Aufruf 025 0316 unmittelbar aus dem Hauptprogramm): Wortende ohne Ziffern,
; 9 und 12 Ziffern (überzählige Ziffern ungeprüft: das Wort dreht zyklisch), ZR in der Adresse, Wortende : BM Tab
;
; Das echte MP (../BIS-Minimalprogramm/BIS-Minimalprogramm.asm) enthält keine Testanweisungen; alle stehen hier.
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/BIS-Minimalprogramm_Test_i.txt
;
$INCLUDE BIS-Minimalprogramm_ink.asm
;
; Hauptprogramm: achtmal 025 0316 (Rückkehrwort im AC), jedes Ergebnis auf 1000 bis 1007
; KEP-Zellen 0025 und 0037 (im echten Lauf vom KEP geliefert, auf der leeren Trommel des Tests nicht vorhanden)
                equ     0025
kep_0025:       dw      01000            ; 0025: eine Adresseinheit (KEP)
                equ     0037
kep_0037:       dw      014000           ; 0037: Schwelle K2 <= 9 (KEP)
;
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                025     0316             ; 2001: 1 2 3 4 .
                240     01000            ; 2002: Ergebnis 1
                025     0316             ; 2003: . allein
                240     01001            ; 2004: Ergebnis 2
                025     0316             ; 2005: 1 2 3 4 5 6 7 0 1 . (9 Ziffern)
                240     01002            ; 2006: Ergebnis 3
                025     0316             ; 2007: 1 2 3 4 5 6 7 0 1 2 3 4 . (12 Ziffern)
                240     01003            ; 2010: Ergebnis 4
                025     0316             ; 2011: 1 2 ZR 3 4 .
                240     01004            ; 2012: Ergebnis 5
                025     0316             ; 2013: 7 :
                240     01005            ; 2014: Ergebnis 6
                025     0316             ; 2015: 6 BM
                240     01006            ; 2016: Ergebnis 7
                025     0316             ; 2017: 5 Tab
                240     01007            ; 2020: Ergebnis 8
                .STOP   0                ; 2021: Ende (BZ 2022)
;
; Sollwerte von Hand aus Aufgabenstellung 6 und 11.4 (früher Zeichentabellen.md Abschnitt 4) hergeleitet: AC = Adresse * 01000 bei bis zu 8 Ziffern, ZR verwirft nur die bisherigen Ziffern, alle vier Wortende-Zeichen beenden die Eingabe.
; Überzählige Ziffern werden nicht geprüft (Festlegung des Inhabers, 11.11.2026): das Wort (33 Bit = 11 Oktalstellen) dreht je Ziffer
; zyklisch um 3 Bit nach links und addiert die Ziffer, am Wortende zyklisch um 9 Bit (3 Oktalstellen); was oben hinausläuft, kommt unten wieder herein.
;   Ergebnis 1: 1234 -> 1234 * 01000 = 01234000. Ergebnis 2: Wortende ohne Ziffern -> 0.
;   Ergebnis 3: 1 2 3 4 5 6 7 0 1 (9 Ziffern, nichts läuft über) -> Wort 00123456701;
;     Wortende dreht 3 Stellen: die oberen 001 laufen nach unten -> 23456701 001 = 23456701001.
;   Ergebnis 4: 1 2 3 4 5 6 7 0 1 2 3 4 (12 Ziffern) -> nach 11 Ziffern 12345670123; die 12. Ziffer dreht um 3 Bit: die oberste Stelle 1
;     läuft nach unten, dort kommt die 4 dazu (1 + 4 = 5) -> 23456701235; Wortende dreht 3 Stellen: 234 laufen nach unten -> 56701235 234 = 56701235234.
;   Ergebnis 5: 1 2 ZR 3 4 -> neue Adresse 34 -> 34 * 01000 = 034000. Ergebnis 6 bis 8: 7 : -> 07000, 6 BM -> 06000, 5 Tab -> 05000.
;#PRUEFE-START
; BZ=2022 US=1
; 1000: 00001234000   # 1 2 3 4 .
; 1001: 00000000000   # . allein
; 1002: 23456701001   # 9 Ziffern: das Wort dreht, die oberen 001 laufen nach unten
; 1003: 56701235234   # 12 Ziffern: unten 1 + 4 = 5, Wortende dreht 3 Stellen
; 1004: 00000034000   # 1 2 ZR 3 4 .: ZR verwirft nur die Ziffern
; 1005: 00000007000   # 7 :
; 1006: 00000006000   # 6 BM
; 1007: 00000005000   # 5 Tab
;#PRUEFE-ENDE
