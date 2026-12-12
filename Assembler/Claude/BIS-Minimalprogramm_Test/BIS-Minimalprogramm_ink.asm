; ERZEUGT von gen/BIS-Minimalprogramm_Test_gen.py aus BIS-Minimalprogramm.asm (ohne LEITADRESSE-Zeile); nicht von Hand ändern
; BIS-Minimalprogramm.asm - Neuprogrammierung (Entwicklungsstand 4, 01.12.2026: Ziffernschleife mit 3 Befehlen 016 tab, 006, 006, das Wort bleibt im AC): Programmstückeingabe (UP-LPR 0263, Wort 0262), Adreßeingabe 0316,
;   Adreß-, Befehls- und Triadendruck (0100, 0053, 0276)
;
; Absolut adressiertes KEP-Programm: belegt nur 0040 bis 0377 und schreibt dort nie; Arbeitszellen nur auf 7700 bis 7772 (nie 7773 bis 7777)
; von der Spur 7640 bis 7677 sind nur die 16 Nullzellen der Lagen 16 bis 31 (7644..7646, 7652..7654, 7660..7663, 7667..7671, 7675..7677) bei jedem Spurbefehl 0 (641 nz_16 setzt sie); die übrigen 16 Zellen der Spur sind frei für Arbeitszellen.
; Es gibt nur dieses eine Minimalprogramm; getestet wird es mit dem Test-MP in ../BIS-Minimalprogramm_Test (bindet diese Datei mit $INCLUDE ein).
;
; Ablauf je Wort: k1 (Vorbelegung, Wort := 0), K1 mit 011 aus der Tabelle tab (0300 + Zeichencode), 616 nz_14 macht daraus K1 * 01000; K1 >= 3 (3 bis 9, +, B, D, /): Aufruf 025 der Anschlusszelle 0200 + K1;
;   In der Anschlusszelle steht ein unbedingter Sprung zum Baustein (000 <Eintritt>), im AC das Rückkehrwort (Festlegung des Inhabers, 05.12.2026; vorher stand dort 025 und das Programm führte den Zelleninhalt aus).
;   K1 = 0, 1, 2: Wortende-Sprung k1h setzen, K2 (111, 616 nz_14) -> Leitadresse LAk, dann Ziffernschleife zs1..zs3 (das Wort bleibt im AC: 016 tab, 006, 006 = 3 Befehle je Ziffer), Wortende über die Tabellenzellen 006 k1h.
; Tabelle tab (Umbau 30.11.2026): T = Zeichencode * 01000 zyklisch rechts um 14 Bit (Ziffer d = 0..7: d * 2^28; + B D / haben Bit 32 gesetzt, sind also negativ); 011 plus 616 nz_14 gibt K1 * 01000, 8, 9, +, B, D und / liefern so den Versatz
;   010, 011, 020, 022, 024 und 015 (mal 01000) liefert (Anschlusszellen 0210, 0211, 0220, 0222, 0224; die Zelle 0221 enthält den Rücksprung für /: K1 = / hat den Wert 021000 und geht über den Weg ohne Speichern).
; Festlegungen des Inhabers: siehe aufgabe, Abschnitt 3. Gelesene KEP-Zellen: 0020 (0), 0025 (01000), 0037 (014000).
; Entscheidung des Inhabers 01.12.2026: Die Ziffernschleife prüft nicht auf + / B D (das Originalhandbuch kennt kein + zwischen den Ziffern); in den Ziffern addiert ein solches Zeichen nur seinen Tabellenwert. + in K2 wird
;   überlesen, ZR und Komma wirken in jeder Phase.
;
; Speicherweg (Umbau G, 30.11.2026): PS ist der Leitbefehl 240 auf LA1 + RA (nächstes Wort), PS1 = 000 inc. Das Wortende (k1h = 000 h0) addiert lak und springt nach PS;
;   PS1 führt nach inc: RA + 01000, PS neu aus LAC (= LA1 + 0240) + RA, weiter nach k1 (fällt durch).
;   rs0 (Eintritt über init, nach K1 = 2, B, D) setzt Nullzellen und ZR und baut LAC und PS neu; K1 = 2 führt seinen Befehl 240 LAk über PB aus (PB1 = 000 rs0).
;   Essentielle Zellen (kein Baustein darf sie ändern): PS, PS1, LAC, RA, LA1 bis LA9, rueck_kz, PA1, PB1, PX1.
;   kzz (000 h0 im UP-LPR, 000 ew0 im Aufruf 0262) ersetzt wk0: k1 lädt k1h aus kzz. K1 = 0 und K2 = 0 erkennt `111 tab` (Eingabe 2. Art, Vergleicher: V3 einschalten, dann AC = 0 gegen T korrigieren; Gleichheit = V3) am Vergleicher V3.
;   lak wird in k1 je Wort mit `241 lak` geloescht (Checkpoint 050): sonst speicherte ein Wortende als K1 oder K2 die alte Leitadresse statt 0.
;   In K2 wird lak nur bei K2 <> 0 (k2ok) geschrieben (Checkpoint 062; ein + in K2 vor dem Wortende speicherte sonst seinen Tabellenwert); der K2-Test liest lak seit Entwicklungsstand 3 nicht mehr.
;   Entwicklungsstand 3 (01.12.2026): k1a und k2 lesen mit `111 tab` statt `011 tab` + Vergleich (`330` gegen die KEP-Zelle 0020 und `330 lak` entfallen; Grundsatz des Inhabers: V3 einschalten, dann korrigieren; Interpreter ab 0.95-021).
;   T > 0 (Ziffern 1..9) gibt V1, T < 0 (+ B D /) V2, T = 0 V3; ein Komma springt mit unverändertem V (Phasenmarke) nach kodisp. Die Kette inc..000 k2x ist 2 Zellen kürzer (seit der neuen Lage von Checkpoint 083 gibt es keine festen Löcher mehr dort).
;   Entwicklungsstand 3b (01.12.2026): `331 k_null` und die Konstante k_null (KEP 0020) sind weg: k2ok endet mit `000 eing`, `eing` ist `341 wort` (Wort := 0, AC := 0 und V3 in einem Befehl).
;   `001 zs1` statt `331 k_null` + `000 zs1` genügt NICHT (001 setzt V nicht; Test _j: Endlosschleife). Zelle 0217 frei.
;   Lage neu (Checkpoint 094, 01.12.2026): bis_platzierung.py BG-014, --kern fest --raf frei, Seeds 21 bis 36 (T0 3000), Feinschliff Seed 41 (T0 400) ab Seed 34; Modell 415 577 Takte, gemessen 414 952 Wortzeiten = 124,0 Z/s
;   (Lage 083: 91,8; Datei lage_zs3_frei_seed41.json).
;   Entwicklungsstand 4: zs1 = 016 tab (Eingabe 1. Art ohne Löschen, zyklisch links: AC := AC + T, 1 Bit links; bei Sprungzeichen nur die Drehung, V bleibt), zs2 = 006 zs3, zs3 = 006 zs1; zs4 bis zs7, we und 240 wort in k1
;   entfallen; Wortende: Tabellenzellen 006 k1h, als K1 oder K2 ist der AC 0.
;   Komma: 016 dreht den AC beim Sprungzeichen um 1 Bit; kodisp dreht mit 616 nz_16 zweimal (32 Bit links = 1 zurück, V bleibt) und verzweigt nach V. Arbeitszellen jetzt: RA 7717, LA1 7720 .. LA9 7730, PS 7740, PS1 7741, PX
;   7755, kzz 7702, ende_c 7710, rueck_kz 7715;
;   belegt sind damit auch 7715, 7720, 7721, 7725 (Ersatzzellen der Bausteine B 5.1 bis B 5.5): OFFEN, siehe aufgabe. Frei im Bereich 0040..0377: 0050, 0070, 0223, 0317, 0321, 0323, 0345, 0360, 0371.
;   `331 c_neg` in k2 bleibt: ein Komma in K2 ändert V nicht, die Marke V2 muss vorher stehen (ohne sie fällt Test _h, Wort 1007).
;   Druckschleife: Ausgabebefehl der Ziffer d aus d, c_x, c_m, c_y (Code d, bei d = 0 Code 16) ohne Sonderzweig.
                start                    ; Zählung beginnt bei 0000
