; kette520.asm - Ladetest der Stufenkette mit Befehl 520 (B 4.4, ohne Parameterlogik: immer 10 Ziffern d9 bis d0) - erzeugt von gen/kette520_gen.py, nicht von Hand aendern
; Spurplan: S0A = 3, S0B = 18, Stufen b0..b9 auf den Sektoren [12, 27, 25, 8, 6, 21, 19, 2, 0, 15]
;#PROT STUFE=2
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/kette520
                start                    ; Zaehlung beginnt bei 0000
                000     anf              ; Zelle 0000: Sprung zum Anfang
                equ     0100             ; Daten: Betraege und Rueckkehrworte
z0:           dwf     0                       ; Zahl Z = 0 (Wort = 2 * Z)
z1:           dwf     1                       ; Zahl Z = 1 (Wort = 2 * Z)
z2:           dwf     9                       ; Zahl Z = 9 (Wort = 2 * Z)
z3:           dwf     10                      ; Zahl Z = 10 (Wort = 2 * Z)
z4:           dwf     123456789               ; Zahl Z = 123456789 (Wort = 2 * Z)
z5:           dwf     2147483647              ; Zahl Z = 2147483647 (Wort = 2 * Z)
z6:           dwf     1000000000              ; Zahl Z = 1000000000 (Wort = 2 * Z)
z7:           dwf     2000000000              ; Zahl Z = 2000000000 (Wort = 2 * Z)
z8:           dwf     100200300               ; Zahl Z = 100200300 (Wort = 2 * Z)
z9:           dwf     999999999               ; Zahl Z = 999999999 (Wort = 2 * Z)
z10:          dwf     20                      ; Zahl Z = 20 (Wort = 2 * Z)
z11:          dwf     1999999999              ; Zahl Z = 1999999999 (Wort = 2 * Z)
z12:          dwf     617283945               ; Zahl Z = 617283945 (Wort = 2 * Z)
w0:          000     r0                 ; Rueckkehrwort: Sprung nach r0 (Ende der Kette)
w1:          000     r1                 ; Rueckkehrwort: Sprung nach r1 (Ende der Kette)
w2:          000     r2                 ; Rueckkehrwort: Sprung nach r2 (Ende der Kette)
w3:          000     r3                 ; Rueckkehrwort: Sprung nach r3 (Ende der Kette)
w4:          000     r4                 ; Rueckkehrwort: Sprung nach r4 (Ende der Kette)
w5:          000     r5                 ; Rueckkehrwort: Sprung nach r5 (Ende der Kette)
w6:          000     r6                 ; Rueckkehrwort: Sprung nach r6 (Ende der Kette)
w7:          000     r7                 ; Rueckkehrwort: Sprung nach r7 (Ende der Kette)
w8:          000     r8                 ; Rueckkehrwort: Sprung nach r8 (Ende der Kette)
w9:          000     r9                 ; Rueckkehrwort: Sprung nach r9 (Ende der Kette)
w10:         000     r10                 ; Rueckkehrwort: Sprung nach r10 (Ende der Kette)
w11:         000     r11                 ; Rueckkehrwort: Sprung nach r11 (Ende der Kette)
w12:         000     r12                 ; Rueckkehrwort: Sprung nach r12 (Ende der Kette)
                equ     0200             ; Programm
anf:            030     04500            ; K2 (Schreibwerk) anwaehlen
                211     w0              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r0
                211     z0              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r0:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w1              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r1
                211     z1              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r1:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w2              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r2
                211     z2              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r2:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w3              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r3
                211     z3              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r3:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w4              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r4
                211     z4              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r4:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w5              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r5
                211     z5              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r5:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w6              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r6
                211     z6              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r6:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w7              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r7
                211     z7              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r7:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w8              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r8
                211     z8              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r8:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w9              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r9
                211     z9              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r9:          030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w10              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r10
                211     z10              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r10:         030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w11              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r11
                211     z11              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r11:         030     02720            ; Zeilenschaltung (dz $wrzl)
                211     w12              ; AC := Rueckkehrwort
                240     j9               ; J9 patchen: Ende der Kette fuehrt nach r12
                211     z12              ; AC := Betrag
                000     b0               ; Sprung in die Stufe 0
