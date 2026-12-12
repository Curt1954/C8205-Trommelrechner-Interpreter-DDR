; bst2_3.asm - BIS-Baustein B 2.3 (Eingabe von Dezimalzahlen mit höchstens 8 Ziffern), ladbarer Streifen mit Hilfscode init_23
;
; Zweck:    Baustein für das BIS (B 1.1, Minimalprogramm). Vier Einsprünge: einspr62 (Ansprungzelle 7570, +62 Tetraden), einspr63 (7571, +63 Fk8),
;           einspr_k6 (Anschlusszelle 0206, K1 = 6, Tetraden), einspr_k7 (Anschlusszelle 0207, K1 = 7, Fk8). Jeder liest eine Zahl bis zum Punkt, Ergebnis im AC.
; Quelle:   Code und Tabellen sind Zelle für Zelle der Rumpf Assembler/Claude/bis_b23/bis_b23.asm (Zeitoptimierung der Ziffernschleife dort beschrieben, Lage unverändert);
;           hier kommen nur der Hilfscode init_23 und das Pragma POSTCOMMAND hinzu, das Testhauptprogramm entfällt.
; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), sie muss ein Vielfaches von 0100 sein (die Eingabetabellen liegen auf 0100-Grenzen). Es gibt kein PRECOMMAND, damit mehrere
;           Bausteine hintereinander auf verschiedene Leitadressen geladen werden können. Der Baustein ist ganz relativ geschrieben (K2 = 1). Der Hilfscode init_23 wird
;           mit Aufruf gestartet (Sofortbefehl 11 "init_23" 025, wie bei allen Bausteinen, die eine Initialisierung anspringen), trägt die vier Zellen ein und kehrt mit 000 rs
;           zurück: die Rückkehr führt in die Folgezelle der Ausführungszelle des Sofortbefehls (PX1), dort steht der Stopp sx (Zelle 0040). Der Rechner hält dort; das ist das
;           Normalverhalten (Festlegung des Inhabers, 02.12.2026). Das nächste Zeichen (das / am Bandende) wird nach dem Halt nicht gelesen; die Taste R wiederholt den Sofortbefehl.
; Anschluss: 7570 = 000 <HLA + einspr62>, 7571 = 000 <HLA + einspr63>, 0206 = 000 <HLA + einspr_k6>, 0207 = 000 <HLA + einspr_k7> (alle vier unbedingte Sprünge, Festlegung des Inhabers 05.12.2026).
; Hinweis:  Die Zelle 0000 und alles ab init_23 (0341 bis 0356) gehört nach dem Laden nicht mehr zum Baustein.
; Assemblieren: wie alle BIS-Bausteine (außer B 1.1) immer mit ;#VERSCHIEBEGRENZE=07540 (Zeile unten) und --BAUSTEIN, dazu --OHNE-ENDEKZ (kein / am Streifenende: der Hilfscode
;           wird mit 025 gestartet, das Minimalprogramm hält danach im Stopp und liest das / nie): c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.
;#POSTCOMMAND=11"init_23"025.
;#VERSCHIEBEGRENZE=07540
;#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ
;
                start                    ; Zählung beginnt bei 0000 (relativ zur Hauptleitadresse)
                equ     0001             ; erste Zelle des Bausteins ist 0001, Zelle 0000 bleibt unbelegt
; Tetraden: +62 (Ansprungzelle 7570) und K1 = 6 (Anschlusszelle 0206), beide gleich (Übergabe keine)
einspr62:       240     rs               ; +62: Rückkehrwort sichern
                001     tet              ; AC löschen, zur Ziffernschleife
einspr_k6:      240     rs               ; K1 = 6: Rückkehrwort sichern
                001     tet              ; AC löschen, zur Ziffernschleife
; Ziffernschleife der Tetraden, zeitoptimal gelegt (Sektor = Adresse mod 040; Zeitmodell mit Stichproben der Messung geprüft, Lage durch Absuchen aller Sektoren):
;   tet 0006 (Sektor 06), 006 auf 0007, t2 0010, t3 0011, t4 0005. Die Kette der vier 006 braucht immer 27 Takte (Summe modulo 32 festgelegt), die 010 5 Takte, wenn ihr
;   Operand (tabT + Code, Sektor = Ziffer) auf Sektor tet + 07 oder tet + 032 liegt, sonst 37 (eine Umdrehung Wartezeit). Hier liegt die Ziffer 0 auf tet + 032:
;   Ziffer 0 = 32 Takte je Zyklus, Ziffern 1 bis 9 = 64 Takte (mehr ist nicht möglich: der Operandsektor ist durch den Eingabecode festgelegt).
t4:             006     tet              ; 0005: 4 von 4, nächstes Zeichen
tet:            010     tabT             ; 0006: Zeichen lesen: Ziffer * 2^29 zum AC addieren; Punkt springt nach rs (Wert im AC)
                006     t2               ; 0007: zyklisch links 1 von 4
t2:             006     t3               ; 0010: 2 von 4
t3:             006     t4               ; 0011: 3 von 4

; Fk8: +63 (Ansprungzelle 7571) und K1 = 7 (Anschlusszelle 0207), beide gleich (Übergabe keine)
einspr63:       240     rs               ; +63: Rückkehrwort sichern
                000     fk8              ; zur gemeinsamen Eingabe
einspr_k7:      240     rs               ; K1 = 7: Rückkehrwort sichern, weiter mit fk8
fk8:            241     neg              ; neg := 0, AC := 0
fk_e:           011     tabF             ; 1. Zeichen: Ziffer (AC := Wert), - springt nach minus, Punkt nach fk_vz
f1:             240     t                ; t := AC (Wert vor dem Malnehmen)
                006     f2               ; AC * 2