;
; --- Arbeitszellen (abs: keine Objektcodeausgabe) ---
nz_16:          abs     07660            ; 616: 16 Bit zyklisch links (Operand auf Sektor 16 der Spur, Lage 16); 641 nz_16 setzt die 16 Nullzellen der Lagen 16..31 := 0
nz_9:           abs     07653            ; 616: 9 Bit zyklisch links (Operand auf Sektor 11 der Nullspur)
nz_14:          abs     07652            ; 616: 14 Bit zyklisch links (Operand auf Sektor 10 der Nullspur, Lage 18): Tabellenwert T = Zeichencode * 01000 zyklisch rechts um 14 Bit (Ziffer d: d * 2^28)
RA:             abs     07717            ; Relativadresse (Adresse * 01000), nach jedem gespeicherten Wort + 01000; liegt auf LA1 - 1
LA1:            abs     07720            ; 1. Leitadresse (Adresse * 01000)
LA2:            abs     07721            ; 2. Leitadresse
LA3:            abs     07722            ; 3. Leitadresse
LA4:            abs     07723            ; 4. Leitadresse
LA5:            abs     07724            ; 5. Leitadresse
LA6:            abs     07725            ; 6. Leitadresse
LA7:            abs     07726            ; 7. Leitadresse
LA8:            abs     07727            ; 8. Leitadresse
LA9:            abs     07730            ; 9. Leitadresse
k1h:            abs     07643            ; Sprungziel des Wortendes (Wert von kzz: 000 h0 oder 000 ew0; 000 hb0 + K1 bei K1 = 1, 2; in der Adreßeingabe 000 aend)
lak:            abs     07761            ; Wert der K2-ten Leitadresse (0 bei K2 = 0 oder fehlendem K2)
k2adr:          abs     07734            ; (7706 + K2) * 01000: Adresse von LAk im Adressfeld (K2 fehlt: wie K2 = 0)
zr_c:           abs     07742            ; Sprungziel von ZR (000 k1; in der Adreßeingabe 001 eing)
kzz:            abs     07702            ; Wortende bei K1 = 0 (000 h0: im UP-LPR über PS speichern; 000 ew0: im Aufruf 0262 nur den AC liefern)
wort:           abs     07754            ; Zwischenablage des Wortes
PA:             abs     07747            ; Ausführungszelle des Aufrufs 025 <Anschlusszelle> für K1 = 3..9, + (und /), Folgezelle PA1 = 000 pa_ret (Rückkehrwort im AC)
PA1:            abs     07750            ; Rückkehr nach der Anschlusszelle: AC speichern
PB:             abs     07704            ; Ausführungszelle des Aufrufs 025 <Anschlusszelle> für K1 = B, D, / und der Adresse setzen (K1 = 2), Folgezelle PB1 = 000 rs0
PB1:            abs     07705            ; Rückkehr nach der Anschlusszelle: nichts speichern
PX:             abs     07755            ; Ausführungszelle Sofortbefehl (K1 = 1), Folgezelle PX1 = 000 sx
PX1:            abs     07756            ; Folgezelle des Sofortbefehls: Sprung zum Stopp
PS:             abs     07740            ; Leitbefehl: 240 auf LA1 + RA (nächstes Wort), Folgezelle PS1 = 000 inc; essentiell (ein Baustein darf PS und PS1 nicht ändern)
PS1:            abs     07741            ; Folgezelle des Leitbefehls: nach dem Speichern RA und PS erhöhen
LAC:            abs     07762            ; LA1 + 0240 (Leitbefehl ohne RA); essentiell, wird in rs0 gebaut
rueck_kz:       abs     07715            ; Rückkehrzelle von UP-LPR und 0262 (zur Laufzeit 000 <Rückkehradresse>); ein Sprung auf sie beendet das UP
adr_rs:         abs     07650            ; Rückkehrzelle der Adreßeingabe 0316
rueck_w:        abs     07763            ; Rückkehrzelle des Aufrufs 0262 (eigene Zelle: ein Baustein darf 0262 aufrufen, ohne die Rückkehr von UP-LPR zu zerstören)
ende_c:         abs     07710            ; Ziel von / (000 rueck_kz im UP-LPR, 000 ew0 im Aufruf 0262)
c_inc:          abs     0025             ; KEP-Zelle 0025 = 01000 (eine Adresseinheit im Adressfeld), nur gelesen
nz_3:           abs     07671            ; 616: 3 Bit zyklisch links (Operand auf Sektor 25 der Nullspur)
nz_12:          abs     07644            ; 616: 12 Bit zyklisch links (Operand auf Sektor 4 der Nullspur)
R1:             abs     07773            ; Übergabezelle der Druck-UP (Wort, nur gelesen)
pr:             abs     07733            ; Rückkehrwort der Druck-UP
pw:             abs     07753            ; Arbeitskopie des Wortes (wird gedreht)
pm:             abs     07743            ; Ablaufmuster (Bit 32 zuerst: 1 = Ziffer, 0 = Blank; Ende bei 0)
ex:             abs     07765            ; Ausführungszelle des Ausgabebefehls
ex1:            abs     07766            ; Folgezelle: 000 step (Rücksprung in die Druckschleife)
k14000:         abs     0037             ; KEP-Zelle 0037 = 014000 (Schwelle K2 <= 9), nur gelesen
;
                begin
