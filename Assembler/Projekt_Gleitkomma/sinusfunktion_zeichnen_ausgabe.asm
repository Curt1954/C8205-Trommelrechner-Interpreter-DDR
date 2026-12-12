; sinusfunktion_zeichnen_ausgabe.asm  --  Projekt_Gleitkomma: TEST-HAUPTPROGRAMM fuer die Gleitkommaausgabe gk_ausgabe (Band gk_ausgabe.obj aus gk_ausgabe.asm).
; STAND 09.12.2026: CHECKPOINT (programmiert, noch nicht getestet). Abgeleitet von sinusfunktion_zeichnen.asm (das unveraendert bleibt und weiter fuer sich getestet wird).
; Neu gegenueber sinusfunktion_zeichnen.asm: Teil 1 legt zu jedem n_j auch den Funktionswert sin(x_j) (dwg) in die Tabelle tabs; Teil 3 schreibt nach der Kurve die 26 Werte
;   mit gk_ausgabe aus (je Zeile ein Wert, Format wie gk_ausgabe: +0,24868989e+00). Das UP gk_ausgabe steht NICHT in diesem Band, es liegt im Band gk_ausgabe.obj und wird ueber die
;   2. LEITADRESSE aufgerufen (Vorsatz 2§, Symbole aus gk_ausgabe.sym, ;#SYMFILE2); Aufruf nach der A4/E-Regel wie in gk_ausgabe_haupt.asm (Rueckkehrwort rwa in gk_rueck).
; Laden (Leser 1, K1): 1. UP-Band 214000. und gk_ausgabe.obj (UP ab 4000); 2. dieses Band 212000. und 224000. (1. Leitadresse = dieses Programm ab 2000, 2. Leitadresse = Lage der UP).
;   Das Hauptband ist rund 01140 Zellen gross (reicht bis etwa 3140), deshalb liegen die UP ab 4000 und nicht ab 3000. Start: 102000000. (Sprung nach 2000 = 1. Leitadresse + Rel 0000).
; Reihenfolge beim Assemblieren: erst gk_ausgabe.asm (erzeugt gk_ausgabe.sym), dann diese Datei. Ein Lauf allein ab Zelle 0000 ist nicht moeglich (die UP fehlen): Test ueber den Commander-Ablauf
;   sinusfunktion_zeichnen_sw_klick (Standard-Test).
; sinusfunktion_zeichnen.asm  --  Projekt_Gleitkomma: Hauptprogramm, zeichnet eine volle Sinusperiode y = sin(2*pi*x) fuer x = 0 bis 1 mit dem Zeichen * auf dem Schreibwerk (SW, Kanal K2).
; Stand 08.11.2026. Das Programm wird vom BIS als Objektcode (.obj, Eingabe mit Kennzeichen, Hauptleitadresse + Ladeadresse) geladen und ist ueber seine Zelle 0000 (Sprung) startbar.
;
; Massstab (Vorgabe des Inhabers): das ganze Bild ist 15 Zeilen hoch (sonst wird es unfoermig), x = 1 entspricht 25 Spalten. Ausgegeben werden die Spalten j = 0 bis 25 (x = j/25, also 26 Spalten;
;   Winkel 2*pi*x im Bogenmass, keine Gradumrechnung noetig: gk_sin rechnet im Bogenmass) und die Zeilen r = 14 bis 0 (y = (r - 7)/7: oben y = +1, Zeile 7 ist die x-Achse y = 0, unten y = -1).
;   In Spalte j steht ein * in der Zeile r = n_j = 7 + (ganze Zahl nahe 7 * sin(2*pi*j/25), gerundet auf die naechste ganze Zahl); alle anderen Stellen bleiben Leerzeichen.
;   Jede Zeile hat 26 Zeichen und endet mit einer Zeilenschaltung. Vor dem Bild stehen zwei Zeilenschaltungen (Abstand zur Ausgabe des BIS beim Laden).
;
; VERFAHREN: Teil 1 rechnet die 26 Zeilenzahlen n_j mit dem UP gk_sin (Makro GK_SIN, Format dwg): x := 0; je Spalte  n_j := ((7 * sin(x)) + (2^25 + 7)) und 017  (die Addition rundet 7 sin(x)
;   auf eine ganze Zahl; weil die Summe zwischen 2^25 und 2^26 bleibt, ist die Mantisse des Ergebnisses 2^25 + 7 + n, die unteren vier Bit sind 7 + n mit n von -7 bis 7, also 0 bis 14;
;   Verfahren wie in gk_sin, der Offset 7 macht die Zeilenzahl auch fuer negative Werte nichtnegativ); danach x := x + 2*pi/25 (gk_add; der Summenfehler ueber 25 Schritte liegt bei 2E-6,
;   die Rundungsgrenzen sind mindestens 0,07 Zeileneinheiten entfernt). n_j kommen in die Tabelle tab (26 Zellen).
;   Teil 2 gibt zwei Zeilenschaltungen und dann die Zeilen r = 14 bis 0 aus: je Zeile Anwahl K2, Um. GB, fuer jede Spalte ein * (n_j = r) oder ein Leerzeichen, Um. KB, Zeilenschaltung (WRZL waehlt danach K0).
;
; Parameter, Rueckgabe: keine. Aufrufe der Rechen-UP: gk_sin ueber den Parameterblock gks_x; gk_mul und gk_add ueber R1 (7773) und R2 (7776), Ergebnis im AC (Festlegungen 031 bis 033).
; Zerstoert: R1, R2, die Arbeitsspur 7640 bis 7677 (gk_add, gk_mul, gk_sin), die eigenen Zellen. Verwendete Maschinenmittel: Kanal K2 (Schreibwerk); das KB/GB-Merkmal (030): das Programm beginnt
;   und endet jede Zeile im Zustand KB, mitten in der Zeile steht es auf GB; es ruft keine E/A-UP auf, ein Merkmal in einer Zelle ist deshalb nicht noetig.
; Speicher: GK_SIN (mit gk_add, gk_sub, gk_mul, gk_sin und gk_cos) ab 0001, dahinter das Hauptprogramm; Umfang und Gesamtgroesse siehe .sym und Listing (.dmp). Empfehlung nach 001: Ladeadresse auf eine 040-Grenze,
;   kleinste Startzelle 0500 (0040 bis 0377 belegt das BIS-Minimalprogramm, 0400 bis 0477 sind seine Anschlusszellen), groesste so, dass das Programm vor 07540 endet; alle Spruenge relativ.
; ANNAHMEN (bitte bestaetigen): (a) Eine volle Periode y = sin(2*pi*x), x = 0 bis 1 einschliesslich (26 Spalten), das ganze Bild 15 Zeilen hoch (y = +1 bis y = -1, 7 Zeilen je Einheit, Achse auf Zeile 7).
;   (b) Rundung auf die naechste ganze Zeile. (c) Ohne Achsen und Beschriftung, nur *. (d) Der Test laeuft ab Zelle 0000 auf leerer Trommel; das Laden ueber das BIS ist nicht getestet,
;   der Assembler erzeugt dafuer die Objektdatei.
;
; Test: Tastenfolge H G R (Start bei Zelle 0000), Trommel leer, Schreibwerk-Ausgabe gegen Test-Ergebnisvergleiche/sinusfunktion_zeichnen-sw-ausgabe.txt.
;#SYMFILE2=gk_ausgabe.sym
;#PROT STUFE=2

GKOP:           MACRO   2                ; Rechen-UP aufrufen: AC (erster Operand) nach R1, zweiter Operand nach R2, 025 UP; Ergebnis im AC
                .STO    r1               ; erster Operand (AC) nach R1
                .LD     $2               ; zweiter Operand
                .STO    r2               ; nach R2
                025     $1               ; gk_mul oder gk_add: AC := Ergebnis
                MEND                     ; Ende

                start                    ; Zaehlung beginnt bei 0000 (relativ)
                .JMP    haupt            ; Zelle 0000: Sprung zum Hauptprogramm
                GK_SIN                   ; Makro GK_SIN (c82ass.makros): gk_add, gk_sub, gk_mul und gk_sin, jeder Teil nur einmal erzeugt

r1:             abs     07773            ; Register R1 (nur Bezug)
r2:             abs     07776            ; Register R2 (nur Bezug)
d15:            dwg     7                ; Konstante 7 (dwg): 7 Zeilen je Einheit von y
d25:            dwg     33554439         ; Konstante 2^25 + 7 (dwg): rundet die Summe auf eine ganze Zahl, Offset 7 haelt sie nichtnegativ
dh:             dwg     0.25132741228718 ; Spaltenabstand 2*pi/25 (dwg, Bogenmass)
xz:             db      1                ; aktuelles x (dwg)
tz:             db      1                ; Zeiger auf die aktuelle Tabellenzelle (Adresswort)
nt:             db      1                ; Zwischenspeicher n_j
zr:             db      1                ; aktuelle Zeile r (ganze Zahl, 14 bis 0)
tab:            db      26               ; n_j fuer j = 0 bis 25 (Zeilenzahl der Spalte j)
tabend:         db      1                ; Ende der Tabelle (nur als Vergleichsadresse, Zelle ohne Inhalt)
tabs:           db      26               ; sin(x_j) (dwg) fuer j = 0 bis 25, liegt 27 Zellen hinter tab (Adressabstand von tab[j] zu tabs[j])
tabsend:        db      1                ; Ende der Tabelle tabs (nur als Vergleichsadresse)
sv:             db      1                ; Zwischenspeicher sin(x)
zw:             db      1                ; Zahl fuer gk_ausgabe
rwa:            da      nacha            ; Rueckkehrwort der Ausgabe: gk_ausgabe springt hierher zurueck (nach nacha, 1. Leitadresse)

; ===== Teil 1: n_j = 7 + Rundung(7 * sin(2*pi*j/25)) fuer j = 0 bis 25
haupt:          .STOC   xz               ; x := 0 (dwg 0 ist das Wort 0), AC := 0
                .LD     @tab             ; Zeiger auf tab[0]
                .STO    tz               ; merken
t1:             .LD     xz               ; AC := x
                .STO    gks_x            ; Parameter von gk_sin
                025     gk_sin           ; AC := sin(x)
                .STO    sv               ; sin(x) fuer die Ausgabe merken (der AC bleibt erhalten)
                GKOP    gk_mul d15       ; AC := 7 * sin(x)
                GKOP    gk_add d25       ; AC := 7 sin(x) + 2^25 + 7 (rundet auf eine ganze Zahl)
                .AND    #017             ; untere vier Bit: n_j = 7 + n (0 bis 14)
                .STO    nt               ; n_j merken
                .LD     tz               ; Zeiger auf tab[j]
                .ADD    #0240            ; + Speicherbefehl
                .STO    sp               ; Befehl 240 tab[j] auf die naechste Zelle legen
                .LD     nt               ; n_j
sp:             db      1                ; Laufzeit: 240 tab[j]
                .LD     tz               ; Zeiger auf tab[j]
                .ADD    #033240          ; + 27 Zellen (033 Adresseinheiten) = tabs[j], + Speicherbefehl 240
                .STO    sp2              ; Befehl 240 tabs[j] auf die naechste Zelle legen
                .LD     sv               ; sin(x_j)
sp2:            db      1                ; Laufzeit: 240 tabs[j]
                .LD     xz               ; AC := x
                GKOP    gk_add dh        ; AC := x + 2*pi/25
                .STO    xz               ; neues x
                ZEIGER_NAECHST tz        ; naechste Tabellenzelle
                .SUB    @tabend          ; Zeiger - Ende der Tabelle
                .JNEG   t1               ; kleiner (negativ): naechste Spalte

; ===== Teil 2: zwei Zeilenschaltungen, dann die Zeilen r = 14 bis 0 ausgeben
                ANWAHL  K2               ; Schreibwerk anwaehlen
                dz      $wrzl            ; erste Zeilenschaltung (Abstand zur BIS-Ausgabe)
                WRZL                     ; zweite Zeilenschaltung, danach K0
                .LD     #14              ; erste Zeile: y = +1
                .STO    zr               ; Zeilenzaehler
t2:             ANWAHL  K2               ; Schreibwerk anwaehlen (WRZL hat K0 angewaehlt)
                dz      $ingb            ; Um. GB: das * ist ein Zeichen im Zustand GB
                .LD     @tab             ; Zeiger auf tab[0]
                .STO    tz               ; merken
t3:             .LD     tz               ; Zeiger auf n_j
                .LDR    0                ; AC := n_j
                .CMP    zr               ; n_j mit der Zeile vergleichen
                .JVG3   stern            ; gleich: Stern
                dto     \ \              ; sonst Leerzeichen
                .JMP    weit             ; weiter zur naechsten Spalte
stern:          dto     *                ; Stern
weit:           ZEIGER_NAECHST tz        ; naechste Spalte
                .SUB    @tabend          ; Zeiger - Ende der Tabelle
                .JNEG   t3               ; kleiner (negativ): naechste Spalte
                dz      $inkb            ; Um. KB: Zeilenende wieder im Zustand KB
                WRZL                     ; Zeilenschaltung, danach K0
                .LD     zr               ; AC := Zeile
                .SUB    #1               ; naechste Zeile (darunter)
                .STO    zr               ; merken
                .JPOS   t2               ; Zeile >= 0: weiter

; ===== Teil 3: die 26 Funktionswerte sin(x_j) mit gk_ausgabe (UP ueber die 2. Leitadresse) ausschreiben, je Zeile ein Wert
                .LD     @tabs            ; Zeiger auf tabs[0]
                .STO    tz               ; merken
t4:             ANWAHL  K2               ; Schreibwerk anwaehlen (WRZL hat K0 angewaehlt)
                KB                       ; Zeichenlage KB (Falle 6: nach jeder Anwahl von K2 zuerst setzen)
                .LD     tz               ; Zeiger auf tabs[j]
                .LDR    0                ; AC := sin(x_j) (dwg)
                .STO    zw               ; merken
                .LD     rwa              ; Rueckkehrwort der Ausgabe
2§              240     gk_rueck         ; in die Rueckkehrzelle von gk_ausgabe (2. Leitadresse)
                .LD     zw               ; gk-Zahl in den AC
2§              000     gk_ausgabe       ; Zahl ausgeben (UP ueber 2. Leitadresse)
nacha:          WRZL                     ; Zeilenschaltung, danach ist K0 angewaehlt
                ZEIGER_NAECHST tz        ; naechste Tabellenzelle
                .SUB    @tabsend         ; Zeiger - Ende der Tabelle tabs
                .JNEG   t4               ; kleiner (negativ): naechster Wert
                .STOP   0                ; Halt: Zeichnung und Wertetabelle fertig
ende:           end                      ; Ende