r12:         030     02720            ; Zeilenschaltung (dz $wrzl)
fin:            020     0                ; Halt
                equ     0400             ; Adresse 0400
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 6 von 11)
t0:             dwf     2000000000                     ; Konstante 2p der Stufe 0 (Wort = 4 * 10^9)
                equ     0403             ; Adresse 0403
a0:             dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 0 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 5 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 10 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 4 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 9 von 11)
                equ     0412             ; Adresse 0412
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 3 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 8 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 2 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 7 von 11)
t1:             dwf     200000000                      ; Konstante 2p der Stufe 1 (Wort = 4 * 10^8)
                equ     0420             ; Adresse 0420
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 1 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 6 von 11)
a1:             dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 0 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 5 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 10 von 11)
                equ     0427             ; Adresse 0427
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 4 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 9 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 3 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 8 von 11)
                equ     0435             ; Adresse 0435
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 2 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 7 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 1 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 6 von 11)
t2:             dwf     20000000                       ; Konstante 2p der Stufe 2 (Wort = 4 * 10^7)
                equ     0443             ; Adresse 0443
a2:             dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 0 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 5 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 10 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 4 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 9 von 11)
                equ     0452             ; Adresse 0452
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 3 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 8 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 2 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 7 von 11)
t3:             dwf     2000000                        ; Konstante 2p der Stufe 3 (Wort = 4 * 10^6)
                equ     0460             ; Adresse 0460
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 1 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 6 von 11)
a3:             dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 0 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 5 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 10 von 11)
                equ     0467             ; Adresse 0467
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 4 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 9 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 3 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 8 von 11)
                equ     0475             ; Adresse 0475
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 2 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 7 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 1 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 6 von 11)
t4:             dwf     200000                         ; Konstante 2p der Stufe 4 (Wort = 4 * 10^5)
                equ     0503             ; Adresse 0503
a4:             dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 0 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 5 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 10 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 4 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 9 von 11)
                equ     0512             ; Adresse 0512
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 3 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 8 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 2 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 7 von 11)
t5:             dwf     20000                          ; Konstante 2p der Stufe 5 (Wort = 4 * 10^4)
                equ     0520             ; Adresse 0520
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 1 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 6 von 11)
a5:             dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 0 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 5 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 10 von 11)
                equ     0527             ; Adresse 0527
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 4 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 9 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 3 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 8 von 11)
                equ     0535             ; Adresse 0535
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 2 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 7 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 1 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 6 von 11)
t6:             dwf     2000                           ; Konstante 2p der Stufe 6 (Wort = 4 * 10^3)
                equ     0543             ; Adresse 0543
a6:             dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 0 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 5 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 10 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 4 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 9 von 11)
                equ     0552             ; Adresse 0552
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 3 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 8 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 2 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 7 von 11)
t7:             dwf     200                            ; Konstante 2p der Stufe 7 (Wort = 4 * 10^2)
                equ     0560             ; Adresse 0560
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 1 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 6 von 11)
a7:             dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 0 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 5 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 10 von 11)
                equ     0567             ; Adresse 0567
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 4 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 9 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 3 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 8 von 11)
                equ     0575             ; Adresse 0575
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 2 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 7 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 1 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 6 von 11)
t8:             dwf     20                             ; Konstante 2p der Stufe 8 (Wort = 4 * 10^1)
                equ     0603             ; Adresse 0603
a8:             dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 0 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 5 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 10 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 4 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 9 von 11)
                equ     0612             ; Adresse 0612
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 3 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 8 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 2 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 7 von 11)
t9:             dwf     2                              ; Konstante 2p der Stufe 9 (Wort = 4 * 10^0)
                equ     0620             ; Adresse 0620
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 1 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 6 von 11)
a9:             dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 0 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 5 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 10 von 11)
                equ     0627             ; Adresse 0627
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 4 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 9 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 3 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 8 von 11)
                equ     0635             ; Adresse 0635
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 2 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 7 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 1 von 11)
b8:             520     a8                             ; Stufe 8: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t8                             ; Rest herstellen: AC := AC + 2p
j8:             000     b9                             ; J8: Sprung zur Stufe 9 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      020030                         ; Blatt Ziffer 2: 030 <Ziffer> (Sektor 4, Position 20)
                dw      070030                         ; Blatt Ziffer 7: 030 <Ziffer> (Sektor 5, Position 25)
