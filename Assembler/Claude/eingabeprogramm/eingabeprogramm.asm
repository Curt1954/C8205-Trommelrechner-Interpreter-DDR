; eingabeprogramm.asm - Eingabe einer vierstelligen Oktaladresse über K1 (Leser 1), nach Programmieranleitung 5.12
;
; Zweck:    Liest die Zeichen 0 bis 7 (je Zeichen eine Oktalziffer), ZWR (Zwischenraum) und Punkt vom Leser 1. Jede Ziffer wird mit drei
;           Linksverschiebungen in den AC eingeschoben; ZWR löscht den AC (Korrektur, die Eingabe beginnt von vorn); Punkt beendet die Eingabe.
; Ergebnis: AC = 0000 aaaa 000 (aaaa = eingegebene Adresse im Adressfeld, Operationscode 000); zusätzlich auf adr_erg gespeichert.
;           Weniger als vier Ziffern ergeben führende Nullen (Eingabe 5 6 7 Punkt gibt 0567).
; Ablauf:   Das Zeichen wählt über 014 die Tabellenzelle ztab ODER Zeichencode: Ziffern liefern ihren Wert aus der Tabelle (Zelle wird zum AC
;           addiert), ZWR und Punkt haben Sprungumstellung und springen auf 3052 bzw. 3073 (Doku 5.6 Eingabe, Zeichencodes 012 und 033).
; Belegt:   0000-0001 (Startstück, nicht Teil des Buchprogramms), 3000-3006, 3040-3047, 3052, 3073. Fortsetzung nach der Eingabe: Zelle 3003.
; Empfehlung (001): Lage wie im Buch fest (equ). Die Tabelle ztab muss auf einer 040-Grenze beginnen, ZWR liegt auf ztab+012 und der
;           Punkt auf ztab+033; die übrigen Zellen dürfen frei liegen. Kleinste Startzelle 0100, größte 7500 (vor Arbeitsspur 7600).
;#DOK-0001 Adresseneingabe 1 2 3 4 Punkt über K1: AC und adr_erg = 0000 1234 000
;#SPEI-0001 3000-3006
;#SPEI-0001 3040-3047
;#SPEI-0001 3052-3052
;#SPEI-0001 3073-3073
;#PROT STUFE=2
;#TROMMEL=LEER
; --leser1 Test-virtuelleGeraete/Leser1/eingabeprogramm.txt

                start                    ; Zählung beginnt bei 0000

; Startstück (nicht Teil des Buchprogramms): Anwahl K1 (Leser 1), dann Sprung zum Programmanfang über 3052 (löscht den AC)
                ANWAHL  K1               ; Zelle 0000: Kanal K1 (Leser 1) anwählen, 030 04600
                .JMP    zwr              ; Zelle 0001: Sprung nach 3052, dort AC löschen und weiter nach 3000

; Programm 5.12
                equ     03000
eing:           014     ztab             ; 3000: ein Zeichen lesen (Tabellenzelle ztab ODER Zeichencode), zum AC addieren, Linksverschiebung
                004     schieb           ; 3001: Linksverschiebung
schieb:         004     eing             ; 3002: Linksverschiebung, zurück zum Lesen des nächsten Zeichens
; Fortsetzung nach der Adresseneingabe (Programmende des Buchprogramms): Ergebnis speichern, Diagnose, Stopp
fortsetzung:    240     adr_erg          ; 3003: eingegebene Adresse nach adr_erg speichern
                .NOP    0001             ; 3004: Diagnoseausgabe (nur im Test)
                .STOP   0                ; 3005: unbedingter Stopp
adr_erg:        db      1                ; 3006: Ergebnis 0000 aaaa 000 (wird beschrieben, kein Anfangswert nötig)

; Konstanten zur Eingabe der acht verschiedenen Oktalziffern (Wert der Ziffer mal 0100, die Verschiebungen machen daraus Ziffer mal 01000)
                equ     03040
ztab:           dw      0                ; 3040: Ziffer 0
                dw      0100             ; 3041: Ziffer 1
                dw      0200             ; 3042: Ziffer 2
                dw      0300             ; 3043: Ziffer 3
                dw      0400             ; 3044: Ziffer 4
                dw      0500             ; 3045: Ziffer 5
                dw      0600             ; 3046: Ziffer 6
                dw      0700             ; 3047: Ziffer 7

; Fortsetzung nach Eingabe von ZWR (Zeichencode 012, ztab+012)
                equ     03052
zwr:            001     eing             ; 3052: AC löschen, Sprung zum Programmanfang 3000

; Fortsetzung nach Eingabe von Punkt (Zeichencode 033, ztab+033)
                equ     03073
                002     fortsetzung      ; 3073: Rechtsverschiebung (macht die Linksverschiebung der Eingabe rückgängig), weiter nach 3003

                end

; Sollwerte von Hand hergeleitet (Buch 5.12, Eingabe 1 2 3 4 Punkt, AC nach jedem Schritt in Oktal):
;   Start 0000 -> 0001 -> 3052 (AC = 0) -> 3000. Ziffer 1: 0100 plus Linksverschiebungen 0200, 0400, 01000 (Ziffer im Bereich 01000).
;   Ziffer 2: 01000 + 0200 = 01200, dann 02400, 05000, 012000. Ziffer 3: 012000 + 0300 = 012300, dann 024600, 051400, 0123000.
;   Ziffer 4: 0123000 + 0400 = 0123400, dann 0247000, 0516000, 01234000. Punkt: Linksverschiebung 02470000, dann auf 3073 Rechtsverschiebung
;   = 01234000, also AC = 0000 1234 000. Weiter nach 3003 (Speichern nach 3006), 3004 Diagnose, Stopp auf 3005, BZ = 3006.
;   Zellen: 3000 = 014 mit Adresse 3040, 3001 = 004 nach 3002, 3002 = 004 nach 3000, 3003 = 240 auf 3006, 3052 = 001 nach 3000, 3073 = 002 nach 3003.
;#PRUEFE-START
; BZ=3006 AC=00001234000 US=1
; 0000: 00004600030   # ANWAHL K1 (030 04600)
; 0001: 00003052000   # Sprung nach 3052
; 3000: 00003040014   # 014 ztab
; 3001: 00003002004   # 004 schieb
; 3002: 00003000004   # 004 eing
; 3003: 00003006240   # 240 adr_erg
; 3006: 00001234000   # adr_erg: eingegebene Adresse
; 3040: 00000000000   # Ziffer 0
; 3041: 00000000100   # Ziffer 1
; 3047: 00000000700   # Ziffer 7
; 3052: 00003000001   # 001 eing
; 3073: 00003003002   # 002 fortsetzung
;#PRUEFE-ENDE
