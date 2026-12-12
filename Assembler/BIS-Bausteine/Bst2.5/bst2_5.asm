; bst2_5.asm - BIS-Baustein B 2.5 (Externbefehle K1 = +, Kennzeichenvermittlung K1 = B und D, Druck 7777 D0 bis D2), ENTWICKLUNGSSTAND 1 (03.12.2026)
;
; Zweck:    Externbefehlsteil: K1 = + (Anschlusszelle 0220): liest O1 O2 p3 p2 p1 und den Punkt, gibt den Maschinenbefehl im AC zurueck (B 1.1 speichert ihn).
;           B/D-Teil (fest ab 0400): K1 = D (0224) und K1 = B (0222): liest K2, ruft die Dienstzelle 0400 + K2 (D) bzw. 0430 + K2 (B) mit 025 auf; die Dienstzelle enthaelt einen Sprung 000 zum Baustein.
; Definition des Inhabers (03.12.2026, Stand 132):
;   (1) Der Initialisierungsteil init_25 fuellt die Anschlusszellen des Bausteins mit einem unbedingten Stopp (020), dessen Adressteil die Adresse der Zelle selbst ist:
;       die Ansprungzellen 7540 bis 7577 und die Anschlusszellen 0403 bis 0410 (D3 bis D8) und 0430 bis 0437 (B0 bis B7). Ein nicht geladener Baustein haelt dann beim
;       Aufruf mit der Zelladresse in BZ - 1 (der Stopp zeigt, welcher Baustein fehlt). 0400 bis 0402 (D0 bis D2) sind Sprungzellen von B 2.5 selbst.
;   (2) Organisatorisch: Wenn B 2.5 geladen wird, werden alle geladenen Bausteine undefiniert. Bausteine, die ueber B 2.5 angesprochen werden sollen, werden IMMER NACH B 2.5 geladen.
; Laden:    ;#PRECOMMAND=210000. (Hauptleitadresse 0, absolut adressiert), Start mit Aufruf 11 "init_25" 025 (Sofortbefehl), Rueckkehr in die Folgezelle der Ausfuehrungszelle.
; Assemblieren: wie alle Bausteine ausser B 1.1 mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN --OHNE-ENDEKZ (c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE).
; Ansprungzellen (06.12.2026): Codes auf die Ansprungzellen 7540 bis 7577 (11-16, 21-26, 34-36, 41, 44-47, 54-57, 61-66) liefern den Aufruf 0"VN" <Ansprungzelle> 025,
;   nicht den Inhalt der Ansprungzelle: der Zeiger der Tabelle tsrc traegt dazu den Operationscode 025.
; Eingabebild Externbefehl: + O1 O2 p3 p2 p1 . ; O1 O2 Oktalziffern (beide), p3 p2 p1 hoechstens drei Dezimalziffern (Tetraden in z0 bis z11, fehlende Vornullen = 0).
;   Codes: 01-04, 11-16, 21-26, 31-36, 41, 44-47, 51-57, 61-66, 70-76. Alle anderen (auch 17, 27, 42, 43, Ziffern 8 und 9): Leerbefehl 164 0000, Rest bis Punkt ueberlesen.
;   q-Befehle (15, 16, 25, 26): q als Triade in z0 bis z2 (q * 2^30). B 2.5 prueft nichts (Eingabe prueft nicht; Festlegung des Inhabers 11.11.2026).
;#PRECOMMAND=210000.
;#POSTCOMMAND=11"init_25"025.
;#; LEITADRESSE 00
;#VERSCHIEBEGRENZE=07540
;#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ
;
; ======== B/D-Teil: beginnt auf 0400, bleibt im Betrieb ========
; Arbeitszellen des B/D-Teils (06.12.2026, Festlegung des Inhabers): Im Betrieb ist die Bahn 0400 bis 0577 gesperrt (BASP 111111), der B/D-Teil darf dort zur Laufzeit nichts schreiben.
;   Die Ausfuehrungszelle ausf und das gesicherte Rueckkehrwort rs_bd liegen deshalb im Arbeitsbereich: 7751 und 7752, zwei aufeinanderfolgende Zellen, die weder Tabelle 11 (BIS-Dokumentation)
;   noch B 4.4 (X, X1, jw0 bis jw9 und Merkzellen) belegen (Tabelle 027). Die Folgezelle von ausf (Rueckkehr der Dienstzelle: Rueckkehrwort 000 <ausf + 1>) ist rs_bd selbst:
;   sie enthaelt das Rueckkehrwort von B 1.1 (000 7705), die Dienstzelle kehrt also ueber rs_bd unmittelbar nach B 1.1 zurueck.
ausf:           abs     07751           ; Ausfuehrungszelle (enthaelt 025 <Dienstzelle>), Arbeitsbereich
rs_bd:          abs     07752           ; Folgezelle von ausf: Rueckkehrwort von B 1.1 (000 7705), Arbeitsbereich
                start
                equ     0400            ; absolut adressiert
                000     einspr_D0       ; 0400 D0: Druck 7777 als Triaden
                000     einspr_D1       ; 0401 D1: Druck 7777 als Gk-Zahl
                000     einspr_D2       ; 0402 D2: Druck 7777 als ganze Dezimalzahl
                dbn     6               ; 0403 bis 0410: D3 bis D8 (init_25 fuellt mit Stopp; B 6.2, B 6.1, B 4.1 tragen beim Laden ein)
