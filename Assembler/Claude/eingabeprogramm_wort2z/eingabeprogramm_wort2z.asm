; eingabeprogramm_wort2z.asm - Worteingabe (11 Oktaltriaden) wie eingabeprogramm_wort, davor zwei Einzelzeichen (Steuerzeichen 1 und 2), alles über K1 (Leser 1)
;
; Zweck:    Vor der Worteingabe werden zwei Zeichen gelesen, je mit einem eigenen Eingabebefehl (011), ohne Schleife und ohne Verschiebung:
;           1. Zeichen: 0 bis 9, + / b d  (Wert in die Arbeitszelle z1)   Sprung: ZWR, :, Blockmarke (je Dummy-Stopp), Punkt (Ende mit Wert 0)
;           2. Zeichen: 0 bis 9           (Wert in die Arbeitszelle z2)   Sprung: ZWR (Dummy-Stopp), Punkt (Ende mit Wert 0)
;           Danach (AC gelöscht) die Worteingabe wie in eingabeprogramm_wort (Zelle eing).
; Rückgabe: Das UP eig_w_kz (Eingabe eines Wortes mit Kennzeichen; Aufrufstelle 0262: 025 eig_w_kz) ist bei 0146 zu Ende und kehrt mit 000 rueck_eig_w (0156) zum Aufrufer zurück. Der Aufrufer findet:
;           kz1 = Zelle z1 (7603): das 1. Zeichen als Eingabecode (Ziffer 0 bis 9 = 0 bis 011, + 020, b 022, d 024, / 061; Punkt als 1. Zeichen: 0),
;           kz2 = Zelle z2 (7605): das 2. Zeichen als Eingabecode (gleiche Codes; Punkt als 2. Zeichen: 0),
;           der Oktalwert des eingegebenen Wortes = Zelle wort_erg (7636), 11 Oktalziffern (Punkt ohne Ziffern: 0); der AC enthält am Rücksprung denselben Wert (240 ändert den AC nicht).
;           kz1 und kz2 sind in diesem UP NICHT geprüft; die Prüfung steht am Anfang des UP kz_eingabe (Aufrufstelle 0263, folgt als Nächstes). Das UP braucht beim Aufruf nichts im AC.
; Lage:     Das ganze Programm liegt im Bereich 0040 bis 0377 (Festlegung des Inhabers 12.11.2026; die frühere Lage auf 3000 bis 3305 entfällt), nur das Testhauptprogramm haupt (2000) und die Arbeitszellen
;           (7603, 7605, 7636, abs-Symbole ab 7700) liegen außerhalb. Alle Adressen sind gegenüber der Lage auf 3000 um Vielfache von 040 verschoben: Der Sektor (Adresse mod 040) und damit jede gemessene Zeit bleibt gleich.
;           Block A (früher 3000 bis 3026) = 0140 bis 0166: Worteingabe eing, UP eig_w_kz (Einstieg 0147), Rückkehrzelle rueck_eig_w, Dummy-Ziele, Punkt-Wege; UP kz_eingabe (Einstieg) 0167 bis 0173, Rückkehrzelle rueck_kz
;           0161.   ztab (früher 3040) =
;           0040, zwr 0052, Punkt 0073.
;           Prüfblöcke: ok2 0104 (früher 3304), ok1 0113, ok1b 0117, pruef 0124 (früher 3053, 3057, 3064).   Tabellen: tab1 0200 (früher 3100), tab2 0300 (früher 3200), je auf 0100-Grenze (Zelle = Tabellenanfang ODER Eingabecode).
;           Die festen Zellen des BIS (0053, 0100, 0262, 0263, 0276, 0316) liegen nur auf Codes, die kein zugelassenes Zeichen sind (Offset 013, 0, 062, 063, 076, 016): keine Kollision mit den Tabellen und mit ztab.
; Ablage:   Der Wert eines Zeichens ist sein Eingabecode (Kodetabellen 1.4, oktal): Ziffer 0 bis 9 = 0 bis 7, 010, 011 (also der Ziffernwert), + = 020, b = 022, d = 024, / = 061.
;           Zeichen mit Sprungumstellung (ZWR 012, : 015, Punkt 033, Blockmarke 072) springen auf ihre Tabellenzelle; die liegt hier als Sprungbefehl 000.
; Punkt:    Beendet die Eingabe sofort mit dem Wert 0: Der Eingabebefehl 011 löscht den AC, die Tabellenzelle springt nach pkt1 (0164, 1. Zeichen) bzw. pkt2 (0165, 2. Zeichen).
;           Punkt als 1. Zeichen setzt z1 und z2 auf 0 (240 z1, 240 z2), Punkt als 2. Zeichen setzt z2 auf 0 (z1 behält das 1. Zeichen); dann Sprung nach fortsetzung (0144): AC = 0 nach wort_erg, dann die Prüfung.
; Dummy:    Die Sprünge ZWR (1. und 2. Zeichen) enden vorläufig auf je einem Stopp (d1_zwr 0160, d2_zwr 0163); dort kommt später der Auswertungscode hin. BZ nach dem Stopp = Adresse + 1 zeigt, welcher Sprung genommen wurde.
; Programmstück (UP kz_eingabe, Aufrufstelle 0263, erster Ausbau): Schleife bis K1 = /. Einstieg 0167: Rückkehrwort sichern, Nullspur löschen (für die Verschiebung 616 nz_9), LB1 := 000 kz_gesp, Leitbefehl bauen (LB := LA1 +
;           RA + 0240).
;           In der Schleife (kz_schl 0253): 1. Wort mit Kennzeichen lesen (025 eig_w_kz), 2. Prüfung von z1 und z2, 3. Verarbeitung nach K1: 0 = Wort speichern, / = Ende (Rücksprung über rueck_kz), 1 und 2 = Dummy-Stopp (BZ
;           0111, noch nicht programmiert).
;           K1 = 0: K2 = 0 Wort unverändert, K2 = 1 bis 9 die K2-te Leitadresse LAk zum Wort addieren (616 nz_9 schiebt K2 um 9 Bit, plus (LA1 - 1) * 01000 gibt die Adresse von LAk im Adressfeld, 251 liest LAk); K2 = / bei
;           K1 = 0: Dummy-Stopp (BZ 0351).
;           Gespeichert wird mit dem Leitbefehl LB (240 auf LA1 + RA) und LB1 (000 kz_gesp): danach RA := RA + 01000 und LB neu. LA1 bis LA9 und RA setzt später die Adresseneingabe (K1 = 2); im Test setzt sie das
;           Testhauptprogramm haupt.
; Prüfung:  Nach jedem gelesenen Wort werden z1 und z2 geprüft (pruef 0124): K1 darf 0, 1, 2, / sein, K2 0 bis 9 oder /; jeder andere Wert (3 bis 9, +, b, d bei K1; + b d bei K2) springt nach 0000 (Neustart: ANWAHL K1, dann
;           0001 nach kz_schl 0253: das nächste Wort wird gelesen).
;           Punkt und ZWR sind als Sprungzeichen an beiden Stellen zulässig (Punkt: Ende mit z1/z2 = 0, also Wort 0 mit K1 = 0, K2 = 0; ZWR: Dummy-Stopp); : und Blockmarke springen aus ihrer Tabellenzelle direkt nach 0000.
; Arbeitszellen: z1, z2 und wort_erg liegen auf der Arbeitsspur 7600 (Einzelzellen mit Trommelzeitgrund, spa-Muster wie in eingabeprogramm_wort): Der Operand eines Speicherbefehls 240
;           liegt zeitoptimal auf dem Sektor des Befehls + 032 (mod 040): 240 auf 0151 (Sektor 011) -> z1 auf 7603, 240 auf 0153 (Sektor 013) -> z2 auf 7605, 240 auf 0144 (Sektor 04) -> wort_erg auf 7636.
;           Alle drei vom Assembler berechnet ($CALCO, adr()); Voraussetzung ist die $-Zeile ($SET). Die Spur 7640 bis 7677 bleibt frei.
; Zeit:     Der Rücksprung 001 eing auf 0154 (Sektor 014 + 024 = 040 = 0, also Sektor von eing) braucht ohne Wartezeit 4 Takte. Die Wartezeit vor 0151 und 0153 hängt vom Zeichen ab
;           (Operandsektor der Tabellenzelle), das ist nicht wählbar.
; Zeitoptimale Lage der Prüfung: Die Operanden (z1 7603, z2 7605, wort_erg 7636, k_zwei 0202, k_neun 0211) liegen fest; verschoben werden die BEFEHLSBLÖCKE, hier mit festen Adressen (equ), nicht mit spa/adr().
;           Gesucht wurde mit einem Rechenmodell über alle Sektorlagen (Sektor n liegt 5n mod 32 Takte nach Sektor 0; Sprung 4 Takte; 211: Operandzugriff ab Takt 2, 330: ab Takt 1): ohne Füllsprung mindestens 122 Takte,
;           mit EINEM Füllsprung zwischen 211 z2 und 330 k_neun (0114) 90 Takte, das Minimum. Gewählt (Sektor = Adresse mod 040): pruef 0124 (Sektor 024), ok1 0113 (013), ok1b 0117 (017), ok2 0104 (04).
;           Gemessen im GRAFIK-Interpreter in der alten Lage auf 3000: 91 Takte vom Sprung zur Prüfung bis Phase III des Stopps (90 bis zum Ende von 211 wort_erg); Nachmessung in der neuen Lage siehe aufgabe.
;           Fehlerzweige (330 k_schr, 170, 000 anfang) und der Pfad K1 = / sind nicht zeitoptimiert. Ändert sich der Sektor von fortsetzung, z1, z2, wort_erg, k_zwei oder k_neun, muss die Suche neu laufen.
;           Rückkehr in die Prüfung (Lieferung 033): Das Wort kommt jetzt aus der Schleife: 0146 -> 000 rueck_eig_w (0156) -> Rückkehrwort 000 0254 -> 000 pruef. Nach dem Rechenmodell (025 und 000 wie Sprung, 240 und 311 wie
;           211, am Protokoll geeicht) braucht dieser Weg von 0146 bis zum Ende
;           von 311 z1 in ok2 147 Takte (Modell); rueck_eig_w 0156 (Sektor 14) und die Sprungzelle 0254 (Sektor 12) liegen auf einer der gleich schnellen Lagen. Die Zeit der Verarbeitung (K1 = 0 mit K2, Speichern, RA, LB)
;           ist noch nicht optimiert.
; Ablauf:   Start über haupt (2000, #BZ=1777): ANWAHL K1, Leitadressen LA1 bis LA9 und RA setzen, 025 0263 -> 0167 UP kz_eingabe -> lb_neu (0247) -> kz_schl 0253: 025 eig_w_kz (0147: 240 rueck_eig_w, z1, z2, Worteingabe) -> 0146
;           Rücksprung -> 0254 -> pruef 0124 -> ok2 0104:
;           311 z1: K1 = 0 -> h0 (0344), K1 = / -> 170 rueck_kz (Rücksprung nach 0264, Stopp), sonst Stopp 0110. h0: K2 = 0 -> 0356 (Wort laden), K2 = 1 bis 9 -> 0351 (LAk addieren), K2 = / -> Stopp 0350; beide Wege enden in
;           000 LB: LB speichert, LB1 springt nach kz_gesp (0244): RA + 01000,
;           lb_neu, dann weiter mit kz_schl (nächstes Wort). Ungültige Eingaben (000 anfang): 0000 ANWAHL K1 -> 0001 -> kz_schl.
; Belegt:   0000-0001 (Block 0000-0037 für den Optimierer gesperrt), 0040-0047, 0052, 0053, 0060-0063, 0073, 0100, 0104-0110, 0113-0114, 0117-0135, 0140-0154, 0156, 0160-0161, 0163-0173, 0200-0212, 0215, 0220, 0222, 0224, 0233,
;           0240-0254, 0261-0264, 0272, 0276, 0300-0312, 0315-0316, 0320, 0322, 0324, 0333, 0340-0357, 0361-0365, 0372, 2000-2027, 7603, 7605, 7636.
; BIS-Struktur (Vorbereitung der Variante v8, Auftrag des Inhabers 12.11.2026): feste Zellen 0053, 0100, 0262, 0263, 0276 (je `025 <UP>`, Aufrufstelle des UP) und 0316 (`000 adr_eingab`). Jedes UP, auch jedes Dummy-UP,
;           braucht beim Aufruf nichts
;           im AC und sorgt selbst für seine Rückkehrzelle: erste Zeile `240 <Rückkehrzelle>` sichert das Rückkehrwort des 025, die Rückkehrzelle (db 1) enthält zur Laufzeit `000 <Rückkehradresse>`, zurück geht es mit `000
;           <Rückkehrzelle>`.
;           Dummy-UP für die noch fehlenden UP (up_befdruck 0060, up_adr_druck 0132, triadendruck 0240, adr_eingab 0340, je 4 Zellen: Sicherung, Stopp, Rücksprung, Rückkehrzelle; endgültiger Platz später im Bereich 0040-0377).
;           Testhauptprogramm haupt auf 2000 (ANWAHL K1, Leitadressen und RA setzen, 025 0263, Stopp), Start mit BZ 2000 (;#BZ=1777 und Tastenfolge H M+ E M- R: E zählt BZ um 1 weiter). Aufrufstelle 0262 (025 eig_w_kz) ist
;           für ein einzelnes Wort, 0263 (025 kz_eingabe) für ein
;           Programmstück; die Programmstück-Schleife ruft eig_w_kz selbst auf (025 eig_w_kz, nicht über 0262).
;           kz_eingabe kehrt bei K1 = / nach 0264 zurück (Dummy-Stopp 0264).
;           Der Test läuft über haupt (2000) und prüft Leitadressen, die gespeicherten Wörter 1000 bis 1012, RA, LB und die Rückkehrzellen; Band: erst ein ungültiges Wort (K1 = +), dann 11 Wörter mit K1 = 0 (K2 = 0, 1 bis 9,
;           3 mit Ziffern), dann / .
;           Die Warnungen "Symbol ... nie verwendet" für die abs-Symbole und die Anschlusszellen sind gewollt (Anschlusspunkte für spätere Bausteine).
;#DOK-0001 Programmstückeingabe: ungültiges Wort + 5 .., dann 11 Wörter mit K1 = 0 und K2 = 0 bis 9 auf 1000 bis 1012 gespeichert, RA = 013000, Ende mit / ., Stopp 0264 (alt: Zwei Einzelzeichen 1 5, dann Worteingabe 7 6 5 4
;           3 2 1 0 4 5 6 Punkt (davor 1 2 3 ZWR): z1 = 1, z2 = 5, AC und wort_erg = 76543210456, Prüfung gültig (über 0262 und 0263), Stopp 0105
;#SPEI-0001 0040-0047
;#SPEI-0001 0052-0053
;#SPEI-0001 0060-0063
;#SPEI-0001 0073-0073
;#SPEI-0001 0100-0100
;#SPEI-0001 0104-0110
;#SPEI-0001 0113-0114
;#SPEI-0001 0117-0135
;#SPEI-0001 0140-0154
;#SPEI-0001 0156-0156
;#SPEI-0001 0160-0161
;#SPEI-0001 0163-0173
;#SPEI-0001 0200-0212
;#SPEI-0001 0215-0215
;#SPEI-0001 0220-0220
;#SPEI-0001 0222-0222
;#SPEI-0001 0224-0224
;#SPEI-0001 0233-0233
;#SPEI-0001 0240-0254
;#SPEI-0001 0261-0264
;#SPEI-0001 0272-0272
;#SPEI-0001 0276-0276
;#SPEI-0001 0300-0312
;#SPEI-0001 0315-0316
;#SPEI-0001 0320-0320
;#SPEI-0001 0322-0322
;#SPEI-0001 0324-0324
;#SPEI-0001 0333-0333
;#SPEI-0001 0340-0357
;#SPEI-0001 0361-0365
;#SPEI-0001 0372-0372
;#SPEI-0001 1000-1013
;#SPEI-0001 2000-2027
;#SPEI-0001 7600-7605
;#SPEI-0001 7636-7636
;#SPEI-0001 7700-7713
;#PROT STUFE=2
;#TROMMEL=LEER
;#BZ=1777                      # Start bei 2000: die Tastenfolge M+ E zählt BZ um 1 weiter
;#TASTENFOLGE H M+ E M- R
; --leser1 Test-virtuelleGeraete/Leser1/eingabeprogramm_wort2z.txt

$SET einzel 032
                start                    ; Zählung beginnt bei 0000

; Arbeitszellen des BIS (Symbole mit abs: keine Objektcodeausgabe, aber die Zellen sind benutzt; das BIS belegt sie durch Eingabe von 2x aaaa. vor der Benutzung,
; nach dem Verlassen des BIS ist ihr Wert undefiniert). Alle liegen ab 07700 (Optimierer gesperrt ab 07600); keine Kollision mit 7603, 7605, 7636 (Prüfung Belegt: im Kopf).
LB:             abs     07700            ; Leitbefehl (240 mit Adresse), Folgezelle LB1 enthält den Rücksprung
LB1:            abs     07701            ; Sprung zurück ins Programm nach der Abarbeitung des Leitbefehls
RA:             abs     07702            ; Relativadresse (Wert = Adresse * 01000), Anfangswert 0, nach jedem gespeicherten Wort + 01000
LA1:            abs     07703            ; 1. Leitadresse (Wert = Adresse * 01000)
LA2:            abs     07704            ; 2. Leitadresse
LA3:            abs     07705            ; 3. Leitadresse
LA4:            abs     07706            ; 4. Leitadresse
LA5:            abs     07707            ; 5. Leitadresse
LA6:            abs     07710            ; 6. Leitadresse
LA7:            abs     07711            ; 7. Leitadresse
LA8:            abs     07712            ; 8. Leitadresse
LA9:            abs     07713            ; 9. Leitadresse
R1:             abs     07773            ; Register 1: Übergabezelle für Unterprogramme, wird bei Gebrauch neu belegt
R3:             abs     07774            ; Register 3: Übergabezelle für Unterprogramme
R2:             abs     07776            ; Register 2: Übergabezelle für Unterprogramme
nullspur:       abs     07640            ; Nullspur (441: alle 32 Zellen := 0)
nz_9:           abs     07653            ; 616: 9 Linksverschiebungen (Sektor 013 der Nullspur)

; Startstück: Anwahl K1 (Leser 1), dann Sprung zu kz_schl (nächstes Wort lesen, Ziel aller ungültigen Eingaben). begin ... bend mit db 036 (ohne FILL) hält den Bereich 0000 bis 0037 (feste Zellen des BIS)
; vor dem Optimierer frei: Der Block belegt 0000 bis 0037, db erzeugt keinen Objektcode.
                begin
anfang:         ANWAHL  K1               ; Zelle 0000: Kanal K1 (Leser 1) anwählen, 030 04600 (Ziel aller ungültigen Eingaben)
                .JMP    kz_schl          ; Zelle 0001: Sprung nach kz_schl (0253): das nächste Wort mit Kennzeichen lesen
                db      036              ; Zellen 0002 bis 0037 freihalten
                bend

; Feste Zellen des BIS (Festlegung des Inhabers 12.11.2026): 0053, 0100, 0262, 0263, 0276 enthalten `025 <UP>` (Aufrufstelle des UP), 0316 enthält `000 adr_eingab`.
; Jedes UP, auch jedes Dummy, braucht beim Aufruf nichts im AC und sorgt selbst für seine Rückkehr: Es beginnt mit `240 <Rückkehrzelle>` (sichert das Rückkehrwort des 025, Handbuch 5.3),
; die Rückkehrzelle (db 1) enthält zur Laufzeit `000 <Rückkehradresse>`, zurück geht es mit `000 <Rückkehrzelle>`. Beim Dummy steht dazwischen der Stopp; nach Fortsetzen (Start) geht es zurück.
; Die Dummy-UP stehen im Bereich 0040 bis 0377; sie bekommen später dort ihren endgültigen Platz.
                equ     0053
az_befdruck:    025     up_befdruck      ; 0053: UP Befehlsdruck
                equ     0060
up_befdruck:    240     rueck_befdruck   ; 0060: Dummy up_befdruck: Rückkehrwort sichern
                .STOP   0                ; 0061: Stopp (BZ 0062)
                000     rueck_befdruck   ; 0062: Rücksprung zum Aufrufer (nach Fortsetzen)
rueck_befdruck: db      1                ; 0063: Rückkehrzelle (Laufzeit: 000 <Rückkehradresse>)
                equ     0100
az_adr_druck:   025     up_adr_druck     ; 0100: UP Adreßdruck
                equ     0132
up_adr_druck:   240     rueck_adr_druck  ; 0132: Dummy up_adr_druck: Rückkehrwort sichern
                .STOP   0                ; 0133: Stopp (BZ 0134)
                000     rueck_adr_druck  ; 0134: Rücksprung zum Aufrufer (nach Fortsetzen)
rueck_adr_druck: db     1                ; 0135: Rückkehrzelle
                equ     0240
triadendruck:   240     rueck_triaden    ; 0240: Dummy triadendruck: Rückkehrwort sichern
                .STOP   0                ; 0241: Stopp (BZ 0242)
                000     rueck_triaden    ; 0242: Rücksprung zum Aufrufer (nach Fortsetzen)
rueck_triaden:  db      1                ; 0243: Rückkehrzelle
                equ     0262
az_eig_w_kz:    025     eig_w_kz         ; 0262: Eingabe eines Wortes mit Kennzeichen (UP eig_w_kz, Rückkehr nach 0263)
az_kz_eingabe:  025     kz_eingabe       ; 0263: Eingabe eines Programmstückes mit Kennzeichen (UP kz_eingabe, Rückkehr nach 0264)
                equ     0264
d_ende:         .STOP   0                ; 0264: Dummy: Rückkehr der Programmstückeingabe (K1 = /), BZ 0265
                equ     0276
az_triadendr:   025     triadendruck     ; 0276: Triadendruck
                equ     0316
az_adr_eingab:  000     adr_eingab       ; 0316: Adresseneingabe (Offset 016 gehört keinem zugelassenen Zeichen)
                equ     0340
adr_eingab:     240     rueck_adr_eing   ; 0340: Dummy adr_eingab: Rückkehrwort sichern
                .STOP   0                ; 0341: Stopp (BZ 0342)
                000     rueck_adr_eing   ; 0342: Rücksprung zum Aufrufer (nach Fortsetzen)
rueck_adr_eing: db      1                ; 0343: Rückkehrzelle

; Hauptprogramm zum Test der UP des BIS (nur in der Entwicklung): Start mit BZ 2000 (;#BZ=1777 und Tastenfolge H M+ E M- R: E zählt BZ um 1 weiter). Es setzt RA := 0 und die Leitadressen LA1 bis LA9 (Adresseneingabe, K1 = 2,
;           folgt später) und ruft über 0263 die Programmstückeingabe auf
                equ     02000
haupt:          ANWAHL  K1               ; 2000: Kanal K1 (Leser 1) anwählen
                241     RA               ; 2001: RA := 0, AC := 0
                211     c_ha1            ; 2002: AC := Adresse 01000 mal 01000 (Hauptleitadresse)
                240     LA1              ; 2003: LA1 := 01000000
                210     c_hd             ; 2004: plus 0100 Adresseinheiten
                240     LA2              ; 2005: LA2
                210     c_hd             ; 2006: plus 0100 Adresseinheiten
                240     LA3              ; 2007: LA3
                210     c_hd             ; 2010: plus 0100 Adresseinheiten
                240     LA4              ; 2011: LA4
                210     c_hd             ; 2012: plus 0100 Adresseinheiten
                240     LA5              ; 2013: LA5
                210     c_hd             ; 2014: plus 0100 Adresseinheiten
                240     LA6              ; 2015: LA6
                210     c_hd             ; 2016: plus 0100 Adresseinheiten
                240     LA7              ; 2017: LA7
                210     c_hd             ; 2020: plus 0100 Adresseinheiten
                240     LA8              ; 2021: LA8
                210     c_hd             ; 2022: plus 0100 Adresseinheiten
                240     LA9              ; 2023: LA9
                025     az_kz_eingabe    ; 2024: Aufruf der Zelle 0263 (kz_eingabe, Rückkehr nach 0264)
                .STOP   0                ; 2025: wird nicht erreicht (nach dem Rücksprung steht der Stopp auf 0264)
c_ha1:          dw      01000000         ; 2026: Hauptleitadresse 01000 (Adresse mal 01000)
c_hd:           dw      0100000          ; 2027: Abstand der Leitadressen: 0100 Adresseinheiten
; Worteingabe (unverändert aus eingabeprogramm_wort, Lage 0140 statt 3000)
                equ     0140
eing:           010     ztab             ; 0140: ein Zeichen lesen (Tabellenzelle ztab ODER Zeichencode), zum AC addieren, keine Verschiebung
                006     schieb2          ; 0141: zyklische Linksverschiebung 1 von 3
schieb2:        006     schieb3          ; 0142: zyklische Linksverschiebung 2 von 3
schieb3:        006     eing             ; 0143: zyklische Linksverschiebung 3 von 3, zurück zum Lesen des nächsten Zeichens
fortsetzung:    240     wort_erg         ; 0144: eingegebenes Wort (bei Punkt vorab: 0) nach wort_erg (7636) speichern
                .NOP    0001             ; 0145: Diagnoseausgabe (nur im Test)
eig_w_ende:     000     rueck_eig_w      ; 0146: Ende von eig_w_kz: Rücksprung zum Aufrufer (kz1 in z1, kz2 in z2, Wort in wort_erg und im AC)

; Die zwei Einzelzeichen vor dem Wort: UP eig_w_kz (Eingabe eines Wortes mit Kennzeichen, Aufruf 025 eig_w_kz von 0262)
                equ     0147
eig_w_kz:       240     rueck_eig_w      ; 0147: Rückkehrwort sichern, weiter mit 0150
                011     tab1             ; 0150: 1. Zeichen lesen (AC gelöscht, Tabellenzelle tab1 ODER Zeichencode, Wert in den AC)
sp1:            240     z1               ; 0151: Wert nach z1 (7603, Sektor 011 + 032)
ein2:           011     tab2             ; 0152: 2. Zeichen lesen
sp2:            240     z2               ; 0153: Wert nach z2 (7605, Sektor 013 + 032)
                001     eing             ; 0154: AC löschen, weiter mit der Worteingabe (0140, 4 Takte ohne Wartezeit)
                equ     0156
rueck_eig_w:    db      1                ; 0156: Rückkehrzelle von eig_w_kz (Laufzeit: 000 <Rückkehradresse>); Rücksprung 000 rueck_eig_w bei 0146

; Dummy-Ziele der Sprünge (später Auswertungscode)
                equ     0160
d1_zwr:         .STOP   0                ; 0160: ZWR als 1. Zeichen
                equ     0163
d2_zwr:         .STOP   0                ; 0163: ZWR als 2. Zeichen

; Punkt als 1. oder 2. Zeichen: Merkzellen auf 0 setzen (AC ist durch 011 schon 0, der Sprung ändert ihn nicht), dann Ende wie Punkt in der Worteingabe
                equ     0164
pkt1:           240     z1               ; 0164: Punkt als 1. Zeichen: z1 := 0, läuft weiter in pkt2
pkt2:           240     z2               ; 0165: Punkt als 2. Zeichen (Einsprung hier): z2 := 0
                000     fortsetzung      ; 0166: AC = 0 nach wort_erg, weiter mit dem Rücksprung (0146)

; UP kz_eingabe (Aufrufstelle 0263: Eingabe eines Programmstückes mit Kennzeichen): Einstieg (nur beim Aufruf), danach die Schleife ab kz_schl (Block bei 0244)
                equ     0167
kz_eingabe:     240     rueck_kz         ; 0167: Rückkehrwort sichern (000 0264 von der Aufrufstelle 0263)
                441     nullspur         ; 0170: Nullspur := 0 (für die Verschiebung 616 nz_9), löscht auch den AC
                211     c_jg             ; 0171: AC := Sprungbefehl 000 kz_gesp
                240     LB1              ; 0172: LB1 := 000 kz_gesp (der Leitbefehl springt nach dem Speichern dorthin)
                000     lb_neu           ; 0173: Leitbefehl bauen, dann die Schleife
                equ     0161
rueck_kz:       db      1                ; 0161: Rückkehrzelle von kz_eingabe (Laufzeit: 000 <Rückkehradresse>); Rücksprung bei K1 = / mit 170 rueck_kz (0107)

; Arbeitszellen auf der Arbeitsspur 7600, je zeitoptimal zum zugehörigen Speicherbefehl (Sektor des Befehls + 032 mod 040)
                equ     07600
z1:             spa     $CALCO((adr(sp1)+$V(einzel))&037) ; 7603: 1. Zeichen
                db      1                ; 7603: Wert des 1. Zeichens
z2:             spa     $CALCO((adr(sp2)+$V(einzel))&037) ; 7605: 2. Zeichen
                db      1                ; 7605: Wert des 2. Zeichens
wort_erg:       spa     $CALCO((adr(fortsetzung)+$V(einzel))&037) ; 7636: Ergebnis
                db      1                ; 7636: Ergebnis, 11 Oktalziffern (wird beschrieben, kein Anfangswert nötig)

; Konstanten zur Eingabe der acht verschiedenen Oktalziffern (Ziffer mal 8 hoch 10)
                equ     0040
ztab:           dw      00               ; 0040: Ziffer 0
                dw      010000000000     ; 0041: Ziffer 1
                dw      020000000000     ; 0042: Ziffer 2
                dw      030000000000     ; 0043: Ziffer 3
                dw      040000000000     ; 0044: Ziffer 4
                dw      050000000000     ; 0045: Ziffer 5
                dw      060000000000     ; 0046: Ziffer 6
                dw      070000000000     ; 0047: Ziffer 7

; ZWR in der Worteingabe (Zeichencode 012, ztab+012)
                equ     0052
zwr:            001     eing             ; 0052: AC löschen, Sprung zum Programmanfang 0140

; Prüfung von K1 und K2 am Programmende (Werte der Eingabecodes: Ziffern 0 bis 9 = 0 bis 011, / = 061); Vergleichsoperanden sind Tabellenzellen von tab1 (k_zwei, k_neun, k_schr)
; Die vier Befehlsblöcke liegen auf Sektoren, die das Rechenmodell für den ganzen Hauptpfad gesucht hat (Begründung und Zahlen siehe Kopf); die Adressen stehen fest (equ)
; 1. Block: K1 prüfen (Einsprung aus kz_eingabe, Sprung 0170)
                equ     0124
pruef:          211     z1               ; 0124: AC := K1 (Sektor 024)
                330     k_zwei           ; 0125: Vergleich mit 2 (keine Operation)
                140     ok1              ; 0126: K1 <= 2: gültig (0, 1, 2)
                330     k_schr           ; 0127: Vergleich mit 061 (/)
                170     ok1              ; 0130: K1 = /: gültig
                000     anfang           ; 0131: K1 ungültig: Sprung nach 0000
; 2. Block: K2 holen, dann Füllsprung (211 z2 und 330 k_neun verlangen unvereinbare Sektoren)
                equ     0113
ok1:            211     z2               ; 0113: AC := K2 (Sektor 013)
                000     ok1b             ; 0114: Füllsprung zum 3. Block (eine Zelle mehr, Zeit vor Speicherplatz)
; 3. Block: K2 prüfen
                equ     0117
ok1b:           330     k_neun           ; 0117: Vergleich mit 9 (011) (Sektor 017)
                140     ok2              ; 0120: K2 <= 9: gültig (0 bis 9)
                330     k_schr           ; 0121: Vergleich mit 061 (/)
                170     ok2              ; 0122: K2 = /: gültig
                000     anfang           ; 0123: K2 ungültig: Sprung nach 0000
; 4. Block (Sektor 04): Verarbeitung nach K1. 311 z1 lädt K1 und setzt V3 genau bei K1 = 0; K1 = / endet das UP mit 170 auf die Rückkehrzelle, K1 = 1 oder 2 enden vorläufig im Stopp
                equ     0104
ok2:            311     z1               ; 0104: AC := K1, V3 bei K1 = 0
                170     h0               ; 0105: K1 = 0: Wort speichern (0344)
                330     k_schr           ; 0106: Vergleich mit 061 (/)
                170     rueck_kz         ; 0107: K1 = /: Ende der Programmstückeingabe, Sprung auf die Rückkehrzelle (000 0264)
                .STOP   0                ; 0110: Dummy: K1 = 1 oder 2 noch nicht programmiert, BZ 0111

; Wort speichern (K1 = 0): K2 = 0 Wort unverändert, K2 = 1 bis 9 plus K2-te Leitadresse; gespeichert wird mit dem Leitbefehl LB (240 auf LA1 + RA), LB1 springt nach kz_gesp
                equ     0344
h0:             311     z2               ; 0344: AC := K2, V3 bei K2 = 0
                170     sp0              ; 0345: K2 = 0: Wort unverändert speichern
                330     k_neun           ; 0346: Vergleich mit 9 (011)
                140     la_add           ; 0347: K2 <= 9: K2-te Leitadresse addieren
                .STOP   0                ; 0350: Dummy: K2 = / bei K1 = 0 noch nicht programmiert, BZ 0351
la_add:         616     nz_9             ; 0351: AC := K2 * 01000 (9 Bit zyklisch links über die Nullspur)
                210     c_la             ; 0352: plus (LA1 - 1) * 01000: Adresse von LAk im Adressfeld
                251     0                ; 0353: R-Lesebefehl: AC := LAk (k = K2)
                210     wort_erg         ; 0354: plus Wort
sp:             000     LB               ; 0355: speichern mit dem Leitbefehl (LB: 240 auf LA1 + RA, LB1: 000 kz_gesp)
sp0:            211     wort_erg         ; 0356: AC := Wort (K2 = 0)
                000     LB               ; 0357: speichern mit dem Leitbefehl

; Schleife: nach dem Speichern RA + 01000 und Leitbefehl neu (LB := LA1 + RA + 0240), dann das nächste Wort lesen; die Sprungzelle 0254 ist das Rückkehrziel von eig_w_kz
                equ     0244
kz_gesp:        211     RA               ; 0244: Relativadresse
                210     c_inc            ; 0245: plus 01000 (nächste Zelle)
                240     RA               ; 0246: RA := RA + 01000
lb_neu:         211     LA1              ; 0247: Hauptleitadresse
                210     RA               ; 0250: plus Relativadresse
                210     c_lb0            ; 0251: plus 0240 (Speicherbefehl)
                240     LB               ; 0252: Leitbefehl neu
kz_schl:        025     eig_w_kz         ; 0253: Wort mit Kennzeichen lesen (z1, z2, wort_erg und AC), Rückkehr nach 0254
                000     pruef            ; 0254: weiter mit der Prüfung von z1 und z2 (0124)

; Konstanten der Programmstückeingabe
                equ     0362
c_jg:           000     kz_gesp          ; 0362: Sprungbefehl nach kz_gesp (wird nur in LB1 kopiert, nicht ausgeführt)
c_lb0:          dw      0240             ; 0363: Anfangswert des Leitbefehls (240 = Speichern)
c_inc:          dw      01000            ; 0364: eine Adresseinheit im Adressfeld
c_la:           dw      07702000         ; 0365: (LA1 - 1) = 7702, in das Adressfeld geschoben

; Punkt in der Worteingabe (Zeichencode 033, ztab+033)
                equ     0073
                000     fortsetzung      ; 0073: Sprung nach 0144

; Tabelle für das 1. Zeichen (Zelle = tab1 ODER Eingabecode; Inhalt = Eingabecode)
                equ     0200
tab1:           dw      0                ; 0200: Ziffer 0
                dw      01               ; 0201: Ziffer 1
k_zwei:         dw      02               ; 0202: Ziffer 2 (auch Vergleichswert der Prüfung)
                dw      03               ; 0203: Ziffer 3
                dw      04               ; 0204: Ziffer 4
                dw      05               ; 0205: Ziffer 5
                dw      06               ; 0206: Ziffer 6
                dw      07               ; 0207: Ziffer 7
                dw      010              ; 0210: Ziffer 8
k_neun:         dw      011              ; 0211: Ziffer 9 (auch Vergleichswert der Prüfung)
                000     d1_zwr           ; 0212: ZWR (Code 012), Sprung auf Dummy
                equ     0215
                000     anfang           ; 0215: Doppelpunkt (Code 015), unzulässig: Sprung nach 0000
                equ     0220
                dw      020              ; 0220: + (Code 020)
                equ     0222
                dw      022              ; 0222: b (Code 022)
                equ     0224
                dw      024              ; 0224: d (Code 024)
                equ     0233
                000     pkt1             ; 0233: Punkt (Code 033), z1 und z2 := 0, Ende mit Wert 0
                equ     0261
k_schr:         dw      061              ; 0261: / (Code 061, auch Vergleichswert der Prüfung)
                equ     0272
                000     anfang           ; 0272: Blockmarke (Code 072), unzulässig: Sprung nach 0000

; Tabelle für das 2. Zeichen
                equ     0300
tab2:           dw      0                ; 0300: Ziffer 0
                dw      01               ; 0301: Ziffer 1
                dw      02               ; 0302: Ziffer 2
                dw      03               ; 0303: Ziffer 3
                dw      04               ; 0304: Ziffer 4
                dw      05               ; 0305: Ziffer 5
                dw      06               ; 0306: Ziffer 6
                dw      07               ; 0307: Ziffer 7
                dw      010              ; 0310: Ziffer 8
                dw      011              ; 0311: Ziffer 9
                000     d2_zwr           ; 0312: ZWR (Code 012), Sprung auf Dummy
                equ     0315
                000     anfang           ; 0315: Doppelpunkt (Code 015), unzulässig: Sprung nach 0000
                equ     0320
                dw      020              ; 0320: + (Code 020), als K2 unzulässig: die Prüfung am Ende springt nach 0000
                equ     0322
                dw      022              ; 0322: b (Code 022), als K2 unzulässig
                equ     0324
                dw      024              ; 0324: d (Code 024), als K2 unzulässig
                equ     0333
                000     pkt2             ; 0333: Punkt (Code 033), z2 := 0, Ende mit Wert 0
                equ     0361
                dw      061              ; 0361: / (Code 061), als K2 gültig
                equ     0372
                000     anfang           ; 0372: Blockmarke (Code 072), unzulässig: Sprung nach 0000

                end

; Sollwerte von Hand hergeleitet. Band: (a) ungültiges Wort + 5 1 2 3 ZWR 7 6 5 4 3 2 1 0 4 5 6 Punkt, (b) 0 0 1 2 3 4 5 6 7 Punkt, (c) 0 k Punkt für k = 1 bis 9, (d) 0 3 1 2 3 4 5 6 7 Punkt, (e) / Punkt.
;   haupt (Start BZ 2000): RA := 0 (241); LA1 := 01000 * 01000 = 01000000 (Hauptleitadresse 01000); LAk+1 := LAk + 0100 * 01000 = LAk + 0100000: LA2 = 01100000, LA3 = 01200000, ..., LA8 = 01700000, LA9 = 02000000 (01700000 +
;           0100000 = 02000000).
;   025 0263: Rückkehrwort 000 0264 -> 0161 (rueck_kz) = 00000264000; 0167 UP kz_eingabe: 441 Nullspur, LB1 := 000 0244 = 00000244000 (c_jg 0362), 000 0247; lb_neu: LB := LA1 + RA + 0240 = 01000000 + 0 + 0240 = 01000240
;           (Adresse 01000, 240 = Speichern).
;   kz_schl 0253: 025 eig_w_kz -> Rückkehrwort 000 0254 -> 0156 (rueck_eig_w) = 00000254000; (a): K1 = + (020): pruef 0124: 020 > 2, kein 140; 020 <> 061, kein 170; 0131 000 0000 -> ANWAHL K1 -> 0001 000 0253 -> nächstes Wort.
;   (b): z1 = 0, z2 = 0, Wort 00001234567: pruef: 0 <= 2 -> ok1; K2 = 0 <= 9 -> ok2: 311 z1 = 0: V3 -> 170 h0; 311 z2 = 0: V3 -> 170 sp0 (0356); 211 wort_erg; 000 LB: 240 auf 01000: Zelle 1000 = 00001234567; LB1: 000 0244:
;           kz_gesp: RA := 0 + 01000 = 01000; lb_neu: LB := 01000000 + 01000 + 0240 = 01001240; weiter bei kz_schl.
;   (c): k = 1 bis 9: Wort 0 (Punkt nach K2), z2 = k <> 0: 330 mit 9: k <= 9 -> 140 la_add: 616 nz_9: k * 01000; plus c_la (07702000) = (7702 + k) * 01000, Adressfeld 7702 + k = 7703 für k = 1 (LA1) bis 7713 für k = 9 (LA9);
;           251 liest LAk; plus Wort 0: AC = LAk;
;   gespeichert auf 1001 bis 1011 (RA = 01000 bis 011000, Adresse 1000 + Nummer des Wortes): Zelle 1001 = 01000000, 1002 = 01100000, 1003 = 01200000, 1004 = 01300000, 1005 = 01400000, 1006 = 01500000, 1007 = 01600000, 1010 =
;           01700000, 1011 = 02000000.
;   (d): K2 = 3, Wort 01234567: AC = LA3 + Wort = 01200000 + 01234567 = 02434567 (ziffernweise ohne Übertrag: 1+1, 2+2, 3+0, ...: 2,4,3,4,5,6,7); gespeichert auf 1012. Zwischen (b) und (d) wurden 11 Wörter gespeichert: RA =
;           11 dezimal = 013 mal 01000 = 013000.
;   (e): K1 = / (061), K2 = Punkt (z2 := 0): pruef: 061 > 2, 330 k_schr gleich -> 170 ok1; K2 = 0 -> ok2: 311 z1 = 061 <> 0 kein Sprung; 330 k_schr gleich -> 170 rueck_kz -> 000 0264 -> Stopp 0264, BZ = 0265.
;   Letzter lb_neu (nach dem 11. Wort): LB := 01000000 + 013000 + 0240 = 01013240. Zellen: 0001 = 000 0253; 0104 = 311 z1 = 00007603311; 0105 = 170 0344; 0106 = 330 0261; 0107 = 170 0161; 0110 = Stopp 00000000020; Entry und
;           Schleifenzellen wie im Quelltext (Adresse in Ziffer 5 bis 8, Befehl in Ziffer 9 bis 11).
;#PRUEFE-START
; BZ=0265 US=1
; 0001: 00000253000   # .JMP kz_schl
; 0104: 00007603311   # ok2: 311 z1
; 0105: 00000344170   # 170 h0
; 0106: 00000261330   # 330 k_schr
; 0107: 00000161170   # 170 rueck_kz
; 0110: 00000000020   # Stopp (K1 = 1 oder 2)
; 0161: 00000264000   # rueck_kz: Rückkehrwort der Aufrufstelle 0263
; 0156: 00000254000   # rueck_eig_w: Rückkehrwort von kz_schl (000 0254)
; 0167: 00000161240   # kz_eingabe: 240 rueck_kz
; 0170: 00007640441   # 441 nullspur
; 0171: 00000362211   # 211 c_jg
; 0172: 00007701240   # 240 LB1
; 0173: 00000247000   # 000 lb_neu
; 0244: 00007702211   # kz_gesp: 211 RA
; 0245: 00000364210   # 210 c_inc
; 0246: 00007702240   # 240 RA
; 0247: 00007703211   # lb_neu: 211 LA1
; 0250: 00007702210   # 210 RA
; 0251: 00000363210   # 210 c_lb0
; 0252: 00007700240   # 240 LB
; 0253: 00000147025   # kz_schl: 025 eig_w_kz
; 0254: 00000124000   # 000 pruef
; 0263: 00000167025   # Aufrufstelle kz_eingabe: 025 0167
; 0264: 00000000020   # Dummy-Stopp (Rückkehr der Programmstückeingabe)
; 0344: 00007605311   # h0: 311 z2
; 0345: 00000356170   # 170 sp0
; 0346: 00000211330   # 330 k_neun
; 0347: 00000351140   # 140 la_add
; 0350: 00000000020   # Stopp (K2 = / bei K1 = 0)
; 0351: 00007653616   # la_add: 616 nz_9
; 0352: 00000365210   # 210 c_la
; 0353: 00000000251   # 251 0
; 0354: 00007636210   # 210 wort_erg
; 0355: 00007700000   # sp: 000 LB
; 0356: 00007636211   # sp0: 211 wort_erg
; 0357: 00007700000   # 000 LB
; 0362: 00000244000   # c_jg: 000 kz_gesp
; 0363: 00000000240   # c_lb0
; 0364: 00000001000   # c_inc
; 0365: 00007702000   # c_la
; 1000: 00001234567   # Wort (b), K2 = 0
; 1001: 00001000000   # LA1
; 1002: 00001100000   # LA2
; 1003: 00001200000   # LA3
; 1004: 00001300000   # LA4
; 1005: 00001400000   # LA5
; 1006: 00001500000   # LA6
; 1007: 00001600000   # LA7
; 1010: 00001700000   # LA8
; 1011: 00002000000   # LA9
; 1012: 00002434567   # LA3 + Wort 01234567
; 1013: 00000000000   # nichts gespeichert (RA zeigt hierher)
; 7702: 00000013000   # RA = 11 * 01000
; 7700: 00001013240   # LB = LA1 + RA + 0240
; 7701: 00000244000   # LB1 = 000 kz_gesp
; 7703: 00001000000   # LA1
; 7711: 00001600000   # LA7 (Kontrolle haupt)
; 7713: 00002000000   # LA9
;#PRUEFE-ENDE
