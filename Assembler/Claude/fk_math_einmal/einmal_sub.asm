; einmal_sub.asm - Test des Makros FK_MATH (Assembler/Sourcecode/c82ass.makros): Subtraktion zuerst, Einspruenge spaeter einzeln, mit Wiederholungen
; Die UP werden nur einmal erzeugt, auch wenn FK_MATH mehrfach und mit verschiedenen Parametern steht; die Wiederholungen erzeugen nichts
; (ein doppelter Code scheiterte schon an der doppelten Marke). Gegenprobe: einmal_vergleich.sh vergleicht .obj und .sym mit der Fassung ohne Wiederholungen.
; Rechnet a = 7 und b = 2 (dwf, ganze FIPS-Festkommazahl, Wort = 2 * Z): add 9, sub 5, mul 14, div 3,5; die Worte stehen von Hand hergeleitet im Pruefblock.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      016          ; Zelle 0001: a = 7 (Wort 14)
wb:             dw      04           ; Zelle 0002: b = 2 (Wort 4)
res_add:        dw      0            ; Ergebnis add
res_sub:        dw      0            ; Ergebnis sub
res_mul:        dw      0            ; Ergebnis mul
res_div:        dw      0            ; Ergebnis div
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)
haupt:          211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_add       ; Aufruf fk_add, Ergebnis im AC
                240     res_add      ; Ergebnis ablegen
                211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_sub       ; Aufruf fk_sub, Ergebnis im AC
                240     res_sub      ; Ergebnis ablegen
                211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_mul       ; Aufruf fk_mul, Ergebnis im AC
                240     res_mul      ; Ergebnis ablegen
                211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_div       ; Aufruf fk_div, Ergebnis im AC
                240     res_div      ; Ergebnis ablegen
                020     0            ; Halt
; ---- UP aus dem Makro FK_MATH, hinter dem Hauptprogramm (der Ablauf laeuft nicht hinein)
                FK_MATH sub       ; erster Aufruf: Einsprung fk_sub, gemeinsamer Teil
                FK_MATH div       ; Einsprung fk_div, Kern von mul/div
                FK_MATH sub       ; Wiederholung: nichts
                FK_MATH add       ; Einsprung fk_add
                FK_MATH div       ; Wiederholung: nichts
                FK_MATH mul       ; Einsprung fk_mul (Kern schon da)
                FK_MATH add       ; Wiederholung: nichts
                FK_MATH alle      ; Wiederholung: nichts
                FK_MATH mul       ; Wiederholung: nichts
ende:           end                  ; Ende

; Sollwerte von Hand hergeleitet (Wort = 2 * Z + z32): a = 7 (Wort 14), b = 2 (Wort 4): add Wort 18 = 022, sub Wort 10 = 012, mul Wort = 14 * 4 / 2 = 28 = 034 (Z = 14), div Wort = 2 * 14 / 4 = 7 = 07 (Z = 3, z32 = 1, also 3,5).
;#PRUEFE-START
; BZ=0040 US=1
; 0003: 00000000022   # add
; 0004: 00000000012   # sub
; 0005: 00000000034   # mul
; 0006: 00000000007   # div
;#PRUEFE-ENDE
