; probe116.asm - Probe zu E1/E2 (aufgabe 4r): Wirkung des Eingabebefehls 2. Art `116 tab` auf den Vergleicher V und den AC
; Je Probe: AC := Wert, `116 tab` liest ein Zeichen vom Band (K1), danach 240 aN (AC nach der Operation) und 025 dek (Kode des Vergleichers: 0 keiner, 1 nur V1, 2 nur V2, 3 V1 und V2 = V3)
; Zeichen mit Sprungumstellung (. , :) springen auf die Tabellenzelle (000 jN); der Vergleicher wird davor mit 330 gesetzt (Prüfung: V bleibt)
; Band: Test-virtuelleGeraete/Leser1/probe116.txt = 0 3 3 3 0 0 + / . , : + 3 3
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/probe116.txt
                start                    ; Zählung beginnt bei 0000 (Zellen werden mit equ gesetzt)
;
; Tabelle der Eingabeadressen (Basis 0300, Adresse = 0300 + Eingabecode des Zeichens): Werte wie im BIS-Minimalprogramm (d * 2^29, + = 1, / = 04000000001)
                equ     0300
tab:            dw      0                ; 0300: Zeichen 0
                equ     0303
                dw      014000000000     ; 0303: Zeichen 3 = 3 * 2^29
                equ     0315
                .JMP    j11              ; 0315: Zeichen : (Sprungzeichen) -> Probe 11
                equ     0320
                dw      1                ; 0320: Zeichen + = 1
                equ     0333
                .JMP    j9               ; 0333: Zeichen . (Sprungzeichen) -> Probe 9
                equ     0361
                dw      04000000001      ; 0361: Zeichen / = 2^30 + 1
                equ     0373
                .JMP    j10              ; 0373: Zeichen , (Sprungzeichen) -> Probe 10
;
; Ergebniszellen: r1..r12 = Vergleicherkode, a1..a12 = AC nach der Operation
                equ     01000
r1:             dw      0777             ; 1000
r2:             dw      0777             ; 1001
r3:             dw      0777             ; 1002
r4:             dw      0777             ; 1003
r5:             dw      0777             ; 1004
r6:             dw      0777             ; 1005
r7:             dw      0777             ; 1006
r8:             dw      0777             ; 1007
r9:             dw      0777             ; 1010
r10:            dw      0777             ; 1011
r11:            dw      0777             ; 1012
r12:            dw      0777             ; 1013
r13:            dw      0777             ; 1014
r14:            dw      0777             ; 1015
                equ     01020
a1:             dw      0777             ; 1020
a2:             dw      0777             ; 1021
a3:             dw      0777             ; 1022
a4:             dw      0777             ; 1023
a5:             dw      0777             ; 1024
a6:             dw      0777             ; 1025
a7:             dw      0777             ; 1026
a8:             dw      0777             ; 1027
a9:             dw      0777             ; 1030
a10:            dw      0777             ; 1031
a11:            dw      0777             ; 1032
a12:            dw      0777             ; 1033
a13:            dw      0777             ; 1034
a14:            dw      0777             ; 1035
;
                equ     02000
anw:            ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
; Probe 1: AC = 0, Zeichen 0 (Tabellenwert 0): Gleichheit, V3 (Interpreter 0.95-021)
t1:             .LD     w_0              ; AC := 0
                116     tab              ; Zeichen lesen, Vergleicher setzen, addieren, 1 Bit links
                .STO    a1               ; AC nach der Operation
                025     dek              ; AC := Kode des Vergleichers
                .STO    r1               ;
; Probe 2: AC = 0, Zeichen 3 (3 * 2^29): AC kleiner
t2:             .LD     w_0              ;
                116     tab              ;
                .STO    a2               ;
                025     dek              ;
                .STO    r2               ;
; Probe 3: AC = 4 * 2^29, Zeichen 3: AC größer
t3:             .LD     w_4g             ;
                116     tab              ;
                .STO    a3               ;
                025     dek              ;
                .STO    r3               ;
; Probe 4: AC = 3 * 2^29, Zeichen 3: Gleichheit, V3
t4:             .LD     w_3g             ;
                116     tab              ;
                .STO    a4               ;
                025     dek              ;
                .STO    r4               ;
; Probe 5: AC = 5, Zeichen 0: AC größer
t5:             .LD     w_5              ;
                116     tab              ;
                .STO    a5               ;
                025     dek              ;
                .STO    r5               ;
