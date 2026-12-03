; spa_adr.asm - wie eingabeprogramm_wort.asm, aber die Lage von wort_erg wird vom Assembler berechnet (spa + adr, Doku 3.3.14 und 4.23) statt von Hand mit equ 07636 gesetzt
;           Demonstration: wort_erg: spa $CALCO((adr(fortsetzung)+$V(einzel))&037) = Sektor des Operanden = (Adresse von fortsetzung + 032) mod 040, auf der Arbeitsspur 7600.
;           Verschiebt man fortsetzung (equ 03000 ändern), wandert wort_erg mit und bleibt zeitoptimal. Voraussetzung: eine Zeile mit $ im Quelltext ($SET unten), sonst wird $CALCO nicht ausgewertet (Doku 4.1).
; Einschränkungen: adr() ist relativ zum Programmanfang (ohne Ladeadresse); spa ersetzt nur die rechten zwei Oktalziffern des Zählers: 00 bis 37 bleibt in der Spur 7600, 40 bis 77 ginge in die Nullspur 7640 (darf nicht beschrieben werden).
;           Ein Label auf einer Makro-Aufrufzeile bekäme den Zählerstand VOR dem spa; deshalb steht hier kein Makro, sondern der Ausdruck unmittelbar in der spa-Zeile mit dem Label.
;
; Ursprünglicher Kopf von eingabeprogramm_wort.asm (Eingabe eines ganzen Maschinenwortes, 11 Oktaltriaden = 33 Bit, über K1 (Leser 1), abgewandelt nach Programmieranleitung 5.12):
;
; Zweck:    Liest die Zeichen 0 bis 7 (je Zeichen eine Oktalziffer = eine Triade), ZWR (Zwischenraum) und Punkt vom Leser 1. Gegenüber dem Buchprogramm
;           (nur die vier Adresstriaden 0000 aaaa 000) wird das ganze Wort gelesen: bis zu 11 Ziffern, die neueste Ziffer steht zuletzt ganz rechts.
; Ergebnis: AC = ddd dddd dddd (11 Oktalziffern, erste Ziffer ganz links); zusätzlich auf wort_erg (Arbeitszelle 7636) gespeichert. Weniger als 11 Ziffern ergeben führende Nullen
;           (Eingabe 5 6 7 Punkt gibt 00000000567). ZWR löscht den AC, die Eingabe beginnt von vorn. Mehr als 11 Ziffern werden nicht erkannt: Die erste Ziffer kommt durch den Umlauf zurück und wird zur 12. Ziffer addiert
;           (Eingabe 1 2 3 4 5 6 7 0 1 2 3 4 Punkt ergibt 23456701235 statt 23456701234).
; Verfahren: Das Buchprogramm schiebt die Ziffer mit drei einfachen Linksverschiebungen um eine Triade nach links. Bei 11 Ziffern fiele dabei die erste Ziffer
;           aus dem 33-Bit-AC heraus. Deshalb: (1) Der Tabellenwert einer Ziffer steht ganz oben im Wort (Ziffer mal 8 hoch 10, Bits 30 bis 32). (2) Drei
;           zyklische Linksverschiebungen (006) bringen die Ziffer über den Rand nach ganz rechts (Bits 0 bis 2) und schieben alle früheren Ziffern um eine
;           Triade nach links; nichts geht verloren. (3) Gelesen wird mit 010 (ohne Verschiebung) statt 014: Der Punkt springt dann ohne Verschiebung weiter,
;           eine Rückschiebung wie im Buch (002 auf 3073) entfällt. Vor jedem Addieren ist die oberste Triade frei (bis 11 Ziffern), es gibt keinen Überlauf.
; Ablauf:   Das Zeichen wählt über 010 die Tabellenzelle ztab ODER Zeichencode: Ziffern liefern ihren Tabellenwert (wird zum AC addiert), ZWR und Punkt haben
;           Sprungumstellung und springen auf 3052 bzw. 3073 (Doku 5.6 Eingabe, Zeichencodes 012 und 033).
; Belegt:   0000-0001 (Startstück, nicht Teil des Buchprogramms), 3000-3006, 3040-3047, 3052, 3073 und die Arbeitszelle 7636. Fortsetzung nach der Eingabe: Zelle 3004.
; Arbeitszelle: wort_erg liegt auf 7636 (Arbeitsspur 7600 bis 7637; die Nullspur 7640 bis 7677 darf nicht beschrieben werden). Zeitoptimal zu fortsetzung: Der Befehl 240
;           auf 3004 (Sektor 04) braucht nach dem Holen zwei Takte (Phasen III und IV), dann muss der Operandsektor unter dem Kopf liegen: Sektor des Befehls
;           plus 032 (mod 040), Doku Anhang A, Einzelbefehl: 04 + 032 = 036, also Adresse 7636. Das Ergebnis ist nur vorübergehend dort (Regel 025): wer es
;           länger braucht, kopiert es weg. Das BIS-Minimalprogramm benutzt 7636 nicht (sein wort_erg liegt auf 7733).
;           Gemessen im GRAFIK-Interpreter (--trommelzeit schnell, Taktprotokoll, alle 32 Sektoren der Spur 7600 als Operand): Wartezeit des Operandzugriffs
;           0 Takte auf 7636, auf jeder anderen Zelle der Spur 1 bis 31 Takte (7613 = Sektor 04 + 07: 1 Takt).
; Empfehlung (001): Lage wie im Buch fest (equ). Die Tabelle ztab muss auf einer 040-Grenze beginnen, ZWR liegt auf ztab+012 und der Punkt auf ztab+033;
;           die übrigen Zellen dürfen frei liegen. Kleinste Startzelle 0100, größte 7500 (vor Arbeitsspur 7600).
;#DOK-0001 Worteingabe 7 6 5 4 3 2 1 0 4 5 6 Punkt über K1 (davor 1 2 3 ZWR): AC und wort_erg = 76543210456
;#SPEI-0001 3000-3006
;#SPEI-0001 3040-3047
;#SPEI-0001 3052-3052
;#SPEI-0001 3073-3073
;#SPEI-0001 7636-7636
;#PROT STUFE=2
;#TROMMEL=LEER
; --leser1 Test-virtuelleGeraete/Leser1/eingabeprogramm_wort.txt

