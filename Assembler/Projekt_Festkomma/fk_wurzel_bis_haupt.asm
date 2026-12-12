; fk_wurzel_bis_haupt.asm - Projekt_Festkomma, Test-Hauptprogramm: Quadratwurzel-Tabelle Wurzel(n) fuer n = 1 bis 5 nach Heron mit den BIS-Bausteinen B 5.4 und B 5.5
; Zweck: Danach weiss man, dass die Bausteine B 5.4 (Multiplikation, 7542 und 7543) und B 5.5 (Division, 7540 und 7541) zusammen mit B 4.4 (Ausgabe) aus einem Programm richtig rechnen.
; Werte im Massstab S = 10000000 = 10^7 (FIPS-Festkomma dwf, Wort = 2 * Z), Korrekturfaktor p1 = 7. Je Zeile n:
;   Radikand      N = n * S            (7542: n x S x 10^(-0))
;   Wurzel        x = N, dann 8 mal:  q = N : x x 10^7 (7540);  x = (x + q) : 2 (7541, Ergebnis nach R1 und AC)
;   Probe         t = x * x x 10^(-7)  (7543, aus R1 gelesen);  Rest r = N - t  (in Einheiten 10^-7)
;   Ausgabe       n, x mit sieben Nachkommastellen, r als ganze Zahl (B 4.4)
; Benoetigt die Baender bst4_4.obj (Leitadresse 0400), bst5_4.obj (1640) und bst5_5.obj (2500); dieses Programm ab 3340 (213340.), es startet selbst (POSTCOMMAND).
; Pruefung: bash testscripte/fk_wurzel_bis_test.sh
;
;#MACRODATEI1=../BIS-Bausteine/macro_bis_bausteine.macro
;#POSTCOMMAND=11"haupt"000.
r1:             abs     07773           ; Register R1 (Quelle der Ausgabe, Ergebnis der Rueckspeicherung)
                start                   ; Zaehlung beginnt bei 0000 (relativ), Leitadresse 3340
                .JMP    haupt           ; Zelle 0000: Sprung zum Hauptprogramm

sk:             dwf     10000000        ; Massstab S = 10^7
eins:           dwf     1               ; Schrittweite von n
zwei:           dwf     2               ; Divisor der Mittelung
letzt:          dwf     6               ; Grenze: n = 6 beendet die Tabelle
nw:             db      1               ; n (Wort 2 * n)
nn:             db      1               ; Radikand N = n * S
xx:             db      1               ; Wurzel x
qq:             db      1               ; Quotient q = N : x
rr:             db      1               ; Rest r = N - x * x
it:             db      1               ; Iterationszaehler (ganzes Wort)

haupt:          .LD     #02             ; Wort 2 = dwf 1
                .STO    nw              ; n := 1
                ANWAHL  K2              ; Schreibwerk anwaehlen
                dtm     Ich berechne und drucke 5 Wurzeln mit den Bausteinen B 5.4 und B 5.5 und bin dann beendet.   ; dtm setzt die Zeichenlage selbst (Falle 6)
                WRZL                    ; Zeilenschaltung, danach K0
                ANWAHL  K2              ; Schreibwerk fuer die Kopfzeile
                dtm     \      Zahl      Wurzel       Rest\   ; Kopfzeile
                WRZL                    ; Zeilenschaltung, danach K0
zeile:          BST_FK_MUL_O nw sk 0    ; 7542: AC := n * S
                .STO    nn              ; N
                .STO    xx              ; Startwert x := N
                .LD     #7              ; 8 Iterationen (Zaehler 7 bis 0)
                .STO    it              ; Zaehler
iter:           BST_FK_DIV_O nn xx 7    ; 7540: AC := N : x * 10^7
                .STO    qq              ; q
                .ADD    xx              ; s = q + x
                .STO    r1              ; R1 := s
                BST_FK_DIV_M - zwei 0   ; 7541: R1 := AC := s : 2
                .STO    xx              ; neues x
                .LD     it              ; Zaehler
                .SUB    #1              ; minus 1
                .STO    it              ; merken
                .JPOS   iter            ; >= 0: naechste Iteration
                BST_FK_MUL_M xx xx 7    ; 7543: R1 := AC := x * x * 10^(-7)
                .LD     nn              ; N
                .SUB    r1              ; N - x * x (aus R1)
                .STO    rr              ; Rest r
                ANWAHL  K2              ; Schreibwerk anwaehlen
                KB                      ; Zeichenlage KB (Falle 6)
                BST_FK_AUS_I nw 10 0    ; n
                BST_FK_AUS_I xx 3 7     ; Wurzel(n) mit sieben Nachkommastellen
                BST_FK_AUS_I rr 10 0    ; Rest in Einheiten 10^-7
                WRZL                    ; Zeilenschaltung, danach K0
                .LD     nw              ; n
                .ADD    eins            ; + 1
                .STO    nw              ; naechstes n
                .SUB    letzt           ; n - 6
                .JNEG   zeile           ; kleiner: naechste Zeile
ende:           .STOP   0               ; Halt: Tabelle fertig
