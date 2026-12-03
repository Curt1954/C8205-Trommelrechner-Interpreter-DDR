; katf.asm - Test der Anweisung katf (FIPS-Text, Doku 3.3.21): Beispiele der Doku, Zellen oktal
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
t1:             katf    $ingbd$inkb4a ; Zellen 0001, 0002: Beispiel D4a der FIPS-Quelle, Ende in neuem Wort
t2:             katf    ab           ; Zelle 0003: zwei Zeichen, Rest 77 und 00
t3:             katf    a            ; Zelle 0004: ein Zeichen
t4:             katf    abcd         ; Zelle 0005: vier Zeichen, 77 in der letzten Stelle
t5:             katf    hallo        ; Zellen 0006, 0007: volles Wort, danach 77-Wort
t6:             katf    hallo welt   ; Zellen 0010 bis 0012: drei Wörter
t7:             katf    x$ingb=$inkb1$wrzl ; Zellen 0013, 0014: Marken und Gleichheitszeichen
haupt:          020     0            ; Zelle 0015: Halt
ende:           end

; Sollwerte von Hand hergeleitet (Codes: a=021 b=022 c=023 d=024 h=030 l=043 o=046 w=066 e=025 t=063 x=067, Ende 77).
; Halt auf 0015, BZ danach 0016.
;#PRUEFE-START
; BZ=0016 US=1
; 0001: 03724570421   # t1 erstes Wort: $ingb=037 d=024 $inkb=057 4=04 a=021
; 0002: 07700000000   # t1 Endewort
; 0003: 02122770000   # t2: a b 77 00 00
; 0004: 02177000000   # t3: a 77 00 00 00
; 0005: 02122232477   # t4: a b c d 77
; 0006: 03021434346   # t5: h a l l o
; 0007: 07700000000   # t5 Endewort
; 0010: 03021434346   # t6 Wort 1: hallo
; 0011: 01266254363   # t6 Wort 2: Leerzeichen w e l t = 012 066 025 043 063
; 0012: 07700000000   # t6 Endewort
; 0013: 06737205701   # t7 Wort 1: x $ingb = $inkb 1
; 0014: 03277000000   # t7 Wort 2: $wrzl 77 00 00 00
;#PRUEFE-ENDE
