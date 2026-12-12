; zeitmodell_sektor.asm - Messprogramm: Takte je Einzelbefehl 211 in aufsteigender Adressfolge, je nach Sektor des Operanden.
; Prueft das Zeitmodell (Aufgabe 118): Befehl auf Sektor s kostet 5 Takte bei Operand auf s+26 oder s+7, sonst 37. Messung: testscripte/grafik_messen_zeitmodell.sh
; Gruppe A (0100..0107): Operand auf s+26; Gruppe B (0110..0117): Operand auf s+7; Gruppe C (0120..0127): Operand auf s+10 (falsch). Halt auf 0130.
;#TROMMEL=LEER
;#PROT STUFE=2
;#BZ=0000
;#TASTENFOLGE H R
                start                ; Zaehlung beginnt bei 0000
                000     ga           ; Zelle 0000: zur Gruppe A
                equ     0100         ; Gruppe A beginnt auf Sektor 0
ga:             211     o26          ; Sektor 00, Operand auf Sektor 26 (Gruppe A)
                211     o27          ; Sektor 01, Operand auf Sektor 27 (Gruppe A)
                211     o28          ; Sektor 02, Operand auf Sektor 28 (Gruppe A)
                211     o29          ; Sektor 03, Operand auf Sektor 29 (Gruppe A)
                211     o30          ; Sektor 04, Operand auf Sektor 30 (Gruppe A)
                211     o31          ; Sektor 05, Operand auf Sektor 31 (Gruppe A)
                211     o00          ; Sektor 06, Operand auf Sektor 00 (Gruppe A)
                211     o01          ; Sektor 07, Operand auf Sektor 01 (Gruppe A)
                211     o15          ; Sektor 08, Operand auf Sektor 15 (Gruppe B)
                211     o16          ; Sektor 09, Operand auf Sektor 16 (Gruppe B)
                211     o17          ; Sektor 10, Operand auf Sektor 17 (Gruppe B)
                211     o18          ; Sektor 11, Operand auf Sektor 18 (Gruppe B)
                211     o19          ; Sektor 12, Operand auf Sektor 19 (Gruppe B)
                211     o20          ; Sektor 13, Operand auf Sektor 20 (Gruppe B)
                211     o21          ; Sektor 14, Operand auf Sektor 21 (Gruppe B)
                211     o22          ; Sektor 15, Operand auf Sektor 22 (Gruppe B)
                211     o26          ; Sektor 16, Operand auf Sektor 26 (Gruppe C)
                211     o27          ; Sektor 17, Operand auf Sektor 27 (Gruppe C)
                211     o28          ; Sektor 18, Operand auf Sektor 28 (Gruppe C)
                211     o29          ; Sektor 19, Operand auf Sektor 29 (Gruppe C)
                211     o30          ; Sektor 20, Operand auf Sektor 30 (Gruppe C)
                211     o31          ; Sektor 21, Operand auf Sektor 31 (Gruppe C)
                211     o00          ; Sektor 22, Operand auf Sektor 00 (Gruppe C)
                211     o01          ; Sektor 23, Operand auf Sektor 01 (Gruppe C)
                020     0            ; Halt
                equ     0200         ; Operandzellen, Sektor = Adresse mod 32
                equ     0200         ; Sektor 00
o00:            dw      0
                equ     0201         ; Sektor 01
o01:            dw      0
                equ     0217         ; Sektor 15
o15:            dw      0
                equ     0220         ; Sektor 16
o16:            dw      0
                equ     0221         ; Sektor 17
o17:            dw      0
                equ     0222         ; Sektor 18
o18:            dw      0
                equ     0223         ; Sektor 19
o19:            dw      0
                equ     0224         ; Sektor 20
o20:            dw      0
                equ     0225         ; Sektor 21
o21:            dw      0
                equ     0226         ; Sektor 22
o22:            dw      0
                equ     0232         ; Sektor 26
o26:            dw      0
                equ     0233         ; Sektor 27
o27:            dw      0
                equ     0234         ; Sektor 28
o28:            dw      0
                equ     0235         ; Sektor 29
o29:            dw      0
                equ     0236         ; Sektor 30
o30:            dw      0
                equ     0237         ; Sektor 31
o31:            dw      0
ende:           end

; Sollwerte: 24 Ladebefehle von Nullzellen, Halt auf 0130, BZ=0131, AC=0.
;#PRUEFE-START
; BZ=0131 AC=00000000000 US=1
;#PRUEFE-ENDE
