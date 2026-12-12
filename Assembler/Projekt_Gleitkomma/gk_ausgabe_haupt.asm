; gk_ausgabe_haupt.asm  --  Projekt_Gleitkomma: HAUPTPROGRAMM zu den UP gk_ausgabe und gk_eingabe (Band gk_ausgabe.obj aus gk_ausgabe.asm)
; STAND 09.12.2026: CHECKPOINT 1 (programmiert, noch nicht getestet und nicht dokumentiert). Siehe Datei aufgabe.
; Die UP stehen NICHT in diesem Band: sie liegen im eigenen Band gk_ausgabe.obj und werden ueber die 2. LEITADRESSE aufgerufen.
; Jede Zeile, die ein UP-Symbol nennt (gk_ausgabe, gk_eingabe, gk_rueck, gk_rueck_ein), traegt den Vorsatz 2§ (Kennzeichen K1K2=02: der Lader addiert
;   beim Laden die 2. Leitadresse auf den Adressteil); die relativen Adressen der UP liest der Assembler aus gk_ausgabe.sym (;#SYMFILE2=).
;   Reihenfolge: erst gk_ausgabe.asm assemblieren (erzeugt gk_ausgabe.sym), dann diese Datei.
; Laden (Leser 1, K1): 1. UP-Band: 213000. und gk_ausgabe.obj (UP liegen ab 3000); 2. dieses Band: 212000. und 223000. (1. Leitadresse = dieses Programm,
;   2. Leitadresse = Lage der UP) und gk_ausgabe_haupt.obj. Start: 102000000. (Sprung nach 2000 = 1. Leitadresse + relative Startadresse 0000).
; Aufgabe: liest 11 Zahlen von K0 (jede mit Punkt beendet, z. B. 56,789.), wandelt sie mit gk_eingabe in dwg und druckt jede mit gk_ausgabe auf dem
;   Schreibwerk (K2): +0,56789000e+02. Aufruf der UP nach A4/E-Regel aus gk_ausgabe.asm: Rueckkehrwort in die Rueckkehrzelle der UP, Zahl im AC, Sprung.
;   Die Rueckkehrwoerter rwe und rwa sind Worte dieses Programms (1. Leitadresse, relativ): sie springen nach nache und nacha zurueck.
;#SYMFILE2=gk_ausgabe.sym
                start                ; Zaehlung beginnt bei 0000 (relativ zur 1. Leitadresse): das Hauptprogramm ab 0000
haupt:          ANWAHL  K2           ; Kanal 2 = Schreibwerk
                KB                   ; Schreibwerk auf Kleinbuchstaben (KB) schalten
                WRZL                 ; Zeilenschaltung, danach ist K0 (Eingabe) angewaehlt
lese:           211     rwe          ; Rueckkehrwort der Eingabe
2§              240     gk_rueck_ein ; in die Rueckkehrzelle von gk_eingabe (2. Leitadresse)
2§              000     gk_eingabe   ; Zahl einlesen (UP ueber 2. Leitadresse), Ergebnis im AC
nache:          240     zw           ; gk-Zahl merken
                ANWAHL  K2           ; Kanal 2 = Schreibwerk
                KB                   ; Schreibwerk auf Kleinbuchstaben (KB) schalten
                211     rwa          ; Rueckkehrwort der Ausgabe
2§              240     gk_rueck     ; in die Rueckkehrzelle von gk_ausgabe (2. Leitadresse)
                211     zw           ; gk-Zahl in den AC
2§              000     gk_ausgabe   ; Zahl ausgeben (UP ueber 2. Leitadresse)
nacha:          WRZL                 ; Zeilenschaltung, danach ist K0 (Eingabe) angewaehlt
                211     zn           ; Zaehler
                220     #1           ; - 1
                240     zn           ; merken
                050     lese         ; noch nicht fertig: naechste Zahl
                020     0            ; Halt
rwe:            da      nache        ; Rueckkehrwort der Eingabe (springt nach nache, 1. Leitadresse)
rwa:            da      nacha        ; Rueckkehrwort der Ausgabe (springt nach nacha, 1. Leitadresse)
zw:             db      1            ; gelesene gk-Zahl
zn:             dw      10           ; Zaehler: 11 Zahlen
ende:           end                  ; Ende