einspr_D:       240     rs_bd           ; 0411 K1 = D: Rueckkehrwort von B 1.1 sichern (nach 7752)
                211     c_D             ; Basis 0400 (Adresse * 01000)
                000     wahl
einspr_B:       240     rs_bd           ; K1 = B: Rueckkehrwort von B 1.1 sichern (nach 7752)
                211     c_B             ; Basis 0430
wahl:           010     tabK2           ; K2 lesen: AC := Basis + K2 * 01000 (Adresse der Dienstzelle); Punkt (kein K2) springt nach rs_bd
                210     c_025           ; AC := Aufruf 025 <Dienstzelle> (Festlegung des Inhabers 05.12.2026: die Dienstzelle enthaelt einen Sprung 000, der Aufruf ist immer 025)
                240     ausf            ; in die Ausfuehrungszelle 7751 (Arbeitsbereich)
                000     ausf            ; ausfuehren: 025 legt das Rueckkehrwort 000 7752 in den AC und springt auf die Dienstzelle; deren Rueckkehr fuehrt ueber rs_bd (7752) nach B 1.1 (B und D speichern nichts)
                equ     0424            ; 0422 und 0423 frei (frueher ausf und Folgezelle), Lage der folgenden Zellen unveraendert
c_D:            dw      0400000         ; 0400 * 01000
c_B:            dw      0430000         ; 0430 * 01000
c_025:          dw      025             ; Operationscode 025 (Aufruf), wird zur Adresse der Dienstzelle addiert
                equ     0430
                dbn     8               ; 0430 bis 0437: B0 bis B7 (init_25 fuellt mit Stopp)
dz_B8:          000     rs_bd           ; 0440 B8: als Dienstzelle aufgerufen (025 0440, K2 = 8 bei B) Sprung auf rs_bd (7752) = Rueckkehr nach B 1.1
einspr_D0:      211     07777           ; D0: 7777 nach R1 (das Minimalprogramm aendert 7777 nicht)
                240     07773
                025     0276            ; Triadendruck
                000     rs_bd
einspr_D1:      211     07777           ; D1: 7777 nach R1, Gk-Ausgabe (B 4.2)
                240     07773
                025     07562
                000     rs_bd
einspr_D2:      211     07777           ; D2: 7777 nach R1, Fk-Ausgabe Variante I (B 4.4) mit V = 10, N = 0 (Festlegung des Inhabers 06.12.2026: ganze Zahl ohne Komma, 2^31 hat 10 Stellen)
                240     07773
                dw      02407557025     ; Aufruf 025 07557 mit Parameterwort: V = 10 (z4 bis z7) = 10 * 2^25 = 02400000000, N = 0 (z8 bis z11); wie BST_FK_AUS_I (kein Befehl, nie verschoben, 7557 liegt ueber 07540)
                000     rs_bd
; Eingabetabelle K2 (Ziffer d: d * 01000), auf 0500 (Ausrichtung 0100); Punkt (033) = Rueckkehr
                equ     0500