; Probe 6: AC = -1, Zeichen 0: AC kleiner
t6:             .LD     w_m1             ;
                116     tab              ;
                .STO    a6               ;
                025     dek              ;
                .STO    r6               ;
; Probe 7: AC = 0, Zeichen + (Tabellenwert 1): AC kleiner
t7:             .LD     w_0              ;
                116     tab              ;
                .STO    a7               ;
                025     dek              ;
                .STO    r7               ;
; Probe 8: AC = 0, Zeichen / (Tabellenwert 2^30 + 1): AC kleiner
t8:             .LD     w_0              ;
                116     tab              ;
                .STO    a8               ;
                025     dek              ;
                .STO    r8               ;
; Probe 9: Vergleicher vorher V2 (AC = 1 gegen 0), Zeichen . (Sprungzeichen): V muss bleiben
t9:             .LD     w_1              ;
                .CMP    w_0              ; V := V2 (AC 1 > 0)
                116     tab              ; Zeichen . springt nach j9
                .STOP   0                ; Fehlerstopp: das Zeichen hat nicht gesprungen
j9:             .STO    a9               ;
                025     dek              ;
                .STO    r9               ;
; Probe 10: Vergleicher vorher V1 (AC = 0 gegen 1), Zeichen , (Sprungzeichen)
t10:            .LD     w_0              ;
                .CMP    w_1              ; V := V1 (AC 0 < 1)
                116     tab              ; Zeichen , springt nach j10
                .STOP   0                ; Fehlerstopp
j10:            .STO    a10              ;
                025     dek              ;
                .STO    r10              ;
; Probe 11: Vergleicher vorher V3 (AC = 0 gegen 0), Zeichen : (Sprungzeichen)
t11:            .LD     w_0              ;
                .CMP    w_0              ; V := V3 (Gleichheit)
                116     tab              ; Zeichen : springt nach j11
                .STOP   0                ; Fehlerstopp
j11:            .STO    a11              ;
                025     dek              ;
                .STO    r11              ;
; Probe 12: AC = 1, Zeichen + (Tabellenwert 1): Gleichheit, V3
t12:            .LD     w_1              ;
                116     tab              ;
                .STO    a12              ;
                025     dek              ;
                .STO    r12              ;
; Probe 13: Vergleicher vorher V2 durch 330 (AC 1 gegen 0), dann 116 mit Zeichen 3 (Tabellenwert 3 * 2^29): nach Doku V1 (1 < 3*2^29)
t13:            .LD     w_1              ;
                .CMP    w_0              ; V := V2 (AC 1 > 0)
                116     tab              ; Zeichen 3
                .STO    a13              ;
                025     dek              ;
                .STO    r13              ;
; Probe 14: Vergleicher vorher V2 durch 330, dann 111 (Eingabe 2. Art mit Löschen: AC = 0 beim Vergleich) mit Zeichen 3: nach Doku V1 (0 < 3*2^29)
t14:            .LD     w_1              ;
                .CMP    w_0              ; V := V2 (AC 1 > 0)
                111     tab              ; Zeichen 3, AC vorher gelöscht
                .STO    a14              ;
                025     dek              ;
                .STO    r14              ;
ende:           .STOP   0                ; Ende der Proben
;
; Dekodierer: Vergleicherzustand nach AC (0 keiner, 1 nur V1, 2 nur V2, 3 V3); Sprünge ändern V nicht
dek:            .STO    rk               ; Rückkehrwort sichern (AC bleibt)
                .JVG3   d3               ; V3?
                .JVG1   d1               ; nur V1?
                .JVG2   d2               ; nur V2?
                .LD     k0               ; keiner
                .JMP    rk               ; zurück
d1:             .LD     k1               ;
                .JMP    rk               ;
d2:             .LD     k2               ;
                .JMP    rk               ;
d3:             .LD     k3               ;
                .JMP    rk               ;
