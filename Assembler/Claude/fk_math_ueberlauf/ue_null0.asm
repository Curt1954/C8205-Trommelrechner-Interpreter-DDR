; ue_null0.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Division 0 / 0: kuenstlicher Ueberlauf (D2)
; Rechnet a = Z = 0 und b = Z = 0 (Worte, Z = Wort / 2) mit fk_div. Division durch 0 (auch 0/0) ist ein kuenstlicher Ueberlauf (AC := 2^32 - 1, + 1), Halt beim naechsten Befehl.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      0          ; Zelle 0001: a (Z = 0)
wb:             dw      0          ; Zelle 0002: b (Z = 0)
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
; BZ=0156 AC=40000000000 FUE=1 US=0   # Halt im kuenstlichen Ueberlauf von fk_div
;#PRUEFE-ENDE
