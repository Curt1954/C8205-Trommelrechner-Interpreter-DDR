; ue_lo.asm - Test von FK_MATH (ganze FIPS-Festkommazahl, Wort = 2 * Z + z32): Multiplikation mit Z = -2^31: Ueberlauf (D5)
; Rechnet a = Z = -2^31 und b = Z = 2 (Worte, Z = Wort / 2) mit fk_mul. Der Operand Z = -2^31 (Wort 040000000000) ist bei mul und div (ausser mit 0) ein Ueberlauf: schon die Betragsbildung (221) laeuft ueber.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      040000000000          ; Zelle 0001: a (Z = -2^31)
wb:             dw      04          ; Zelle 0002: b (Z = 2)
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
; BZ=0061 AC=40000000000 FUE=1 US=0   # Halt wegen Ueberlauf bei der Betragsbildung von a
;#PRUEFE-ENDE
