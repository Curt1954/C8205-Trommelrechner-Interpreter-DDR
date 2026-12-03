; bis_b23.asm - Rumpf des BIS-Bausteins B 2.3 (Eingabe von Dezimalzahlen mit höchstens 8 Ziffern), Leser 1 (K1), mit Testhauptprogramm
;
; Zweck:    Vier Einsprünge nach der Vorlage B 2.3 (Funktionale Nachprogrammierung BIS-Bausteine, Abschnitt 9): einspr62 (+62, Ansprungzelle 7570), einspr63 (+63, 7571),
;           einspr_k6 (K1 = 6, Anschlusszelle 0206), einspr_k7 (K1 = 7, Anschlusszelle 0207). Jeder liest eine Zahl bis zum Punkt und gibt sie im AC zurück (Übergabe: keine).
; Format:   Tetraden (+62, K1 = 6): `d7 ... d0 .`, höchstens 8 Ziffern; 4 Bit je Ziffer, die erste Ziffer steht am höchsten (65437100. = hex 65437100); nur Ziffern 0 bis 9.
;           Fk8 (+63, K1 = 7): `(-) d7 ... d0 .`, höchstens 8 Ziffern, Wert als ganze Zahl (Komma hinten), negativ im Zweierkomplement.
;           Ein Punkt als erstes Zeichen ergibt 0. Wie überall in der Eingabe wird nicht geprüft (Festlegung des Inhabers 11.11.2026); K1 und K2 liest hier niemand (K1 = 6, 7 haben kein K2).
; Aufbau:   Tetraden: Tabellenwert = Ziffer * 2^29 (Zelle = Tabelle ODER Eingabecode). Jede Ziffer wird mit 010 oben addiert und mit vier 006 zyklisch um 4 nach links geschoben;
;           bei 33 Bit liegt dann nach dem Punkt jede Ziffer an der richtigen Stelle, für jede Ziffernzahl bis 8 (die letzte Ziffer wandert von Bit 29 auf Bit 0).
;           Fk8: Horner, AC = AC * 10 + Ziffer; vor dem Malnehmen steht der alte Wert in t (AC * 4 + t = AC * 5, dann * 2); kommt statt einer Ziffer der Punkt, gilt t (der Wert vor dem Malnehmen).
;           Das Minuszeichen (Sprungumstellung, Code 040) setzt nur das Kennzeichen neg; am Ende wird t negiert (221).
; Rückkehr: Jeder Einsprung beginnt mit 240 rs (sichert das Rückkehrwort des 025), alle Wege enden mit 000 rs; rs ist die gemeinsame Rücksprungzelle (Vorlage B 2.3).
; Lage:     Relativ zu 0000. Die drei Eingabetabellen liegen auf 0100-Grenzen (tabT 0100, tabD 0200, tabF 0300); der Baustein muss mit einer Leitadresse geladen werden, die ein Vielfaches von 0100 ist.
;           Ohne Zeitoptimierung der Sektorlage (erst Rumpf). Das Testhauptprogramm (0400) und die Ergebniszellen (0500) gehören nicht zum Baustein, ebenso nicht Zelle 0000.
; Nicht enthalten: der Hilfscode init_23 und die Zellen anschl62, anschl63, k1_6, k1_7 der Vorlage (Eintragen der Anschlusszellen), die Ablage über HLA + RA bei K1 = 6, 7 liegt bei B 1.1.
; Test:     Band Test-virtuelleGeraete/Leser1/bis_b23.txt, acht Zahlen: 65437100. (+62) 12345678. (K1 = 6) 7. (+62) 355. (+63) -12345678. (K1 = 7) 99999999. (+63) . (K1 = 7) -5. (+63).
;#DOK-0001 B 2.3 Rumpf: acht Zahlen eingelesen, Ergebnisse auf 0500 bis 0507
;#SPEI-0001 0500-0507
;#PROT STUFE=2
;#TROMMEL=LEER
; --leser1 Test-virtuelleGeraete/Leser1/bis_b23.txt

                start                    ; Zählung beginnt bei 0000
                000     haupt            ; Zelle 0000: Sprung zum Testhauptprogramm (nicht Teil des Bausteins)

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

; Testhauptprogramm (nur Entwicklung): acht Zahlen lesen, Ergebnisse auf 0500 bis 0507
                equ     0400
haupt:          ANWAHL  K1               ; 0400: Leser 1 anwählen
                025     einspr62         ; 0401: 65437100. als Tetraden
                240     r1               ; 0402
                025     einspr_k6        ; 0403: 12345678. als Tetraden (K1 = 6)
                240     r2               ; 0404
                025     einspr62         ; 0405: 7. als Tetraden
                240     r3               ; 0406
                025     einspr63         ; 0407: 355. als Fk8
                240     r4               ; 0410
                025     einspr_k7        ; 0411: -12345678. als Fk8 (K1 = 7)
                240     r5               ; 0412
                025     einspr63         ; 0413: 99999999. als Fk8
                240     r6               ; 0414
                025     einspr_k7        ; 0415: Punkt allein, Wert 0
                240     r7               ; 0416
                025     einspr63         ; 0417: -5. als Fk8
                240     r8               ; 0420
                .STOP   0                ; 0421: Halt, BZ = 0422
                equ     0500
r1:             dw      0777             ; 0500: Ergebnis 1 (vorbelegt, damit der Wert 0 in r7 etwas beweist)
r2:             dw      0777             ; 0501
r3:             dw      0777             ; 0502
r4:             dw      0777             ; 0503
r5:             dw      0777             ; 0504
r6:             dw      0777             ; 0505
r7:             dw      0777             ; 0506
r8:             dw      0777             ; 0507
                end

; Sollwerte von Hand hergeleitet (Ziffernwerte siehe Kopf).
;   Tetraden: 65437100. ergibt hex 65437100 = 0110 0101 0100 0011 0111 0001 0000 0000 = oktal 14520670400; 12345678. = hex 12345678 = oktal 2215053170; 7. = 7.
;   Fk8: 355 = oktal 543; -12345678: 12345678 = oktal 57060516, Zweierkomplement in 33 Bit = 77720717262; 99999999 = oktal 575360377; Punkt allein = 0; -5 = 77777777773.
;#PRUEFE-START
; BZ=0422 US=1
; 0500: 14520670400   # +62: 65437100.
; 0501: 02215053170   # K1 = 6: 12345678.
; 0502: 00000000007   # +62: 7.
; 0503: 00000000543   # +63: 355
; 0504: 77720717262   # K1 = 7: -12345678
; 0505: 00575360377   # +63: 99999999
; 0506: 00000000000   # K1 = 7: nur Punkt
; 0507: 77777777773   # +63: -5
;#PRUEFE-ENDE