b4:             520     a4                             ; Stufe 4: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t4                             ; Rest herstellen: AC := AC + 2p
j4:             000     b5                             ; J4: Sprung zur Stufe 5 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      0200030                        ; Blatt Ziffer 0: 030 <Ziffer> (Sektor 10, Position 18)
                dw      0250030                        ; Blatt Ziffer 5: 030 <Ziffer> (Sektor 11, Position 23)
b0:             520     a0                             ; Stufe 0: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t0                             ; Rest herstellen: AC := AC + 2p
j0:             000     b1                             ; J0: Sprung zur Stufe 1 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0661             ; Adresse 0661
                dw      0230030                        ; Blatt Ziffer 3: 030 <Ziffer> (Sektor 17, Position 21)
                dw      0100030                        ; Blatt Ziffer 8: 030 <Ziffer> (Sektor 18, Position 26)
b6:             520     a6                             ; Stufe 6: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t6                             ; Rest herstellen: AC := AC + 2p
j6:             000     b7                             ; J6: Sprung zur Stufe 7 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      010030                         ; Blatt Ziffer 1: 030 <Ziffer> (Sektor 23, Position 19)
                dw      0260030                        ; Blatt Ziffer 6: 030 <Ziffer> (Sektor 24, Position 24)
b2:             520     a2                             ; Stufe 2: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t2                             ; Rest herstellen: AC := AC + 2p
j2:             000     b3                             ; J2: Sprung zur Stufe 3 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0676             ; Adresse 0676
                dw      040030                         ; Blatt Ziffer 4: 030 <Ziffer> (Sektor 30, Position 22)
                dw      0310030                        ; Blatt Ziffer 9: 030 <Ziffer> (Sektor 31, Position 27)
                dw      0230030                        ; Blatt Ziffer 3: 030 <Ziffer> (Sektor 0, Position 0)
                dw      0100030                        ; Blatt Ziffer 8: 030 <Ziffer> (Sektor 1, Position 5)
b7:             520     a7                             ; Stufe 7: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t7                             ; Rest herstellen: AC := AC + 2p
j7:             000     b8                             ; J7: Sprung zur Stufe 8 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      010030                         ; Blatt Ziffer 1: 030 <Ziffer> (Sektor 6, Position 30)
                dw      0260030                        ; Blatt Ziffer 6: 030 <Ziffer> (Sektor 7, Position 3)
b3:             520     a3                             ; Stufe 3: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t3                             ; Rest herstellen: AC := AC + 2p
j3:             000     b4                             ; J3: Sprung zur Stufe 4 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0715             ; Adresse 0715
                dw      040030                         ; Blatt Ziffer 4: 030 <Ziffer> (Sektor 13, Position 1)
                dw      0310030                        ; Blatt Ziffer 9: 030 <Ziffer> (Sektor 14, Position 6)
b9:             520     a9                             ; Stufe 9: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t9                             ; Rest herstellen: AC := AC + 2p
j9:             000     fin                            ; J9: Sprung zum Ende (Anfangswert)
                dw      020030                         ; Blatt Ziffer 2: 030 <Ziffer> (Sektor 19, Position 31)
                dw      070030                         ; Blatt Ziffer 7: 030 <Ziffer> (Sektor 20, Position 4)
b5:             520     a5                             ; Stufe 5: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t5                             ; Rest herstellen: AC := AC + 2p
j5:             000     b6                             ; J5: Sprung zur Stufe 6 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      0200030                        ; Blatt Ziffer 0: 030 <Ziffer> (Sektor 25, Position 29)
                dw      0250030                        ; Blatt Ziffer 5: 030 <Ziffer> (Sektor 26, Position 2)
b1:             520     a1                             ; Stufe 1: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t1                             ; Rest herstellen: AC := AC + 2p
j1:             000     b2                             ; J1: Sprung zur Stufe 2 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     03000            ; Ende
ende:           end

; Sollwerte: Halt auf fin, BZ = fin + 1 (siehe Symbol), Schreibwerk: je Fall eine Zeile mit den 10 Ziffern von Z (von Hand hergeleitet)
;#PRUEFE-START
; US=1
; --pruefe-sw-ausgabe Assembler/BIS-Bausteine/Bst4.4/kette520/kette520_sw_soll.txt
;#PRUEFE-ENDE