tabK2:          dw      0
                dw      01000
                dw      02000
                dw      03000
                dw      04000
                dw      05000
                dw      06000
                dw      07000
                dw      010000
                dw      011000
                equ     0533
                000     rs_bd           ; 0533: Punkt als K2: zurueck, nichts ausfuehren
;
; ======== Hilfscode (nur beim Laden), folgt auf den B/D-Teil, nach dem Laden frei ========
                equ     0534
init_25:        240     rs_init         ; Rueckkehrwort sichern
                211     befp
                240     anschlp         ; 0220 := 000 einspr_plus (unbedingter Sprung)
                211     befB
                240     anschlB         ; 0222 := 000 einspr_B (unbedingter Sprung)
                211     befD
                240     anschlD         ; 0224 := 000 einspr_D (unbedingter Sprung)
                211     st1             ; Stopp 020 07540 (Wort mit Adresse in Zelle 07540)
                240     cnt
                211     lm1             ; letzter Wert 020 07577
                240     lim
                025     fuell           ; 07540 bis 07577
                211     st2
                240     cnt
                211     lm2
                240     lim
                025     fuell           ; 0403 bis 0410
                211     st3
                240     cnt
                211     lm3
                240     lim
                025     fuell           ; 0430 bis 0437
                000     rs_init         ; Rueckkehr (Folgezelle der Ausfuehrungszelle des Sofortbefehls)
rs_init:        db      1
fuell:          240     rs_f            ; Unterprogramm: Zellen von cnt bis lim mit Stopp fuellen
f1:             211     cnt             ; AC := Stoppwort (Adresse der Zelle * 01000 + 020)
                210     c_220           ; AC := Befehl 240 <Adresse>
                240     ex
                211     cnt
                000     ex              ; <Adresse> := Stoppwort
ex:             db      1
                211     cnt             ; Folgezelle von ex
                210     c_inc           ; naechste Zelle
                240     cnt
                330     lim             ; AC <= lim ?
                140     f1              ; ja: weiter
                000     rs_f
rs_f:           db      1
cnt:            db      1
lim:            db      1
c_220:          dw      0220            ; 0240 - 020
c_inc:          dw      01000           ; naechste Adresse
st1:            dw      00007540020     ; 020 07540
lm1:            dw      00007577020     ; 020 07577
st2:            dw      00000403020     ; 020 0403
lm2:            dw      00000410020     ; 020 0410
st3:            dw      00000430020     ; 020 0430
lm3:            dw      00000437020     ; 020 0437
befp:           000     einspr_plus     ; Inhalt der Anschlusszelle 0220: unbedingter Sprung (das Minimalprogramm ruft sie mit 025 auf)
befB:           000     einspr_B        ; Inhalt der Anschlusszelle 0222
befD:           000     einspr_D        ; Inhalt der Anschlusszelle 0224
anschlp:        abs     0220
anschlB:        abs     0222
anschlD:        abs     0224
;
; ======== Externbefehlsteil: weit hinten, nach dem Einlesen des Externbefehlsbandes ueberschreibbar ========
                begin   RELOC-ALL
einspr_plus:    240     rs              ; Rueckkehrwort sichern
                011     tabC            ; O1 lesen: AC := O1 * 01000
                006     r2              ; dreimal links: O1 * 8
r2:             006     r3
r3:             006     r4
r4:             010     tabC            ; O2 addieren: AC := (O1 * 8 + O2) * 01000
                330     c_77            ; Ziffern 8 und 9 ergeben mehr als 077 * 01000
                140     g_ok            ; gueltiger Index
bad:            011     tabC            ; ungueltig: Zeichen bis zum Punkt ueberlesen
                000     bad
b_end:          211     c_leer          ; Leerbefehl 164 0000 (ohne Loeschen des AC)
                000     rs
