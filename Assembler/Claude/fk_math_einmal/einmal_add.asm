; einmal_add.asm - Test des Makros FK_MATH (Assembler/Sourcecode/c82ass.makros): nur fk_add: weder Subtraktion noch Multiplikation noch Division im Speicher
; Die UP werden nur einmal erzeugt, auch wenn FK_MATH mehrfach und mit verschiedenen Parametern steht; die Wiederholungen erzeugen nichts
; (ein doppelter Code scheiterte schon an der doppelten Marke). Gegenprobe: einmal_vergleich.sh vergleicht .obj und .sym mit der Fassung ohne Wiederholungen.
; Rechnet a = 7 und b = 2 (dwf, ganze FIPS-Festkommazahl, Wort = 2 * Z): add 9, sub 5, mul 14, div 3,5; die Worte stehen von Hand hergeleitet im Pruefblock.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung ueber die Daten zum Hauptprogramm
wa:             dw      016          ; Zelle 0001: a = 7 (Wort 14)
wb:             dw      04           ; Zelle 0002: b = 2 (Wort 4)
res_add:        dw      0            ; Ergebnis add
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)
haupt:          211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     fk_add       ; Aufruf fk_add, Ergebnis im AC
                240     res_add      ; Ergebnis ablegen
                020     0            ; Halt
; ---- UP aus dem Makro FK_MATH, hinter dem Hauptprogramm (der Ablauf laeuft nicht hinein)
                FK_MATH add       ; erster Aufruf: Einsprung fk_add, gemeinsamer Teil
                FK_MATH add       ; Wiederholung: nichts
                FK_MATH add       ; Wiederholung: nichts
ende:           end                  ; Ende

; Sollwerte von Hand hergeleitet (Wort = 2 * Z + z32): a = 7 (Wort 14), b = 2 (Wort 4): add Wort 18 = 022, sub Wort 10 = 012, mul Wort = 14 * 4 / 2 = 28 = 034 (Z = 14), div Wort = 2 * 14 / 4 = 7 = 07 (Z = 3, z32 = 1, also 3,5).
;#PRUEFE-START
; BZ=0013 US=1
; 0003: 00000000022   # add
;#PRUEFE-ENDE
