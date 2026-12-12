; ue_div.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Division, Quotient 2^32 und mehr: Ueberlauf
; Rechnet a = Z = 2^31 - 1 und b = Z = 0,5 (Worte, Z = Wort / 2) mit fk_div. (2^31 - 1) / 0,5 = 2^32 - 2 als Z, als Wort 2 * Betrag a / Betrag b = 2 * (2^32 - 2) = 2^33 - 4 >= 2^32: Ueberlauf beim Verdoppeln des Quotienten y.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      037777777776          ; Zelle 0001: a (Z = 2^31 - 1)
wb:             dw      01          ; Zelle 0002: b (Z = 0,5)
res:            dw      0            ; Zelle 0003: Ergebnis
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)
haupt:          211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_div      ; Aufruf fk_div, Ergebnis im AC
                240     res          ; Ergebnis ablegen (bei Ueberlauf nicht erreicht)
                020     0            ; Halt
; ---- UP aus dem Makro FK_MATH, hinter dem Hauptprogramm (der Ablauf laeuft nicht hinein)
                FK_MATH alle         ; alle vier UP
ende:           end                  ; Ende
;#PRUEFE-START
; BZ=0166 AC=40000000000 FUE=1 US=0   # Halt wegen Ueberlauf in fk_div (Quotient >= 2^32, nach der Schleife in fkm_fue)
;#PRUEFE-ENDE
