; optimierer_sperre.asm - Probe zu Doku 5.1 (gesperrt ab 07600, c82ass 1.03-012): Das Literal #7 darf nicht in den
; Sprungbereich 07600 bis 07633 des spa auf der Arbeitsspur verlegt werden, es bleibt im Literalbereich hinter end.
                start                    ; Zaehlung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Hauptprogramm
haupt:          211     #7               ; Zelle 0001: AC := 7 (Literal, vom Optimierer nicht nach 07600 bis 07633 verlegt)
                240     erg              ; Zelle 0002: (erg) := AC
                164     0001             ; Zelle 0003: Diagnoseausgabe (nur im Test)
                020     0                ; Zelle 0004: Halt
                equ     07600            ; Arbeitsspur
erg:            spa     034              ; Zaehler springt vorwaerts von 07600 auf 07634; 07600 bis 07633 bleiben unbenutzt
                db      1                ; Zelle 07634: Ergebnis (wird beschrieben)
ende:           end                      ; Literal l0001 steht hinter dem Programm auf 07635

; Sollwerte von Hand hergeleitet: Das Literal 7 wird geladen und nach erg (07634) gespeichert, Halt auf 0004, BZ danach 0005.
;#PRUEFE-START
; BZ=0005 AC=00000000007 US=1
; 7634: 00000000007   # erg
; 7600: 00000000000   # gesperrte Zelle bleibt leer
;#PRUEFE-ENDE
