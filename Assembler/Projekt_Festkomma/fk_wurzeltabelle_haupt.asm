; fk_wurzeltabelle_haupt.asm - Projekt_Festkomma, Test-Hauptprogramm: Quadratwurzel-Tabelle Wurzel(n) fuer n = 1 bis 5 nach Heron (Newton), mit Probe, Ausgabe auf SW1
; Zweck: Danach weiss man, dass das UP fk_heron (eigenes Band fk_heron.obj aus fk_heron.asm, mit fk_add, fk_sub, fk_mul, fk_div) ueber die 2. Leitadresse aus einem Hauptprogramm richtig rechnet und die Ausgabe auf SW1 stimmt.
; Werte als ganze Zahlen im Massstab S = 1000 (FIPS-Festkomma dwf, Wort = 2 * Z). Je Zeile n:
;   Vorbereitung  A = n * 1000;  N = A * S (fk_mul)
;   Wurzel        x = fk_heron(N, Startwert A): 8 Iterationen im UP (q = N / x, s = x + q, x = s / 2), Parameter fk_hn = 8
;   Probe         r = N - x * x (fk_mul, fk_sub)
;   Ausgabe       n, Wurzel(n) = x mit drei Nachkommastellen, Rest r der Probe: je ein Aufruf von B 4.4 (BST_FK_AUS_I, Externbefehl +44VN)
; Dieses Hauptprogramm ist reiner Aufrufer: die UP stehen NICHT in diesem Band, sondern im Band fk_heron.obj und werden ueber die 2. LEITADRESSE aufgerufen.
;   Jede Zeile, die ein UP-Symbol nennt (fk_mul, fk_sub, fk_heron, fk_hn), traegt den Vorsatz 2§ (Kennzeichen K1K2=02: der Lader addiert beim Laden die 2. Leitadresse auf den Adressteil);
;   die relativen Adressen der UP liest der Assembler aus fk_heron.sym (;#SYMFILE2=). Reihenfolge: erst fk_heron.asm assemblieren (erzeugt fk_heron.sym), dann diese Datei.
; Laden (Leser 1, K1): 1. B 4.4 (bst4_4.obj, 210400.); 2. UP-Band: 213000. und fk_heron.obj (UP ab 3000); 3. dieses Band: 212000. und 223000. (1. Leitadresse = dieses Programm,
;   2. Leitadresse = Lage der UP) und fk_wurzeltabelle_haupt.obj. Das Band startet selbst (POSTCOMMAND), von Hand 102000000.
; Ausgabeweg (Entscheidung ohne neues UP fk_ausgabe): B 4.4 druckt ein FIPS-Wort (Wort = 2 * Z) als Dezimalzahl; mit V = 7 und N = 3 steht
;   Z = 1414 als 1,414 im Papier (Kommastellung ab d9: V + N = 10 Stellen, abgeschnitten, nicht gerundet); n und r mit V = 10, N = 0 (ganze Zahl, rechtsbuendig).
; Benoetigt den Baustein B 4.4 (Band Lochstreifen/im_BIS-Format/BIS-Bausteine/bst4_4.obj, Leitadresse 0400) und das UP-Band fk_heron.obj (Leitadresse 3000) auf der Trommel.
; Pruefung: bash testscripte/fk_wurzeltabelle_getrennt_test.sh (zwei Baender ueber das BIS; eine .test gibt es nicht, weil die Zeilen mit 2§ erst der Lader aufloest).
;
;#MACRODATEI1=../BIS-Bausteine/macro_bis_bausteine.macro
;#SYMFILE2=fk_heron.sym
;#POSTCOMMAND=11"haupt"000.
r1:             abs     07773           ; Register R1 (Operand 1 der FK-UP und Quelle der Ausgabe)
r2:             abs     07776           ; Register R2 (Operand 2 der FK-UP)
                start                   ; Zaehlung beginnt bei 0000 (relativ), Leitadresse 2000
                .JMP    haupt           ; Zelle 0000: Sprung zum Hauptprogramm

sk:             dwf     1000            ; Massstab S = 1000
eins:           dwf     1               ; Schrittweite von n
letzt:          dwf     6               ; Grenze: n = 6 beendet die Tabelle (n = 1 bis 5, Dauer in Echtzeit siehe Karte)
a1000:          dwf     1000            ; Schrittweite von A (n * 1000)
nw:             db      1               ; n (Wort 2 * n), haupt setzt es auf 1
aw:             db      1               ; A = n * 1000 (Wort), haupt setzt es auf 1000
nn:             db      1               ; N = A * S
xx:             db      1               ; Wurzel x (Ergebnis von fk_heron)
tt:             db      1               ; Zwischenwert x * x
rr:             db      1               ; Rest r = N - x * x

haupt:          .LD     #02             ; Wort 2 = dwf 1
                .STO    nw              ; n := 1 (Startwert neu setzen, auch bei Wiederholung)
                .LD     #03720          ; Wort 2000 = dwf 1000
                .STO    aw              ; A := 1000
                .LD     #8              ; Zahl der Iterationen
2§              .STO    fk_hn           ; Parameter von fk_heron (UP ueber die 2. Leitadresse)
                ANWAHL  K2              ; Schreibwerk anwaehlen: kurze Ausschrift nach dem Start
                dtm     Ich berechne und drucke in 2 Minuten 5 Werte nach dem Heron-Verfahren und bin dann beendet.   ; dtm setzt die Zeichenlage selbst (Falle 6)
                WRZL                    ; Zeilenschaltung, danach K0
                ANWAHL  K2              ; Schreibwerk fuer die Kopfzeile anwaehlen
                dtm     \      Zahl      Wurzel       Rest\   ; Kopfzeile: je ein Wort, rechtsbuendig ueber den Spalten (Ende bei Zeichen 10, 22, 33); dtm setzt die Zeichenlage selbst (Falle 6)
                WRZL                    ; Zeilenschaltung, danach K0
zeile:          .LD     aw              ; A
                .STO    r1              ; R1 := A
                .LD     sk              ; S
                .STO    r2              ; R2 := S
2§              025     fk_mul          ; AC := A * S (UP ueber die 2. Leitadresse)
                .STO    nn              ; N
                .STO    r1              ; R1 := N (der AC behaelt N)
                .LD     aw              ; Startwert A
                .STO    r2              ; R2 := A
2§              025     fk_heron        ; AC := Wurzel(N), 8 Iterationen im UP
                .STO    xx              ; x (der AC behaelt x)
                .STO    r1              ; R1 := x
                .STO    r2              ; R2 := x
2§              025     fk_mul          ; AC := x * x
                .STO    tt              ; merken
                .LD     nn              ; N
                .STO    r1              ; R1 := N
                .LD     tt              ; x * x
                .STO    r2              ; R2 := x * x
2§              025     fk_sub          ; AC := N - x * x
                .STO    rr              ; Rest r
                ANWAHL  K2              ; Schreibwerk anwaehlen (WRZL hat K0 angewaehlt)
                KB                      ; Zeichenlage KB (Falle 6: nach jeder Anwahl von K2 zuerst setzen)
                BST_FK_AUS_I nw 10 0    ; n als ganze Zahl, 10 Stellen
                BST_FK_AUS_I xx 7 3     ; Wurzel(n) mit drei Nachkommastellen
                BST_FK_AUS_I rr 10 0    ; Rest r der Probe als ganze Zahl
                WRZL                    ; Zeilenschaltung, danach K0
                .LD     aw              ; A
                .ADD    a1000           ; + 1000
                .STO    aw              ; naechstes A
                .LD     nw              ; n
                .ADD    eins            ; + 1
                .STO    nw              ; naechstes n
                .SUB    letzt           ; n - 6
                .JNEG   zeile           ; kleiner (negativ): naechste Zeile
ende:           .STOP   0               ; Halt: Tabelle fertig
