; verschiebegrenze.asm - Pragma ;#VERSCHIEBEGRENZE=07540: obere Grenze der verschobenen RELOC-Bloecke (Assemblerdokumentation 3.3.16, ab c82ass 1.04-018)
;#VERSCHIEBEGRENZE=07540
; Block A: RELOC-ALL equ100, 050 Zellen. Ohne Grenze laege er bei 07500 bis 07547 und ueberdeckte 07540 bis 07547; mit Grenze 07540: Anfang 07400, Luecke 07450 bis 07477.
; Block B: RELOC-ALL equ40, 3 Zellen: Anfang darunter, 07340 (07400 - 3 = 07375, abgerundet auf Vielfaches von 040).
; Block C: RELOC-ALL ohne equ, 5 Zellen: kommt in die Luecke von A, 07450.
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
erg:            dw      0                ; Zelle 0001: Ergebnis
haupt:          211     a1               ; Zelle 0002: AC := (a1), Block A
                210     b1               ; Zelle 0003: AC := AC + (b1), Block B
                210     c1               ; Zelle 0004: AC := AC + (c1), Block C
                240     erg              ; Zelle 0005: (erg) := AC
                020     0                ; Zelle 0006: Halt
                begin   RELOC-ALL        ; Block A: Gruppe 1
                equ100  *                ; Ausrichtung auf 0100
a1:             dw      1                ; erste Zelle von Block A
                db      047              ; zusammen 050 Zellen
                bend                     ; Ende Block A
                begin   RELOC-ALL        ; Block B: Gruppe 2
                equ40   *                ; Ausrichtung auf 040
b1:             dw      2                ; erste Zelle von Block B
                db      2                ; zusammen 3 Zellen
                bend                     ; Ende Block B
                begin   RELOC-ALL        ; Block C: Gruppe 4, ohne Ausrichtung
c1:             dw      4                ; erste Zelle von Block C
                db      4                ; zusammen 5 Zellen
                bend                     ; Ende Block C
ende:           end

; Sollwerte von Hand hergeleitet: Grenze 07540. A: 07540 - 050 = 07470, abgerundet auf ein Vielfaches von 0100: 07400.
; A belegt 07400 bis 07447, Luecke 07450 bis 07477 (r = 0100). B: 07400 - 3 = 07375, abgerundet auf Vielfaches von 040 = 07340. C (5 Zellen) in die Luecke von A: 07450.
; Summe a1 + b1 + c1 = 1 + 2 + 4 = 7. Halt auf 0006, BZ = 0007.
;#PRUEFE-START
; BZ=0007 AC=00000000007 US=1
; 0001: 00000000007   # erg
; 7400: 00000000001   # a1, Anfang Block A
; 7340: 00000000002   # b1, Anfang Block B
; 7450: 00000000004   # c1, Anfang Block C (in der Luecke von A)
;#PRUEFE-ENDE