anfang:         001     lpr              ; 0000: Pultstart (H G R) und Rücksprung des /: Sprung mit Löschen nach UP-LPR 0263; der AC ist dann 0 = Rückkehrwort (Sprung nach 0000), auch wenn G einen Rest-AC (RA) ließ
                db      037              ; Zellen 0001 bis 0037 freihalten
                bend
;
; ---- Programmbereich 0040 bis 0377: Lage nach Sektoren optimiert (29.11.2026, testscripte/bis_platzierung.py und bis_platzierung_anwenden.py) ----
; Zeitoptimale Lage nach dem Nachspielmodell: Befehle, Konstanten und Arbeitszellen stehen nicht mehr nach Aufgabe geordnet; die Adresse jeder Zelle steht in der .sym (Kommentare mit Zelladressen gelten nur für die festen Zellen).
                equ     0040
sx:             .STOP   0                ; Sofortbefehl ausgeführt: Stopp (R: weiter)
                211     PX               ; nach Start: Befehl wiederholen mit Adresse + 1
                210     c_inc            ; plus 01000
                000     h1x              ; zurück auf die Ausführungszelle und ausführen: 240 PX, 000 PX von h1 mitbenutzt (spart eine Zelle, 0275 frei)
c_jinc:         000     inc              ; PS1: nach dem Speichern RA und PS erhöhen
eing:           341     wort             ; Eintritt der Adreßeingabe (und nach ZR dort) und von k2ok: Wort := 0, AC := 0, V3 (markiert, A = 4: Vergleich 0 gegen 0 = Gleichheit); fällt in zs1
zs1:            016     tab              ; Zeichen lesen und addieren (Eingabe 1. Art ohne Löschen, mit zyklischer Linksverschiebung): AC := AC + T (Ziffer d: d * 2^28), 1 Bit links; Sprungzeichen springen (AC nur gedreht), Komma über kodisp, V bleibt
zs2:            006     zs3              ; 2. Bit
                equ     0051
