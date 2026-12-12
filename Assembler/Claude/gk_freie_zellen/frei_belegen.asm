; frei_belegen.asm -- Test: freie Zellen im Fenster der Division (GK_MATH_DIV, Fenster ab gkm_dvw) mit eigenen Zellen belegen.
; Zweck: Man weiss danach, dass ein Programm die Luecken des zeitoptimierten Divisionsfensters mit Daten und kurzem Code belegen kann,
;   ohne dass die Division falsch rechnet oder der Assembler eine Doppelbelegung meldet. Die freien Versaetze nennt
;   testscripte/makro_freie_zellen.py --makro GK_MATH_DIV <n>.dmp <n>.sym (Lauf 0011..0014, Zellen 0041, 0051, 0053).
; Ablauf: 3/2 (dwg) wird mit gk_div gerechnet, das Ergebnis liegt in der freien Zelle fz_f; danach springt das Hauptprogramm in den Code
;   in den freien Zellen 0011..0014 (AC := d, AC := AC + d, e := AC, Sprung zurueck), dort liegen auch d (0041) und e (0051).
;#TROMMEL=LEER
;#BZ=1777
;#TASTENFOLGE H M+ E M- R
; Start bei 02000 (E zaehlt 1 dazu); Halt auf 02010, BZ danach 02011.
                start                ; Zaehlung beginnt bei 0000 (relativ): Fenster ab 0000, Hauptprogramm ab 02000
                GK_MATH div          ; gk_div, Fenster ab gkm_dvw (Ladeadresse 0, damit auf 040-Grenze)

; ---- eigene Zellen in den freien Versaetzen des Fensters (relativ zu gkm_dvw)
$SET            fz_lage 0           ; Ausloeser: $CALCO in Quelltextzeilen wird nur gewertet, wenn irgendwo eine Zeile mit $ am Zeilenanfang steht (Assemblerdokumentation 3.3.14)
                equ     $CALCO(adr(gkm_dvw)+0011)   ; frei: Lauf 0011..0014 (vier Zellen), hier Code
fz_code:        211     fz_d         ; AC := d
                210     fz_d         ; AC := d + d
                240     fz_e         ; e := 2 d
                000     haupt_w      ; zurueck ins Hauptprogramm
                equ     $CALCO(adr(gkm_dvw)+0041)   ; frei: einzelne Zelle (Sektor 01)
fz_d:           dw      021          ; Konstante d = 17
                equ     $CALCO(adr(gkm_dvw)+0051)   ; frei: einzelne Zelle (Sektor 11)
fz_e:           dw      0            ; Ergebnis des Codes (2 d)
                equ     $CALCO(adr(gkm_dvw)+0053)   ; frei: einzelne Zelle (Sektor 13)
fz_f:           dw      0            ; Ergebnis der Division 3 / 2

                equ     02000        ; Hauptprogramm (Testhauptprogramm)
haupt:          211     wa           ; AC := a
                240     r1           ; R1 := a
                211     wb           ; AC := b
                240     r2           ; R2 := b
                025     gk_div       ; AC := a / b
                240     fz_f         ; Ergebnis in die freie Zelle
                000     fz_code      ; Code in den freien Zellen ausfuehren
haupt_w:        211     fz_e         ; AC := 2 d
                020     0            ; Halt (BZ danach 02011)
wa:             dw      021300000000 ; a = 3
wb:             dw      021200000000 ; b = 2
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)
ende:           end                  ; Ende

; Sollwerte von Hand hergeleitet: a = 3/4*2^2, b = 1/2*2^2, Wort = (e+32)*2^26 + M; 3/2 = 3/4*2^1 gibt 20700000000 (wie einmal_mix, Zelle div).
; d = 021, 2 d = 042 (Code in den freien Zellen), Halt auf 02010, also BZ = 02011.
;#PRUEFE-START
; BZ=2011 AC=00000000042 US=1
; 0041: 00000000021   # fz_d
; 0051: 00000000042   # fz_e
; 0053: 20700000000   # fz_f
;#PRUEFE-ENDE
