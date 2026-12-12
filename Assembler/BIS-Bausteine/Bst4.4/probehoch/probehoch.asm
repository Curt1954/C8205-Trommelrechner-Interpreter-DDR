; probehoch.asm - Probe: werden die Bits 21 bis 32 eines Befehlsworts beim Ausfuehren ignoriert? (Stand 05.12.2026)
                start                    ; Zaehlung beginnt bei 0000
                000     anf              ; Zelle 0000: Sprung zum Anfang
                equ     0020             ; Anfang des Programms
anf:            211     w                ; AC := Wort mit Sprung 000 fin und hohen Bits 26 bis 32 gesetzt (wie AC nach 520 mit Einheit 2^25)
                240     zelle            ; als Befehl ablegen
                000     zelle            ; ausfuehren: wenn die hohen Bits ignoriert werden, Sprung nach fin
                000     fehl             ; (nicht erreicht)
zelle:          dw      0                ; Befehlszelle (Laufzeit)
fin:            211     marke            ; Marke laden
                240     erg              ; erg := Marke (nur erreicht, wenn der Sprung klappt)
                020     0                ; Halt
fehl:           020     0                ; Halt bei Fehler
marke:          dw      0123
erg:            dw      0
w:              dw      077400025000
ende:           end

; Sollwerte: erg = marke = 0123 nur wenn der Sprung trotz gesetzter Bits 26 bis 32 nach fin fuehrt; Halt auf 0027 (BZ = 0030)
;#PRUEFE-START
; BZ=0030 US=1
; 0032: 00000000123   # erg
;#PRUEFE-ENDE