c_jh0:          000     hb0              ; Sprungbefehl nach hb0 (plus K1 * 01000)
c_m:            dw      0170000          ; Maske: 4 Bit der Ziffernlage
az_befdruck:    240     pr               ; 0053: Rückkehrwort sichern
                211     pat_b            ; 0054: Muster 4 Ziffern, Blank, 3 Ziffern
                000     ab               ; 0055
c_la0:          dw      07717000         ; Adresse von RA (= LA1 - 1) * 01000: Basis für K2
h1:             210     lak              ; Wort + Leitadresse
h1x:            240     PX               ; Befehl auf die Ausführungszelle (auch Eintritt aus der Wiederholung nach dem Start, hinter sx)
                000     PX               ; ausführen, PX1 führt nach sx
et:             240     pr               ; Triadendruck: Rückkehrwort sichern
                211     pat_t            ; Muster 4, Blank, 4, Blank, 3
                240     pm
                641     nz_16            ; Nullzellen := 0
                211     R1               ; Wort ohne Drehung
                000     pws
                equ     0071
adr_eingab:     240     adr_rs           ; Adreßeingabe: Rückkehrwort sichern
                641     nz_16            ; Nullzellen := 0 (für 616)
                211     c_jae            ; AC := 000 aend
                240     k1h              ; das Wortende führt nach aend
                211     aeing            ; AC := 001 eing (Zelle aeing)
                240     zr_c             ; ZR löscht die Ziffern, weiter bei eing
                001     eing             ; AC := 0, Ziffern lesen (T2: ein Komma ist in der Adreßeingabe unzulässig, V3 wird nicht gebraucht)