g_ok:           251     tsrc            ; AC := Zeiger auf die Quellzelle (negativ bei q-Befehlen)
                330     p_leer          ; ungueltiger Code (Zeiger auf c_leer)?
                170     bad             ; ja: Rest bis zum Punkt ueberlesen, keine Parameter addieren
                240     tp
                200     c_op            ; Operationscode des Zeigers (Ansprungzellen 7540 bis 7577: 025, Konstanten in B 2.5: 0)
                330     c_nul
                170     g_ind           ; 0: Zeiger zeigt auf eine Konstante in B 2.5
                211     tp              ; Ansprungzelle: der Zeiger mit 025 ist schon der Befehl 025 <Ansprungzelle> (Aufruf, nicht Inhalt der Zelle)
                200     c_nvz           ; q-Kennzeichen (Vorzeichen) entfernen
                000     g_w
g_ind:          211     tp
                251     0               ; AC := Quellzelle (Maschinenbefehl)
g_w:            240     w
                001     pl              ; AC loeschen, Parameterschleife
pl:             010     tabP            ; Parameterziffer * 2^17 addieren; Punkt springt nach pk
                006     pl2             ; viermal links (eine Tetrade)
pl2:            006     pl3
pl3:            006     pl4
pl4:            006     pl
pk:             240     pv              ; Punkt: Parameter p3 p2 p1 in z0 bis z11
                211     tp
                040     pk_q            ; q-Befehl
                211     pv
                210     w
                000     rs
pk_q:           211     pv
                616     07653           ; 9 mal zyklisch links: q * 2^30
                210     w
                000     rs
rs:             db      1               ; Rueckkehrwort von B 1.1 (000 7750)
tp:             db      1
w:              db      1
pv:             db      1
c_leer:         dw      0164            ; Leerbefehl 164 0000
c_77:           dw      077000          ; 077 * 01000
c_op:           dw      0777            ; Operationscode-Feld (3 Oktalziffern)
c_nul:          dw      0               ; Null (Vergleich)
c_nvz:          dw      03777777777     ; alle Bits ausser dem Vorzeichen (q-Kennzeichen des Zeigers)
p_leer:         da      c_leer          ; Zeiger auf c_leer (so stehen die ungueltigen Codes in tsrc)
                bend

; ---- Eingabetabellen (Zelle = Tabelle ODER Eingabecode; Ziffern 0 bis 9 = Code 0 bis 011, Punkt 033), je auf 0100 ausgerichtet ----
                begin   RELOC-ALL
                equ100  *       ; auf 0100 ausrichten
tabC:           dw      00            ; Ziffer 0: Code O1 O2 (d * 01000; 8 und 9 ergeben Index ueber 077)
                dw      01000         ; Ziffer 1
                dw      02000         ; Ziffer 2
                dw      03000         ; Ziffer 3
                dw      04000         ; Ziffer 4
                dw      05000         ; Ziffer 5
                dw      06000         ; Ziffer 6
                dw      07000         ; Ziffer 7
                dw      0100000       ; Ziffer 8
                dw      0100000       ; Ziffer 9
                dbn     021             ; Luecke (Codes 012 bis 032)
                000     b_end         ; Punkt (Code 033)
                bend
                begin   RELOC-ALL
                equ100  *       ; auf 0100 ausrichten
tabP:           dw      0             ; Ziffer 0: Parameter (d * 2^17; nach 4 Linksverschiebungen in z0 bis z11)
                dw      0400000       ; Ziffer 1
                dw      01000000      ; Ziffer 2
                dw      01400000      ; Ziffer 3
                dw      02000000      ; Ziffer 4
                dw      02400000      ; Ziffer 5
                dw      03000000      ; Ziffer 6
                dw      03400000      ; Ziffer 7
                dw      04000000      ; Ziffer 8
                dw      04400000      ; Ziffer 9
                dbn     021             ; Luecke (Codes 012 bis 032)
                000     pk            ; Punkt (Code 033)
                bend
; ---- Quellzellen (Maschinenbefehle ohne Unterprogramm eines Bausteins: 11 des Bausteins, 6 des Minimalprogramms) und Zeigertabelle ----
                begin   RELOC-ALL