$SET einzel 032
                start                    ; Zählung beginnt bei 0000

; Startstück (nicht Teil des Buchprogramms): Anwahl K1 (Leser 1), dann Sprung zum Programmanfang über 3052 (löscht den AC)
                ANWAHL  K1               ; Zelle 0000: Kanal K1 (Leser 1) anwählen, 030 04600
                .JMP    zwr              ; Zelle 0001: Sprung nach 3052, dort AC löschen und weiter nach 3000

; Programm (Aufbau wie Buch 5.12, aber ganzes Wort)
                equ     03000
eing:           010     ztab             ; 3000: ein Zeichen lesen (Tabellenzelle ztab ODER Zeichencode), zum AC addieren, keine Verschiebung
                006     schieb2          ; 3001: zyklische Linksverschiebung 1 von 3
schieb2:        006     schieb3          ; 3002: zyklische Linksverschiebung 2 von 3
schieb3:        006     eing             ; 3003: zyklische Linksverschiebung 3 von 3, zurück zum Lesen des nächsten Zeichens
; Fortsetzung nach der Worteingabe: Ergebnis speichern, Diagnose, Stopp
fortsetzung:    240     wort_erg         ; 3004: eingegebenes Wort nach wort_erg (7636) speichern, Operand zeitoptimal
                .NOP    0001             ; 3005: Diagnoseausgabe (nur im Test)
                .STOP   0                ; 3006: unbedingter Stopp

; Arbeitszelle für das Ergebnis, zeitoptimal zum Speicherbefehl auf 3004: der Assembler berechnet den Sektor (04 + 032 = 036 -> 7636, Arbeitsspur 7600)
                equ     07600            ; Arbeitsspur 7600 bis 7637 (spa ersetzt nur die rechten zwei Ziffern)