az_adr_druck:   240     pr               ; 0100: Rückkehrwort sichern
                211     pat_a            ; 0101: Muster 4 Ziffern
ab:             240     pm               ; Muster merken
                641     nz_16            ; Nullzellen := 0
                211     R1               ; Wort
                616     nz_12            ; Ziffern 5 bis 11 nach vorn
pws:            240     pw               ; Arbeitskopie (Triadendruck springt hierher, ohne Drehung)
                211     c_jst            ; ex1 := Sprung zur Schleife
                240     ex1
step:           311     pm               ; AC := Muster, V3 bei 0
                170     done             ; Muster leer: fertig
                040     dig              ; Bit 32 gesetzt: Ziffer
                004     b1               ; Blank: Muster links schieben
b1:             240     pm
                211     c_blank          ; Blank-Ausgabebefehl
                000     put
dig:            004     s1               ; Ziffer: Muster links schieben
s1:             240     pm
                211     pw
                616     nz_3             ; Wort 3 Bit zyklisch links
                240     pw
                200     c7               ; unterste Triade = Ziffer d
                616     nz_12            ; d * 010000
                220     c_x              ; minus 010000: (d - 1) * 010000, bei d = 0 negativ
                200     c_m              ; auf 4 Bit begrenzen: d = 0 gibt 15 * 010000
                210     c_y              ; plus 010030: Code (d = 0: 16) * 010000 + 030 = Ausgabebefehl
put:            240     ex
                000     ex               ; ausführen, ex1 springt nach step
done:           000     pr               ; Rückkehr zum Aufrufer
c_jrk:          000     rueck_kz         ; / und Rücksprung im UP-LPR
as_b:           240     PB
                000     PB               ; ausführen, PB1 führt nach rs0 (/: Sprung nach ende_c)
init:           211     c_jpa            ; Eintritt (UP-LPR und 0262)
                240     PA1              ; PA1 := nach pa_ret
                211     c_jb
                240     PB1              ; PB1 := nach rs0
                211     c_jsx
                240     PX1              ; PX1 := nach sx
                211     c_jinc
                240     PS1              ; PS1 := nach inc
c_jb:           000     rs0              ; Nullzellen, ZR und Leitbefehl neu, weiter nach k1 (auch als Datenwort 000 rs0: PB1)
ew0:            210     lak              ; K1 = 0 und / im Aufruf 0262: Wort + Leitadresse
                240     wort             ; Wort merken
                211     hb0              ; AC := 000 h0
                240     kzz              ; kzz wieder für das umgebende UP-LPR
                211     c_jrk            ; AC := 000 rueck_kz
                240     ende_c           ; ende_c wieder für das umgebende UP-LPR
                211     wort             ; Wort zurückholen (bei / undefiniert)
                000     rueck_w          ; Rücksprung zum Aufrufer von 0262, Wort im AC
zs3:            006     zs1              ; 3. Bit: nächstes Zeichen (das Wort bleibt im AC)
pat_t:          dw      075734000000      ; Muster Triadendruck
pat_a:          dw      074000000000     ; Muster Adreßdruck: 4 Ziffern
k2ok:           210     c_la0            ; K2 * 01000 + 07706000 = Adresse von LAk
                240     k2adr
                251     0                ; AC := <LAk>
                240     lak
                000     eing             ; Ziffernschleife; eing löscht wort und AC und setzt V3 (Kommaphase Ziffern), das Wort ist seit k1 ohnehin 0