cst01:          dw      00007773240   ; +01 R1 := AC
cst02:          dw      00007776240   ; +02 R2 := AC
cst03:          dw      00007774240   ; +03 R3 := AC
cst04:          dw      00007745240   ; +04 7745 := AC
cst31:          dw      00000276025   ; +31 Triadendruck
cst32:          dw      00000100025   ; +32 Adressendruck
cst33:          dw      00000053025   ; +33 Befehlsdruck
cst51:          dw      00000262025   ; +51 Wort mit Kz
cst52:          dw      00000316025   ; +52 Adresse
cst53:          dw      00000263025   ; +53 Programmstueck
cst70:          dw      00004700030   ; +70 Anwahl Kanal 0
cst71:          dw      00004600030   ; +71 Anwahl Kanal 1
cst72:          dw      00004500030   ; +72 Anwahl Kanal 2
cst73:          dw      00002720030   ; +73 WRZL
cst74:          dw      00001720030   ; +74 Zeilenvorschub
cst75:          dw      00001550030   ; +75 Tabulator
cst76:          dw      00000320030   ; +76 Zwischenraum
tsrc:           ; Zeigertabelle, Index = O1 * 8 + O2: Adresse der Quellzelle * 01000, negativ bei q-Befehlen; ungueltige Codes zeigen auf c_leer
                da      c_leer          ; 00 ungueltig
                da      cst01        ; 01
                da      cst02        ; 02
                da      cst03        ; 03
                da      cst04        ; 04
                da      c_leer          ; 05 ungueltig
                da      c_leer          ; 06 ungueltig
                da      c_leer          ; 07 ungueltig
                da      c_leer          ; 10 ungueltig
                dw      00007552025   ; 11 Ansprungzelle 7552
                dw      00007550025   ; 12 Ansprungzelle 7550
                dw      00007546025   ; 13 Ansprungzelle 7546
                dw      00007544025   ; 14 Ansprungzelle 7544
                dw      040007542025   ; 15 Ansprungzelle 7542 (q)
                dw      040007540025   ; 16 Ansprungzelle 7540 (q)
                da      c_leer          ; 17 ungueltig
                da      c_leer          ; 20 ungueltig
                dw      00007553025   ; 21 Ansprungzelle 7553
                dw      00007551025   ; 22 Ansprungzelle 7551
                dw      00007547025   ; 23 Ansprungzelle 7547
                dw      00007545025   ; 24 Ansprungzelle 7545
                dw      040007543025   ; 25 Ansprungzelle 7543 (q)
                dw      040007541025   ; 26 Ansprungzelle 7541 (q)
                da      c_leer          ; 27 ungueltig
                da      c_leer          ; 30 ungueltig
                da      cst31        ; 31
                da      cst32        ; 32
                da      cst33        ; 33
                dw      00007562025   ; 34 Ansprungzelle 7562
                dw      00007560025   ; 35 Ansprungzelle 7560
                dw      00007561025   ; 36 Ansprungzelle 7561
                da      c_leer          ; 37 ungueltig
                da      c_leer          ; 40 ungueltig
                dw      00007563025   ; 41 Ansprungzelle 7563
                da      c_leer          ; 42 ungueltig
                da      c_leer          ; 43 ungueltig
                dw      00007557025   ; 44 Ansprungzelle 7557
                dw      00007555025   ; 45 Ansprungzelle 7555
                dw      00007556025   ; 46 Ansprungzelle 7556
                dw      00007554025   ; 47 Ansprungzelle 7554
                da      c_leer          ; 50 ungueltig
                da      cst51        ; 51
                da      cst52        ; 52
                da      cst53        ; 53
                dw      00007575025   ; 54 Ansprungzelle 7575
                dw      00007574025   ; 55 Ansprungzelle 7574
                dw      00007567025   ; 56 Ansprungzelle 7567
                dw      00007566025   ; 57 Ansprungzelle 7566
                da      c_leer          ; 60 ungueltig
                dw      00007573025   ; 61 Ansprungzelle 7573
                dw      00007570025   ; 62 Ansprungzelle 7570
                dw      00007571025   ; 63 Ansprungzelle 7571
                dw      00007572025   ; 64 Ansprungzelle 7572
                dw      00007565025   ; 65 Ansprungzelle 7565
                dw      00007564025   ; 66 Ansprungzelle 7564
                da      c_leer          ; 67 ungueltig
                da      cst70        ; 70
                da      cst71        ; 71
                da      cst72        ; 72
                da      cst73        ; 73
                da      cst74        ; 74
                da      cst75        ; 75
                da      cst76        ; 76
                da      c_leer          ; 77 ungueltig
                bend
                end
