; obj_anfang_ohne_equ.asm - Anfangs-Relativadresse im .obj (ab c82ass 1.04-020): kein equ am Anfang.
; Die erste befehlszaehlerwirksame Anweisung ist der Sprung 000; abs (Zeile vor ihr) zaehlt nicht.
; Erwartet: die .obj beginnt mit der Adressmarke 20 0000 0000 (Lochbild 2000000000.), als stuende "equ *" am Anfang.
                start                ; Zaehlung beginnt bei 0000
eins:           abs     1            ; abs: nicht befehlszaehlerwirksam
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
wert:           dw      017          ; Zelle 0001: Konstante
erg:            dw      0            ; Zelle 0002: Ergebnis (initialisiert)
haupt:          211     wert         ; AC := (wert)   laden
                240     erg          ; (erg) := AC    speichern
                164     0001         ; Diagnoseausgabe (nur im Test)
                020     0            ; Halt
ende:           end

; Sollwerte von Hand hergeleitet: Zelle 0001 (017) wird nach Zelle 0002 kopiert; Halt auf 0006.
;#PRUEFE-START
; BZ=0007 AC=00000000017 US=1
; 0002: 00000000017   # erg
;#PRUEFE-ENDE