f2:             006     f3               ; AC * 4
f3:             210     t                ; AC * 5
                006     f5               ; AC * 10
f5:             010     tabD             ; plus nächste Ziffer; Punkt springt nach pkt
                000     f1               ; weiter mit der nächsten Ziffer
minus:          211     c_eins           ; Minuszeichen: AC := 1
                240     neg              ; neg := 1
                000     fk_e             ; weiter mit dem 1. Zeichen der Zahl
pkt:            211     t                ; Punkt nach Ziffern: AC := Wert vor dem letzten Malnehmen
fk_vz:          240     t                ; t := AC (bei Punkt als 1. Zeichen: 0)
                311     neg              ; AC := neg, V3 bei neg = 0
                170     pos              ; positiv
                221     t                ; AC := -t
                000     rs               ; Rücksprung
pos:            211     t                ; AC := t
                000     rs               ; Rücksprung
rs:             db      1                ; gemeinsame Rücksprungzelle (Laufzeit: 000 <Rückkehradresse>)
t:              db      1                ; Wert vor dem Malnehmen (wird vor dem Lesen beschrieben)
neg:            db      1                ; Kennzeichen Minus (wird mit 241 gesetzt)
c_eins:         dw      1                ; Konstante 1

; Eingabetabellen (Zelle = Tabelle ODER Eingabecode; Ziffern 0 bis 9 = Code 0 bis 011, Punkt 033, Minus 040)
                equ     0100
tabT:           dw      0                ; 0100: Ziffer 0 (Wert * 2^29)
                dw      04000000000      ; 0101: Ziffer 1
                dw      010000000000     ; 0102: Ziffer 2
                dw      014000000000     ; 0103: Ziffer 3
                dw      020000000000     ; 0104: Ziffer 4
                dw      024000000000     ; 0105: Ziffer 5
                dw      030000000000     ; 0106: Ziffer 6
                dw      034000000000     ; 0107: Ziffer 7
                dw      040000000000     ; 0110: Ziffer 8
                dw      044000000000     ; 0111: Ziffer 9
                equ     0133
                000     rs               ; 0133: Punkt: Ende, Wert im AC
                equ     0200
tabD:           dw      0                ; 0200: Ziffer 0
                dw      1                ; 0201: Ziffer 1
                dw      2                ; 0202: Ziffer 2
                dw      3                ; 0203: Ziffer 3
                dw      4                ; 0204: Ziffer 4
                dw      5                ; 0205: Ziffer 5
                dw      6                ; 0206: Ziffer 6
                dw      7                ; 0207: Ziffer 7
                dw      010              ; 0210: Ziffer 8
                dw      011              ; 0211: Ziffer 9
                equ     0233
                000     pkt              ; 0233: Punkt nach mindestens einer Ziffer
                equ     0300
tabF:           dw      0                ; 0300: Ziffer 0
                dw      1                ; 0301: Ziffer 1
                dw      2                ; 0302: Ziffer 2
                dw      3                ; 0303: Ziffer 3
                dw      4                ; 0304: Ziffer 4
                dw      5                ; 0305: Ziffer 5
                dw      6                ; 0306: Ziffer 6
                dw      7                ; 0307: Ziffer 7
                dw      010              ; 0310: Ziffer 8
                dw      011              ; 0311: Ziffer 9
                equ     0333
                000     fk_vz            ; 0333: Punkt als 1. Zeichen: Wert 0
                equ     0340
                000     minus            ; 0340: Minuszeichen

; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei
anschl62:       abs     07570            ; Ansprungzelle +62
anschl63:       abs     07571            ; Ansprungzelle +63
k1_6:           abs     0206             ; Anschlusszelle K1 = 6
k1_7:           abs     0207             ; Anschlusszelle K1 = 7
init_23:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rückkehrwort (AC) sichern
                211     upruf_62         ; Sprung 000 einspr62 holen (Ansprungzelle 7570: unbedingter Sprung)
                240     anschl62         ; in Zelle 7570 schreiben
                211     upruf_63         ; Sprung 000 einspr63 holen (Ansprungzelle 7571: unbedingter Sprung)
                240     anschl63         ; in Zelle 7571 schreiben
                211     sprung_k6        ; Sprung 000 einspr_k6 holen (Anschlusszelle K1 = 6: unbedingter Sprung, das Minimalprogramm ruft sie mit 025 auf)
                240     k1_6             ; in Anschlusszelle 0206 schreiben
                211     sprung_k7        ; Sprung 000 einspr_k7 holen (Anschlusszelle K1 = 7: unbedingter Sprung)
                240     k1_7             ; in Anschlusszelle 0207 schreiben
                000     rs               ; Rückkehr: Folgezelle der Ausführungszelle des Sofortbefehls, dort hält der Rechner (Stopp sx)
upruf_62:       000     einspr62         ; Inhalt der Ansprungzelle 7570: unbedingter Sprung zum Baustein (beim Laden plus Hauptleitadresse)
upruf_63:       000     einspr63         ; Inhalt der Ansprungzelle 7571: unbedingter Sprung zum Baustein
sprung_k6:      000     einspr_k6        ; Inhalt der Anschlusszelle 0206: unbedingter Sprung zum Baustein
sprung_k7:      000     einspr_k7        ; Inhalt der Anschlusszelle 0207: unbedingter Sprung zum Baustein
                end