c_jew0:         000     ew0              ; K1 = 0 und / im Aufruf 0262
h2:             616     nz_9             ; K1 = 2: Wort * 01000 (Adresse * 01000)
                240     wort             ; merken
                211     k2adr            ; Adresse von LAk (K2 = 0: RA)
                210     c_st             ; plus 0240: Speicherbefehl 240 LAk (K2 = 0: 240 RA)
                240     PB               ; auf die Ausführungszelle PB (PS bleibt der Leitbefehl)
                330     c_lq             ; K2 = 1?
                170     h2z              ; ja: RA := 0
h2t:            211     wort             ; AC := Adresse * 01000
                000     PB               ; LAk := AC, PB1 führt nach rs0 (Leitbefehl neu, nächstes Wort)
                .STOP   0203             ; 0203: K1 = 3: Stopp 020 0203, solange kein Baustein einen Sprung einträgt (BZ = 0204 zeigt die Zelle)
                .STOP   0204             ; 0204: K1 = 4: Stopp 020 0204, solange kein Baustein einen Sprung einträgt (BZ = 0205 zeigt die Zelle)
                .STOP   0205             ; 0205: K1 = 5: Stopp 020 0205, solange kein Baustein einen Sprung einträgt (BZ = 0206 zeigt die Zelle)
                .STOP   0206             ; 0206: K1 = 6: Stopp 020 0206, solange kein Baustein einen Sprung einträgt (BZ = 0207 zeigt die Zelle)
                .STOP   0207             ; 0207: K1 = 7: Stopp 020 0207, solange kein Baustein einen Sprung einträgt (BZ = 0210 zeigt die Zelle)
                .STOP   0210             ; 0210: K1 = 8: Stopp 020 0210, solange kein Baustein einen Sprung einträgt (BZ = 0211 zeigt die Zelle)
                .STOP   0211             ; 0211: K1 = 9: Stopp 020 0211, solange kein Baustein einen Sprung einträgt (BZ = 0212 zeigt die Zelle)
pa_ret:         240     wort             ; Rückkehr aus einem Baustein (PA1): Ergebnis im AC merken
                641     nz_16            ; Nullzellen := 0 (ein Baustein kann sie verändert haben), löscht auch den AC
                211     j_k1             ; AC := 000 k1
                240     zr_c             ; ZR neu (die Adreßeingabe eines Bausteins hat es verstellt)
                211     wort             ; AC := Ergebnis des Bausteins
                000     PS               ; speichern; PS1 führt nach inc
                .STOP   0220             ; 0220: K1 = +: Stopp 020 0220, solange kein Baustein einen Sprung einträgt (BZ = 0221 zeigt die Zelle)
                000     ende_c           ; 0221: K1 = / (Versatz 021): UP verlassen
                .STOP   0222             ; 0222: K1 = B: Stopp 020 0222, solange kein Baustein einen Sprung einträgt (BZ = 0223 zeigt die Zelle)
                equ     0224
                .STOP   0224             ; 0224: K1 = D: Stopp 020 0224, solange kein Baustein einen Sprung einträgt (BZ = 0225 zeigt die Zelle)
inc:            211     RA               ; nach dem Speichern (PS1): RA plus eine Adresseinheit
                210     c_inc            ; plus 01000 (nächste Zelle; KEP-Zelle 0025)
                240     RA
                210     LAC              ; plus LA1 + 0240
                240     PS               ; PS := 240 auf die nächste Zelle (fällt nach k1 durch)
k1:             241     lak              ; Wortanfang: lak := 0 (bleibt sonst nach einem Wort mit K2 <> 0 stehen; Wortende als K1 oder K2 speichert Wort 0), AC := 0
                311     kzz              ; AC := kzz = 000 h0 (000 ew0 im Aufruf 0262), Vergleicher V1 = Kommaphase K1 (AC 0 < Konstante)
                240     k1h              ; k1h := Wortende bei K1 = 0
k1a:            111     tab              ; K1 lesen, Eingabe 2. Art: V := Vergleich 0 gegen T (K1 = 0 V3, K1 = 1..9 V1, + B D / V2); ein Komma springt (V1 bleibt) nach kodisp und von dort hierher zurück
                170     k2x              ; K1 = 0 (V3, häufigster Fall): K2 lesen
