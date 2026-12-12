; PRG0001b.asm - Mini-Test mt-0001, Teil B: gibt das Feld fk_feld (liegt unter der 2. Leitadresse, geladen mit PRG0001a) auf Schreibwerk und Stanzer 1 aus, bis ein Element -99999 ist
; BIS-Objektcode ohne PRECOMMAND und ohne POSTCOMMAND. Eingabe am Pult: 21 2000 . und 22 3000 . (1. Leitadresse = dieses Programm, 2. Leitadresse = Lage des Feldes aus PRG0001a); Start von Hand: 10 2000 000 .
; Voraussetzung: B 4.4 (Fk-Ausgabe Variante I, Ansprungzelle 7557) ist auf 0400 geladen.
;#MACRODATEI1=../../../../Assembler/BIS-Bausteine/macro_bis_bausteine.macro
;#SYMFILE2=PRG0001a.sym
; Ausgabe je Element: Fk-Zahl nach R1, B 4.4 mit V = 10 und N = 0 (zehn Stellen, danach Leerschritt oder Minus), erst auf K2 (Schreibwerk), dann auf K1 (Stanzer 1), je mit WRZL danach.
a_k1:           abs     04600           ; Kanalanwahl K1 (Stanzer 1 bei der Ausgabe)
a_k2:           abs     04500           ; Kanalanwahl K2 (Schreibwerk bei der Ausgabe)
r1:             abs     07773           ; R1, Uebergabezelle der Fk-Ausgabe
                start                   ; Zaehlung beginnt bei 0000, keine Leitadresse im Band
                241     i               ; Start: i := 0 (Index in Adresseneinheiten), AC := 0
                030     a_k2            ; Schreibwerk anwaehlen (nur fuer das Umschaltzeichen; die Schleife waehlt es je Element neu an)
                dz      $inkb           ; Zeichenlage Kleinbuchstaben (am Geraet beim Start zufaellig): sonst erscheinen die Ziffern als Sonderzeichen
schl:           211     i               ; AC := Index i
                210     p_feld          ; AC := Index + Anfangsadresse des Feldes (2. Leitadresse)
                251     0               ; AC := fk_feld[i] (R-Lesebefehl)
                240     r1              ; R1 := Element
                330     endew           ; Element = -99999 ?
                170     ende            ; ja: fertig
                030     a_k2            ; Schreibwerk anwaehlen
                BST_FK_AUS_I - 10 0     ; Element aus R1 auf dem Schreibwerk (V = 10, N = 0)
                dz      $wrzl           ; WRZL
                030     a_k1            ; Stanzer 1 anwaehlen
                BST_FK_AUS_I - 10 0     ; Element aus R1 auf dem Stanzer (V = 10, N = 0)
                dz      $wrzl           ; WRZL
                211     i               ; AC := i
                210     #01000          ; AC := AC + 01000 (naechstes Element)
                240     i               ; i := AC
                000     schl            ; naechstes Element
ende:           020     0               ; Halt (Stopp)
i:              db      1               ; Arbeitszelle Index
endew:          dwf     -99999          ; Endekennung des Feldes
2§p_feld:       da      fk_feld         ; Anfangsadresse des Feldes: Symbol aus PRG0001a.sym, beim Laden um die 2. Leitadresse verschoben
                end                     ; Programmende
