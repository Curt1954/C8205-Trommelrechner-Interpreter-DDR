; zeitmodell_op.asm - ERZEUGT von gen/zeitmodell_op_gen.py (Aenderungen nur dort), Befehl 330: Dauer je Befehl in Abhaengigkeit vom Operandabstand d = 0..31 Sektoren.
; Messung: testscripte/grafik_messen_zeitmodell_op.sh; der Befehl auf Sektor j hat den Operanden auf Sektor 2j mod 32; Halt auf 0140.
;#TROMMEL=LEER
;#PROT STUFE=2
;#BZ=0000
;#TASTENFOLGE H R
                start                ; Zaehlung beginnt bei 0000
                000     ga           ; Zelle 0000: zur Befehlsfolge
                equ     0100         ; Sektor 0
ga:             330     o00          ; Sektor 00, Operand auf Sektor 00, Abstand 0
                330     o02          ; Sektor 01, Operand auf Sektor 02, Abstand 1
                330     o04          ; Sektor 02, Operand auf Sektor 04, Abstand 2
                330     o06          ; Sektor 03, Operand auf Sektor 06, Abstand 3
                330     o08          ; Sektor 04, Operand auf Sektor 08, Abstand 4
                330     o10          ; Sektor 05, Operand auf Sektor 10, Abstand 5
                330     o12          ; Sektor 06, Operand auf Sektor 12, Abstand 6
                330     o14          ; Sektor 07, Operand auf Sektor 14, Abstand 7
                330     o16          ; Sektor 08, Operand auf Sektor 16, Abstand 8
                330     o18          ; Sektor 09, Operand auf Sektor 18, Abstand 9
                330     o20          ; Sektor 10, Operand auf Sektor 20, Abstand 10
                330     o22          ; Sektor 11, Operand auf Sektor 22, Abstand 11
                330     o24          ; Sektor 12, Operand auf Sektor 24, Abstand 12
                330     o26          ; Sektor 13, Operand auf Sektor 26, Abstand 13
                330     o28          ; Sektor 14, Operand auf Sektor 28, Abstand 14
                330     o30          ; Sektor 15, Operand auf Sektor 30, Abstand 15
                330     o00          ; Sektor 16, Operand auf Sektor 00, Abstand 16
                330     o02          ; Sektor 17, Operand auf Sektor 02, Abstand 17
                330     o04          ; Sektor 18, Operand auf Sektor 04, Abstand 18
                330     o06          ; Sektor 19, Operand auf Sektor 06, Abstand 19
                330     o08          ; Sektor 20, Operand auf Sektor 08, Abstand 20
                330     o10          ; Sektor 21, Operand auf Sektor 10, Abstand 21
                330     o12          ; Sektor 22, Operand auf Sektor 12, Abstand 22
                330     o14          ; Sektor 23, Operand auf Sektor 14, Abstand 23
                330     o16          ; Sektor 24, Operand auf Sektor 16, Abstand 24
                330     o18          ; Sektor 25, Operand auf Sektor 18, Abstand 25
                330     o20          ; Sektor 26, Operand auf Sektor 20, Abstand 26
                330     o22          ; Sektor 27, Operand auf Sektor 22, Abstand 27
                330     o24          ; Sektor 28, Operand auf Sektor 24, Abstand 28
                330     o26          ; Sektor 29, Operand auf Sektor 26, Abstand 29
                330     o28          ; Sektor 30, Operand auf Sektor 28, Abstand 30
                330     o30          ; Sektor 31, Operand auf Sektor 30, Abstand 31
                020     0            ; Halt
                equ     0200         ; Operandzellen, Sektor = Adresse mod 32
                equ     0200         ; Sektor 00
o00:            dw      0
                equ     0202         ; Sektor 02
o02:            dw      0
                equ     0204         ; Sektor 04
o04:            dw      0
                equ     0206         ; Sektor 06
o06:            dw      0
                equ     0210         ; Sektor 08
o08:            dw      0
                equ     0212         ; Sektor 10
o10:            dw      0
                equ     0214         ; Sektor 12
o12:            dw      0
                equ     0216         ; Sektor 14
o14:            dw      0
                equ     0220         ; Sektor 16
o16:            dw      0
                equ     0222         ; Sektor 18
o18:            dw      0
                equ     0224         ; Sektor 20
o20:            dw      0
                equ     0226         ; Sektor 22
o22:            dw      0
                equ     0230         ; Sektor 24
o24:            dw      0
                equ     0232         ; Sektor 26
o26:            dw      0
                equ     0234         ; Sektor 28
o28:            dw      0
                equ     0236         ; Sektor 30
o30:            dw      0
ende:           end

; Sollwerte: 32 Befehle auf Nullzellen, Halt auf 0140, BZ=0141, AC=0.
;#PRUEFE-START
; BZ=0141 AC=00000000000 US=1
;#PRUEFE-ENDE
