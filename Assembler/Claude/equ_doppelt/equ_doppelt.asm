; equ_doppelt.asm - Probe zu Doku 3.3.12 (c82ass 1.03-013): mehrere equ * hintereinander erzeugen im Objektcode nur eine Adressmarke
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
                equ     03000            ; Adressmarke 3000 (wird geschrieben)
haupt:          equ     *                ; gleiche Adresse, keine zweite Marke im Objektcode
eins:           equ     *                ; gleiche Adresse, keine Marke
zwei:           equ     *                ; gleiche Adresse, keine Marke
                211     wert             ; Zelle 3000: AC := (wert)
                240     erg              ; Zelle 3001: (erg) := AC
                164     0001             ; Zelle 3002: Diagnoseausgabe (nur im Test)
                020     0                ; Zelle 3003: Halt
wert:           dw      017              ; Zelle 3004: Konstante
erg:            dw      0                ; Zelle 3005: Ergebnis
ende:           end

; Sollwerte von Hand hergeleitet: 017 wird nach erg kopiert, Halt auf 3003, BZ danach 3004.
;#PRUEFE-START
; BZ=3004 AC=00000000017 US=1
; 3005: 00000000017   # erg
;#PRUEFE-ENDE