k1s:            616     nz_14            ; K1 <> 0: K1 * 01000
                330     c_3000           ; K1 >= 3?
                150     anschl           ; ja: Anschlusszelle
                210     c_jh0            ; k1h := hb0 + K1 (K1 = 1, 2)
                240     k1h
                211     c_la0            ; k2adr := Adresse von RA (K2 = 0)
                240     k2adr
k2x:            331     c_neg            ; AC := 0, Vergleicher V2 (AC 0 > negative Konstante) = Kommaphase K2
k2:             111     tab              ; K2 lesen, Eingabe 2. Art: V := Vergleich 0 gegen T (K2 = 0 V3, K2 = 1..9 V1, + B D / V2); ein Komma springt (V2 bleibt) nach kodisp und von dort nach k2x
                170     zs1              ; K2 = 0 (V3, häufigster Fall): Ziffernschleife (das Wort ist seit k1 0), Vergleicher V3 = Kommaphase Ziffern; lak bleibt 0 (seit k1)
                616     nz_14            ; K2 <> 0: K2 * 01000
                330     k14000           ; K2 <= 9? (KEP-Zelle 0037)
                140     k2ok
                330     c_21000          ; K2 = /?
                170     ende_c           ; ja: UP verlassen, nichts speichern
                000     k2x              ; + (B, D ungeprüft): überlesen, nächstes K2
c_blank:        dz      $zr              ; Blank-Ausgabebefehl
h2z:            241     RA               ; RA := 0, AC := 0
                000     h2t
az_eig_w:       000     up2              ; 0262: Anschlusszelle 0262 (Aufruf 025 0262, Wort im AC)
lpr:            240     rueck_kz         ; 0263: UP-LPR: Rückkehrwort sichern
                211     hb0              ; AC := 000 h0 (Wortende bei K1 = 0 im UP-LPR)
                240     kzz              ; K1 = 0 speichert (über PS)
                211     c_jrk            ; AC := 000 rueck_kz
lpr_e:          240     ende_c           ; / beendet das UP (gemeinsames Paar von lpr und up2, T1; up2 tritt hier mit AC = 000 ew0 ein)
                000     init
anschl:         330     c_21000          ; K1 >= 021000 (/, B, D)? (Vergleich zuerst: 210 ändert V nicht, so genügt ein 210 für beide Wege)
                210     c_az             ; AC := K1 * 01000 + 025 0200 = Befehl 025 (0200 + K1): Aufruf der Anschlusszelle (210 ändert V nicht)
                150     as_b             ; V2 oder V3 (K1 >= 021000): /, B, D ohne Speichern
                240     PA               ; auf die Ausführungszelle
                000     PA               ; ausführen, PA1 führt nach pa_ret
az_triadendr:   000     et               ; 0276: Anschlusszelle Triadendruck (alle 11 Ziffern, Gruppen zu 4)
c_y:            dw      010030           ; Ausgabebefehl 030 plus 1 im Adressfeld der Ziffer
tab:            dw      0                ; 0300: Ziffer 0 (T = d * 2^28; + B D / sind negativ)
                dw      02000000000      ; 0301: Ziffer 1
                dw      04000000000      ; 0302: Ziffer 2
                dw      06000000000      ; 0303: Ziffer 3
                dw      010000000000     ; 0304: Ziffer 4
                dw      012000000000     ; 0305: Ziffer 5
                dw      014000000000     ; 0306: Ziffer 6
                dw      016000000000     ; 0307: Ziffer 7
                dw      020000000000     ; 0310: Ziffer 8 (nur als K1 oder K2: Versatz 010)
                dw      022000000000     ; 0311: Ziffer 9 (Versatz 011)
                000     zr_c             ; 0312: ZR (Code 012): neues Wort (in der Adreßeingabe: neue Adresse)
c_jsx:          000     sx               ; PX1
c_jst:          000     step             ; Sprung in die Druckschleife (kopiert nach ex1)
                006     k1h              ; 0315: Doppelpunkt (Code 015): Wortende wie der Punkt: 1 Bit links, weiter über k1h
az_adr_eingab:  000     adr_eingab       ; 0316: Anschlusszelle Adreßeingabe (Aufruf 025 0316, Ergebnis im AC: Adresse * 01000)
                equ     0320
