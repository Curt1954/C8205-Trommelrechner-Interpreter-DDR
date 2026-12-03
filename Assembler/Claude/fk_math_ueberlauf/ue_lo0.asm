; ue_lo0.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Multiplikation mit 0 und Z = -2^31: Ergebnis 0 (D4), kein Ueberlauf
; Rechnet a = Z = -2^31 und b = Z = 0 (Worte, Z = Wort / 2) mit fk_mul. Wort 0 * b = 0 auch mit dem Operanden Z = -2^31 (die Null wird vor der Betragsbildung erkannt).
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      040000000000          ; Zelle 0001: a (Z = -2^31)
wb:             dw      0          ; Zelle 0002: b (Z = 0)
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
; 0003: 00000000000   # Ergebnis 0
;#PRUEFE-ENDE