wort_erg:       spa     $CALCO((adr(fortsetzung)+$V(einzel))&037) ; Sektor des Operanden = (Adresse fortsetzung + 032) mod 040 = 036, Zähler jetzt 7636
                db      1                ; 7636: Ergebnis, 11 Oktalziffern (wird beschrieben, kein Anfangswert nötig)

; Konstanten zur Eingabe der acht verschiedenen Oktalziffern (Ziffer mal 8 hoch 10: die Ziffer steht in den Bits 30 bis 32, ganz oben im Wort)
                equ     03040
ztab:           dw      00              ; 3040: Ziffer 0
                dw      010000000000     ; 3041: Ziffer 1
                dw      020000000000     ; 3042: Ziffer 2
                dw      030000000000     ; 3043: Ziffer 3
                dw      040000000000     ; 3044: Ziffer 4
                dw      050000000000     ; 3045: Ziffer 5
                dw      060000000000     ; 3046: Ziffer 6
                dw      070000000000     ; 3047: Ziffer 7

; Fortsetzung nach Eingabe von ZWR (Zeichencode 012, ztab+012)
                equ     03052
zwr:            001     eing             ; 3052: AC löschen, Sprung zum Programmanfang 3000

; Fortsetzung nach Eingabe von Punkt (Zeichencode 033, ztab+033)
                equ     03073
                000     fortsetzung      ; 3073: Sprung nach 3004 (die Ziffern stehen schon richtig, keine Rückschiebung nötig)

                end

; Sollwerte von Hand hergeleitet (Eingabe 1 2 3 ZWR 7 6 5 4 3 2 1 0 4 5 6 Punkt). Je Ziffer d: Addieren von d mal 8 hoch 10 (Ziffer in der obersten Triade),
; dann drei zyklische Linksverschiebungen: die Ziffer rutscht von Bit 30 über den Rand (Bit 32 nach Bit 0) auf Bit 0 bis 2, alle älteren Ziffern rücken um eine Triade nach links.
;   Start 0000 -> 0001 -> 3052 (AC = 0) -> 3000. Ziffern 1 2 3: AC = 00000000001, 00000000012, 00000000123. ZWR: Sprung auf 3052, AC = 0.
;   Ziffer 7: 70000000000 -> 3 Rotationen -> 00000000007. Ziffer 6: 60000000007 -> 00000000076. Ziffer 5: 00000000765. Ziffer 4: 00000007654.
;   Ziffer 3: 00000076543. Ziffer 2: 00000765432. Ziffer 1: 00007654321. Ziffer 0: 00076543210. Ziffer 4: 00765432104. Ziffer 5: 07654321045.
;   Ziffer 6: 67654321045 -> 3 Rotationen -> 76543210456. Punkt: Sprung auf 3073 (ohne Verschiebung) -> 3004: speichern nach 7636, 3005 Diagnose, Stopp auf 3006, BZ = 3007.
;   Zellen: 3000 = 010 mit Adresse 3040, 3001 = 006 nach 3002, 3002 = 006 nach 3003, 3003 = 006 nach 3000, 3004 = 240 auf 7636, 3052 = 001 nach 3000, 3073 = 000 nach 3004.
;#PRUEFE-START
; BZ=3007 AC=76543210456 US=1
; 0000: 00004600030   # ANWAHL K1 (030 04600)
; 0001: 00003052000   # Sprung nach 3052
; 3000: 00003040010   # 010 ztab
; 3001: 00003002006   # 006 schieb2
; 3002: 00003003006   # 006 schieb3
; 3003: 00003000006   # 006 eing
; 3004: 00007636240   # 240 wort_erg
; 7636: 76543210456   # wort_erg: eingegebenes Wort
; 3040: 00000000000   # Ziffer 0
; 3041: 10000000000   # Ziffer 1
; 3047: 70000000000   # Ziffer 7
; 3052: 00003000001   # 001 eing
; 3073: 00003004000   # 000 fortsetzung
;#PRUEFE-ENDE
