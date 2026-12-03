; ok_mulmax.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Multiplikation mit dem groessten Betrag ohne Ueberlauf
; Rechnet a = Wort 2^32 - 1 und b = Z = 1 (Worte, Z = Wort / 2) mit fk_mul. Wort = (2^32 - 1) * 2 / 2 = 2^32 - 1 = 037777777777: das groesste Wort, noch kein Ueberlauf (z32 = 1).
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      037777777777          ; Zelle 0001: a (Wort 2^32 - 1)
wb:             dw      02          ; Zelle 0002: b (Z = 1)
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
; BZ=0013 US=1
; 0003: 37777777777   # Ergebnis 2^32 - 1
;#PRUEFE-ENDE