rk:             dw      0                ; Rückkehrwort
;
w_0:            dw      0                ; AC-Werte der Proben
w_1:            dw      1                ;
w_5:            dw      5                ;
w_3g:           dw      014000000000     ; 3 * 2^29
w_4g:           dw      020000000000     ; 4 * 2^29
w_m1:           dw      077777777777     ; -1 (33 Bit)
k0:             dw      0                ; Kodes des Vergleichers
k1:             dw      1                ;
k2:             dw      2                ;
k3:             dw      3                ;
schluss:        end
;
; BEFUND (Lauf 01.12.2026, Interpreter 0.95-021): Eingabe-Halt 2. Art `11x` ohne Sprungumstellung wird zur Operation 31Z (B=3); die vorbereitende Setzung des Vergleichers 3
;   entfaellt, es laeuft nur "Vergleicher korrigieren" (Ablaufplan Phase III/IV Abb. 16, Befehlsliste 4.3.3.2): Der AC nach der Loeschanweisung wird mit <a> (Tabellenzelle
;   des Zeichens) verglichen. Wird der Vergleicher im Zuge einer Operation gesetzt oder korrigiert, sind ALLE DREI Zustaende moeglich (Festlegung des Inhabers 01.12.2026):
;   V1: AC < <a>, V2: AC > <a>, V3: AC = <a> (Gleichheit). Mit Sprungumstellung (. , :) wird nicht korrigiert, V bleibt unveraendert, der AC wird trotzdem verschoben.
;   (Der Stand 0.95-020 liess bei Gleichheit V stehen; das war falsch. Vor 0.95-020 wertete a037 auf diesem Weg die Werte des letzten markierten Einzelbefehls aus.)
; Sollwerte = Doku-Werte, von Hand hergeleitet (V vor Probe 1 = 0 = keiner, der Anfangszustand des Interpreters):
;   Kode: 1 = nur V1, 2 = nur V2, 3 = V3. AC danach = (AC + Tabellenwert) 1 Bit zyklisch links (Probe 14: 111 hat keine Verschiebung).
;   Probe 1: 0 gegen 0 gleich: V3, AC 0.   Probe 2: 0 gegen 3*2^29: V1, AC 6*2^29 = 030000000000.
;   Probe 3: 4*2^29 gegen 3*2^29: V2, AC 7*2^30 = 070000000000.   Probe 4: 3*2^29 gegen 3*2^29 gleich: V3, AC 060000000000.
;   Probe 5: 5 gegen 0: V2, AC 012.   Probe 6: -1 gegen 0: V1, AC 077777777777.
;   Probe 7: 0 gegen 1: V1, AC 2.   Probe 8: 0 gegen 2^30 + 1 (04000000001): V1, AC 2 * 04000000001 = 010000000002.
;   Probe 9, 10, 11: V bleibt bei Sprungzeichen: 2, 1, 3; der AC wird trotzdem verschoben (a9 = 2, a10 = 0, a11 = 0).   Probe 12: 1 gegen 1 gleich: V3, AC 4.
;   Probe 13: 1 gegen 3*2^29: V1, AC (1 + 3*2^29) * 2 = 030000000002.   Probe 14 (111, AC vorher geloescht): 0 gegen 3*2^29: V1, AC 3*2^29 = 014000000000.
;#PRUEFE-START
; BZ=2120 US=1
; 1000: 00000000003   # Probe 1: gleich, V3
; 1001: 00000000001   # Probe 2: V1
; 1002: 00000000002   # Probe 3: V2
; 1003: 00000000003   # Probe 4: gleich, V3
; 1004: 00000000002   # Probe 5: V2
; 1005: 00000000001   # Probe 6: V1
; 1006: 00000000001   # Probe 7: V1
; 1007: 00000000001   # Probe 8: V1
; 1010: 00000000002   # Probe 9: V2 bleibt
; 1011: 00000000001   # Probe 10: V1 bleibt
; 1012: 00000000003   # Probe 11: V3 bleibt
; 1013: 00000000003   # Probe 12: gleich, V3
; 1014: 00000000001   # Probe 13: V1
; 1015: 00000000001   # Probe 14: V1
; 1020: 00000000000   # a1
; 1021: 30000000000   # a2
; 1022: 70000000000   # a3
; 1023: 60000000000   # a4
; 1024: 00000000012   # a5
; 1025: 77777777777   # a6
; 1026: 00000000002   # a7
; 1027: 10000000002   # a8
; 1030: 00000000002   # a9
; 1031: 00000000000   # a10
; 1032: 00000000000   # a11
; 1033: 00000000004   # a12
; 1034: 30000000002   # a13
; 1035: 14000000000   # a14
;#PRUEFE-ENDE