c_neg:          dw      040000000000     ; 0320: + (Code 020): Versatz 020; in den Ziffern überlesen (negativ); Vergleichswert für 331 (V2)
                equ     0322
                dw      044000000000     ; 0322: B (Code 022): Versatz 022
                equ     0324
                dw      050000000000     ; 0324: D (Code 024): Versatz 024
c_21000:        dw      021000           ; K1 = /, B, D (021000, 022000, 024000): ohne Speichern; K2 = / (Gleichheit)
hb0:            000     h0               ; K1 = 0: Wort fertig
                000     h1               ; K1 = 1: Sofortbefehl
                000     h2               ; K1 = 2: Adresse setzen
c_lq:           dw      07720240         ; 240 auf LA1: K2 = 1 erkennen
c_3000:         dw      03000            ; K1 >= 3 (Anschlusszelle)
                006     k1h              ; 0333: Punkt (Code 033): Wortende: 1 Bit links, weiter über k1h
kodisp:         616     nz_16            ; Komma: das Wort im AC wurde von 016 tab um 1 Bit zu weit gedreht, 32 Bit links (2 mal 16) = 1 Bit zurück (in K1 und K2 ist der AC ohne Belang)
                616     nz_16            ; zweite Hälfte der Drehung um 32 Bit
                170     zs1              ; V3 = Ziffernphase: nächstes Zeichen
                150     k2x              ; V2 = Kommaphase K2: K2 neu lesen
                000     k1a              ; V1 = Kommaphase K1: K1 neu lesen
pat_b:          dw      075600000000      ; Muster Befehlsdruck
aend:           616     nz_9             ; Ende der Adreßeingabe: Adresse * 01000 (bis 8 Ziffern)
                000     adr_rs           ; Rückkehr zum Aufrufer, Adresse im AC
c_st:           dw      0240             ; Operationscode Speichern
c_az:           dw      0200025          ; 0345: Befehl 025 mit Adresse 0200 (Basis des Aufrufs der Anschlusszelle 0200 + K1; in der Anschlusszelle steht ein Sprung zum Baustein)
                equ     0346
rs0:            641     nz_16            ; Nullzellen := 0 (ein Baustein kann sie verändert haben)
                211     j_k1             ; AC := 000 k1
                240     zr_c             ; ZR neu
                211     LA1              ; Leitbefehl neu (nach K1 = 2, B, D und beim Eintritt): LAC := LA1 + 0240
                210     c_st             ; plus Operationscode 240
                240     LAC
                210     RA               ; plus RA
                240     PS               ; PS := 240 auf LA1 + RA (PS1 = 000 inc)
j_k1:           000     k1               ; erstes Wort (auch als Datenwort 000 k1 gelesen)
c_jpa:          000     pa_ret           ; PA1: Rückkehr aus einem Baustein, Ergebnis speichern
                equ     0361
                dw      042000000000     ; 0361: / (Code 061): Versatz 021
up2:            240     rueck_w          ; Eintritt über 0262: Rückkehrwort sichern (eigene Zelle)
                211     c_jew0           ; AC := 000 ew0
                240     kzz              ; K1 = 0 liefert nur den AC
                000     lpr_e            ; weiter mit dem Paar am Ende von lpr (T1): 240 ende_c (/ liefert nichts, Wort undefiniert), 000 init
c_x:            dw      010000           ; Ausgabebefehl: 1 im Adressfeld der Ziffer (010000 = 1 * 2^12)
h0:             210     lak              ; Wort + Leitadresse
                000     PS               ; speichern: PS1 führt nach inc
                equ     0372
                006     k1h              ; 0372: Blockmarke (Code 072): Wortende
                000     kodisp           ; 0373: Komma (Code 073): Phase am Vergleicher erkennen (V3 Ziffern, V2 K2, V1 K1)
c_jae:          000     aend             ; Wortende der Adreßeingabe
                006     k1h              ; 0375: Tab (Code 075): Wortende
aeing:          001     eing             ; AC löschen, Ziffernschleife (auch als Datenwort 001 eing gelesen)
c7:             dw      07               ; Maske einer Triade

                end
