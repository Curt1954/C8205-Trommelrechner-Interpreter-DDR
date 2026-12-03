; ue_mul.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Multiplikation, Betrag des Ergebnisses 2^32: Ueberlauf
; Rechnet a = Z = 65536 und b = Z = 32768 (Worte 2^17 und 2^16, Z = Wort / 2) mit fk_mul. 65536 * 32768 = 2^31 > 2^31 - 1: der Betrag des Wortes erreicht 2^32.
; Die Maschine meldet den Ueberlauf beim Verdoppeln von a (a * 2^15 = 2^32), Halt beim naechsten Befehl.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      0400000          ; Zelle 0001: a (Z = 65536)
wb:             dw      0200000          ; Zelle 0002: b (Z = 32768)
res:            dw      0            ; Zelle 0003: Ergebnis
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)
haupt:          211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_mul      ; Aufruf fk_mul, Ergebnis im AC
                240     res          ; Ergebnis ablegen (bei Ueberlauf nicht erreicht)
                020     0            ; Halt
; ---- UP aus dem Makro FK_MATH, hinter dem Hauptprogramm (der Ablauf laeuft nicht hinein)
                FK_MATH alle         ; alle vier UP
ende:           end                  ; Ende
;#PRUEFE-START
; BZ=0216 AC=40000000000 FUE=1 US=0   # Halt wegen Ueberlauf in fk_mul (2^16 * 2^15)
;#PRUEFE-ENDE
