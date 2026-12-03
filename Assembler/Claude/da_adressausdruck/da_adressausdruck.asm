; da_adressausdruck.asm - da mit Adressausdruck: genau ein Adressanteil (c82ass 1.03-020, Doku 3.3.8)
; Zulaessig sind a+1, c-1, a-b+c und c-b+a+1 (Konstante dazu). Unzulaessig (Negativtest da_relativ_fehler): a+b, a-b, 0234.
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Hauptprogramm
a:              dw      0            ; Zelle 0001: Adresse 1
b:              dw      0            ; Zelle 0002: Adresse 2
c:              dw      0            ; Zelle 0003: Adresse 3
p1:             da      a+1          ; Zelle 0004: Adresse 2
p2:             da      c-1          ; Zelle 0005: Adresse 2
p3:             da      a-b+c        ; Zelle 0006: 1-2+3 = Adresse 2
p4:             da      c-b+a+1      ; Zelle 0007: 3-2+1+1 = Adresse 3
haupt:          020     0            ; Zelle 0010: Halt
ende:           end

; Sollwerte von Hand hergeleitet. da speichert die Adresse um 9 Bit nach links (Faktor 01000 oktal): Adresse 2 -> 02000, Adresse 3 -> 03000.
; Das Programm laeuft von 0000 nach 0010 und haelt dort; BZ steht danach auf 0011.
;#PRUEFE-START
; BZ=0011 US=1
; 0004: 00000002000   # p1 = da a+1
; 0005: 00000002000   # p2 = da c-1
; 0006: 00000002000   # p3 = da a-b+c
; 0007: 00000003000   # p4 = da c-b+a+1
;#PRUEFE-ENDE
