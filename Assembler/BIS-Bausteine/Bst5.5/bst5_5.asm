; bst5_5.asm - BIS-Baustein B 5.5 (Festkommadivision c = a : b * 10^(p1)), ladbarer Streifen mit Hilfscode init_55
;             ERZEUGT von testscripte/b55_lage_sa.py (Lage) aus dem Aufbau in testscripte/b55_lage.py; nicht von Hand aendern.
;             Aufruf: suchen 3000000 22, Ausgangslage bst5_5.asm.
;
; Zweck:    Externbefehl-Anschluss 7540 (ohne Rueckspeicherung) und 7541 (mit Rueckspeicherung), Aufruf 025 <Anschlusszelle>, Korrekturfaktor p1 (0 bis 7) in z0 bis z2 des Aufrufworts
;           (p1 * 2^30 + Ansprungzelle * 01000 + 025). a = R1 (7773), b = R3 (7774), Zahlen im Festkommaformat dwf (Wort = 2 * Z, |Z| <= 2147483647).
;           7540: AC := a : b * 10^(p1), R1 und R3 unveraendert. 7541: R1 := AC := a : b * 10^(p1), R3 bleibt.
; Verfahren: Betraege Za = |a|/2, Zb = |b|/2 (223/213: Laden mit Rechtsverschiebung); 10^p1 aus einer Tabelle (R-Lesebefehl 251 ueber c_tab);
;           zweiwortiger Dividend P = Za * 10^p1 (Basis 2^31) nach Horner ueber die Bits von 10^p1 von oben: P := 2 P bzw. 2 P + Za, die Bits ab dem
;           zweithoechsten stehen mit einer Endmarke im Schieberegister dsh; Ueberlaufpruefung: P / Zb >= 2^31 genau dann, wenn Hochteil >= Zb (auch b = 0);
;           Division P / Zb in 31 Schritten wie fk_div (FK_MATH): Schieberegister y (oben gehen die Dividendenbits hinaus, unten kommen die Quotientenbits herein),
;           Rest r < Zb, Vergleich 2 r - Zb bzw. 2 r + 1 - Zb; Ergebnis abgeschnitten (gegen Null), Vorzeichen zuletzt aus R1 und R3.
;           a = 0 liefert 0 (ohne Sonderweg). Der Operand Z = -2^31 (Wort -2^32) fuehrt ueber die Negation zum Ueberlauf (wie bei fk_div).
; Ueberlauf: b = 0 oder |Ergebnis| > 2^31 - 1: kuenstlicher Ueberlauf (AC := 2^32 - 1, + 1): FUE und US, Halt vor dem naechsten Befehl; die Wiederaufnahme kehrt ohne Ergebnis zurueck (R1 bleibt).
; Lage:     zeitoptimiert (Sektor n bei Takt 5n mod 32, Modell testscripte/trommel_zeitmodell.py); wirkt nur bei einer Hauptleitadresse, die ein Vielfaches
;           von 040 ist (sonst rechnet der Baustein richtig, nur langsamer). Einsprung einspr_o = 0001, einspr_m = 0004 (fest).
; Read-only: Der Baustein schreibt zur Laufzeit nur in nicht gesperrte Zellen des Arbeitsbereichs 7700 bis 7777 (Tabelle 11 der BIS-Dokumentation), nie unter 02000 und
;           nicht in die dauerhaften Zellen jw0 bis jw9 von B 4.4. Drehbefehl 616 ueber die Nullspur 7644 des Minimalprogramms (12 Drehungen, nur gelesen).
; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), beliebig (der Baustein ist ganz relativ geschrieben, K2 = 1). Hilfscode init_55 wird mit Aufruf gestartet
;           (Sofortbefehl 11 "init_55" 025), traegt 7540 und 7541 ein und kehrt mit 000 rs zurueck (Halt im Stopp sx, wie bei B 5.4).
; Anschluss: 7540 = 000 <HLA + einspr_o>, 7541 = 000 <HLA + einspr_m> (unbedingte Spruenge).
; Hinweis:  Die Zelle 0000 und alles ab init_55 gehoert nach dem Laden nicht mehr zum Baustein.
; Assemblieren: wie alle BIS-Bausteine (ausser B 1.1) immer mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN, dazu --OHNE-ENDEKZ: c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.
;#POSTCOMMAND=11"init_55"025.
;#VERSCHIEBEGRENZE=07540
;#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ
;
                start                    ; Zaehlung beginnt bei 0000 (relativ zur Hauptleitadresse)
; Arbeitszellen (Arbeitsbereich, nie verschoben; ohne die gesperrten Zellen der Tabelle 11 und ohne jw0 bis jw9 von B 4.4; Wahl nach Sektor)
rs:             abs     07736            ; Rueckkehrwort
mod:            abs     07755            ; 0 = ohne Rueckspeicherung, sonst mit
za:             abs     07761            ; Za = |a| / 2
zb:             abs     07765            ; Divisor Zb = |b| / 2
zbm:            abs     07753            ; Zb - 1
dsh:            abs     07767            ; Schieberegister der Bits von 10^p1 (mit Endmarke)
lo:             abs     07701            ; Produkt P, niederer Teil (Basis 2^31); in der Division Schieberegister y
hi:             abs     07766            ; Produkt P, hoeherer Teil; in der Division Rest r
cn:             abs     07745            ; Zaehler der Division (215 je Schritt)
t:              abs     07754            ; Zwischenzelle (Ergebniswort)
r1:             abs     07773            ; R1 (a, Ergebnis bei Rueckspeicherung)
r3:             abs     07774            ; R3 (b)
z12:            abs     07644            ; Nullzelle des Minimalprogramms: 616 dreht 12 mal links
; ---- Fenster (erzeugt von testscripte/b55_lage.py, nicht von Hand aendern). Zeit vor Speicher; jede Zelle mit spa auf ihrem Versatz.
;      Konstanten liegen in Kopien auf dem Sektor, den der Befehl braucht (Name <konstante>_<relativadresse>).
;      Modellzeiten je Kette (Takte, ein Durchlauf): d0 196, x0 51, n0 136, x1 47, d1 150, x2 84, n1 131, x3 56
;      m0 123, m0n 98, m1 198, m1c 108, m1n 108, m1o 93, beginn 225, ap 37
;      aw 108, bp 5, bw 84, mfert 153, ueber 42, dx 94, sp 10, neg 26
;      pos 13, esp 48, eend 10
                spa     001              ; Versatz 0001
einspr_o:       240     rs               ; 7540: Rueckkehrwort 000 <Folgeadresse> sichern
                spa     002              ; Versatz 0002
                241     mod              ; mod := 0 (ohne Rueckspeicherung)
                spa     003              ; Versatz 0003
                000     beginn           ; Sprung
                spa     004              ; Versatz 0004
einspr_m:       240     rs               ; 7541: Rueckkehrwort sichern
                spa     005              ; Versatz 0005
                211     c_eins_114       ; AC := 1
                spa     006              ; Versatz 0006
                240     mod              ; mod := 1 (mit Rueckspeicherung)
                spa     007              ; Versatz 0007
                000     beginn           ; Sprung
                spa     011              ; Versatz 0011
f11:            040     x2               ; naechstes Dividendenbit 1
                spa     012              ; Versatz 0012
                215     cn               ; Zaehler schieben
                spa     013              ; Versatz 0013
                240     cn               ; Sprung
                spa     014              ; Versatz 0014
                040     d0               ; weiter, Bit 0
                spa     015              ; Versatz 0015
                000     dx               ; fertig
                spa     016              ; Versatz 0016
f16:            000     esp              ; Sprung
                spa     017              ; Versatz 0017
c31_17:         dw     020000000000     ; 2^31
                spa     020              ; Versatz 0020
f20:            240     dsh              ; Sprung
                spa     021              ; Versatz 0021
                040     m1               ; Bit 1 (oder Endmarke)
                spa     022              ; Versatz 0022
                000     m0               ; Bit 0
                spa     023              ; Versatz 0023
c31_23:         dw     020000000000     ; 2^31
                spa     024              ; Versatz 0024
f24:            040     d0               ; weiter, Bit 0
                spa     025              ; Versatz 0025
                000     f303             ; Fuellsprung
                spa     027              ; Versatz 0027
m1c:            210     c31_161          ; AC := 2 lo + Za - 2^31
                spa     030              ; Versatz 0030
                000     f72              ; Fuellsprung
                spa     031              ; Versatz 0031
f31:            210     c_eins_440       ; Sprung
                spa     032              ; Versatz 0032
                000     f217             ; Fuellsprung
                spa     034              ; Versatz 0034
f34:            240     hi               ; r := 2 r - Zb
                spa     035              ; Versatz 0035
                000     f432             ; Fuellsprung
                spa     036              ; Versatz 0036
f36:            215     cn               ; Zaehler schieben
                spa     037              ; Versatz 0037
                000     f63              ; Fuellsprung
                spa     040              ; Versatz 0040
f40:            050     bp               ; b >= 0
                spa     041              ; Versatz 0041
                000     f425             ; Fuellsprung
                spa     042              ; Versatz 0042
f42:            000     dx               ; fertig
                spa     043              ; Versatz 0043
f43:            220     c_eins_312       ; Sprung
                spa     044              ; Versatz 0044
                240     zbm              ; zbm := Zb - 1
                spa     045              ; Versatz 0045
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     046              ; Versatz 0046
                000     f60              ; Fuellsprung
                spa     047              ; Versatz 0047
f47:            240     lo               ; lo := 2 lo - 2^31
                spa     050              ; Versatz 0050
                000     f274             ; Fuellsprung
                spa     053              ; Versatz 0053
c_eins_53:      dw     1                ; 1
                spa     060              ; Versatz 0060
f60:            240     dsh              ; Sprung
                spa     061              ; Versatz 0061
                040     m1               ; Bit 1 (oder Endmarke)
                spa     062              ; Versatz 0062
                000     m0               ; Bit 0
                spa     063              ; Versatz 0063
f63:            240     cn               ; Sprung
                spa     064              ; Versatz 0064
                040     d0               ; weiter, Bit 0
                spa     065              ; Versatz 0065
                000     f443             ; Fuellsprung
                spa     067              ; Versatz 0067
f67:            214     lo               ; (lo + lo) * 2
                spa     070              ; Versatz 0070
                000     f372             ; Fuellsprung
                spa     072              ; Versatz 0072
f72:            240     lo               ; lo
                spa     073              ; Versatz 0073
                000     f557             ; Fuellsprung
                spa     074              ; Versatz 0074
f74:            240     hi               ; Sprung
                spa     075              ; Versatz 0075
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     076              ; Versatz 0076
                000     f360             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     000              ; Versatz 0100
c_e1_100:       dw     01000            ; Adresseneinheit
                spa     001              ; Versatz 0101
f101:           240     r1               ; R1 := Ergebnis
                spa     002              ; Versatz 0102
                000     eend             ; Sprung
                spa     003              ; Versatz 0103
ap:             213     r1               ; AC := a / 2 = Za
                spa     004              ; Versatz 0104
                000     aw               ; Sprung
                spa     005              ; Versatz 0105
f105:           211     t                ; Sprung
                spa     006              ; Versatz 0106
                000     f101             ; Fuellsprung
                spa     007              ; Versatz 0107
f107:           240     lo               ; y := neues y
                spa     010              ; Versatz 0110
                040     x3               ; naechstes Dividendenbit 1
                spa     011              ; Versatz 0111
                000     f152             ; Fuellsprung
                spa     012              ; Versatz 0112
f112:           040     m0n              ; negativ: kein Uebertrag
                spa     013              ; Versatz 0113
                000     f47              ; Fuellsprung
                spa     014              ; Versatz 0114
c_eins_114:     dw     1                ; 1
                spa     015              ; Versatz 0115
f115:           210     c_eins_324       ; Sprung
                spa     016              ; Versatz 0116
                000     f74              ; Fuellsprung
                spa     017              ; Versatz 0117
d0:             215     hi               ; Dividendenbit 0: AC := 2 r
                spa     020              ; Versatz 0120
                000     f144             ; Fuellsprung
                spa     022              ; Versatz 0122
f122:           210     c_eins_114       ; + Quotientenbit 1
                spa     023              ; Versatz 0123
                000     f147             ; Fuellsprung
                spa     025              ; Versatz 0125
c_eins_125:     dw     1                ; 1
                spa     027              ; Versatz 0127
m1n:            210     za               ; AC := 2 lo + Za - 2^31
                spa     030              ; Versatz 0130
                040     m1o              ; negativ: kein Uebertrag
                spa     031              ; Versatz 0131
                000     f247             ; Fuellsprung
                spa     032              ; Versatz 0132
f132:           211     lo               ; y := 4 lo: die 31 Bits von lo ab Bit 32
                spa     033              ; Versatz 0133
                000     f67              ; Fuellsprung
                spa     037              ; Versatz 0137
c31_137:        dw     020000000000     ; 2^31
                spa     040              ; Versatz 0140
f140:           240     cn               ; Sprung
                spa     041              ; Versatz 0141
                040     d1               ; weiter, Bit 1
                spa     042              ; Versatz 0142
                000     f326             ; Fuellsprung
                spa     044              ; Versatz 0144
f144:           220     zb               ; 2 r - Zb
                spa     045              ; Versatz 0145
                000     f171             ; Fuellsprung
                spa     046              ; Versatz 0146
f146:           000     m0               ; Bit 0
                spa     047              ; Versatz 0147
f147:           240     lo               ; y := neues y
                spa     050              ; Versatz 0150
                040     x0               ; naechstes Dividendenbit 1
                spa     051              ; Versatz 0151
                000     f252             ; Fuellsprung
                spa     052              ; Versatz 0152
f152:           215     cn               ; Zaehler schieben
                spa     053              ; Versatz 0153
                240     cn               ; Sprung
                spa     054              ; Versatz 0154
                000     f524             ; Fuellsprung
                spa     056              ; Versatz 0156
c_max_156:      dw     037777777777     ; 2^32 - 1
                spa     057              ; Versatz 0157
d1:             215     hi               ; Dividendenbit 1: AC := 2 r
                spa     060              ; Versatz 0160
                000     f344             ; Fuellsprung
                spa     061              ; Versatz 0161
c31_161:        dw     020000000000     ; 2^31
                spa     062              ; Versatz 0162
c31_162:        dw     020000000000     ; 2^31
                spa     064              ; Versatz 0164
f164:           000     rs               ; Rueckkehr
                spa     071              ; Versatz 0171
f171:           040     n0               ; negativ: Quotientenbit 0
                spa     072              ; Versatz 0172
                000     f34              ; Fuellsprung
                spa     073              ; Versatz 0173
n0:             210     zb               ; AC := 2 r
                spa     074              ; Versatz 0174
                240     hi               ; r := 2 r
                spa     075              ; Versatz 0175
                000     f176             ; Fuellsprung
                spa     076              ; Versatz 0176
f176:           215     lo               ; y := 2 y (Quotientenbit 0)
                spa     077              ; Versatz 0177
                000     f547             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     000              ; Versatz 0200
f200:           040     m1c              ; negativ: ein Uebertrag
                spa     001              ; Versatz 0201
                240     lo               ; zwei Uebertraege: lo := 2 lo + Za - 2^32
                spa     002              ; Versatz 0202
                000     f515             ; Fuellsprung
                spa     007              ; Versatz 0207
f207:           215     lo               ; y := 2 y (Quotientenbit 0)
                spa     010              ; Versatz 0210
                000     f107             ; Fuellsprung
                spa     017              ; Versatz 0217
f217:           240     hi               ; Sprung
                spa     020              ; Versatz 0220
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     021              ; Versatz 0221
                240     dsh              ; Sprung
                spa     022              ; Versatz 0222
                040     m1               ; Bit 1 (oder Endmarke)
                spa     023              ; Versatz 0223
                000     m0               ; Bit 0
                spa     025              ; Versatz 0225
bp:             213     r3               ; AC := b / 2 = Zb
                spa     026              ; Versatz 0226
                000     bw               ; Sprung
                spa     032              ; Versatz 0232
mfert:          211     hi               ; Ueberlauf, wenn Hochteil >= Zb (dann P / Zb >= 2^31; auch b = 0)
                spa     033              ; Versatz 0233
                220     zb               ; Sprung
                spa     034              ; Versatz 0234
                050     ueber            ; Sprung
                spa     035              ; Versatz 0235
                211     c_cn_527         ; Zaehler
                spa     036              ; Versatz 0236
                240     cn               ; Sprung
                spa     037              ; Versatz 0237
                000     f132             ; Fuellsprung
                spa     040              ; Versatz 0240
f240:           240     cn               ; Sprung
                spa     041              ; Versatz 0241
                040     d1               ; weiter, Bit 1
                spa     042              ; Versatz 0242
                000     dx               ; fertig
                spa     045              ; Versatz 0245
pos:            211     t                ; AC := Wort
                spa     046              ; Versatz 0246
                000     f16              ; Fuellsprung
                spa     047              ; Versatz 0247
f247:           240     lo               ; lo := 2 lo + Za - 2^31
                spa     050              ; Versatz 0250
                000     f334             ; Fuellsprung
                spa     052              ; Versatz 0252
f252:           215     cn               ; Zaehler schieben
                spa     053              ; Versatz 0253
                240     cn               ; Sprung
                spa     054              ; Versatz 0254
                000     f24              ; Fuellsprung
                spa     056              ; Versatz 0256
bw:             240     zb               ; zb := Zb
                spa     057              ; Versatz 0257
                000     f43              ; Fuellsprung
                spa     060              ; Versatz 0260
f260:           240     dsh              ; Sprung
                spa     061              ; Versatz 0261
                040     m1               ; Bit 1 (oder Endmarke)
                spa     062              ; Versatz 0262
                000     m0               ; Bit 0
                spa     072              ; Versatz 0272
aw:             240     lo               ; P := Za (hoechstes Bit von 10^p1)
                spa     073              ; Versatz 0273
                000     f352             ; Fuellsprung
                spa     074              ; Versatz 0274
f274:           215     hi               ; hi := 2 hi + 1
                spa     075              ; Versatz 0275
                000     f115             ; Fuellsprung
                spa     076              ; Versatz 0276
x2:             215     cn               ; Zaehler schieben
                spa     077              ; Versatz 0277
                000     f413             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     003              ; Versatz 0303
f303:           000     dx               ; fertig
                spa     005              ; Versatz 0305
neg:            221     t                ; AC := -Wort
                spa     006              ; Versatz 0306
                000     f327             ; Fuellsprung
                spa     007              ; Versatz 0307
m0:             215     lo               ; Bit 0: P := 2 P; AC := 2 lo
                spa     010              ; Versatz 0310
                220     c31_17           ; 2 lo - 2^31
                spa     011              ; Versatz 0311
                000     f112             ; Fuellsprung
                spa     012              ; Versatz 0312
c_eins_312:     dw     1                ; 1
                spa     013              ; Versatz 0313
x0:             215     cn               ; Zaehler schieben
                spa     014              ; Versatz 0314
                000     f240             ; Fuellsprung
                spa     016              ; Versatz 0316
n1:             210     zb               ; AC := 2 r + 1
                spa     017              ; Versatz 0317
                240     hi               ; r := 2 r + 1
                spa     020              ; Versatz 0320
                000     f207             ; Fuellsprung
                spa     022              ; Versatz 0322
eend:           211     t                ; AC := Ergebnis
                spa     023              ; Versatz 0323
                000     f164             ; Fuellsprung
                spa     024              ; Versatz 0324
c_eins_324:     dw     1                ; 1
                spa     025              ; Versatz 0325
c_zwei_325:     dw     2                ; 2
                spa     026              ; Versatz 0326
f326:           000     dx               ; fertig
                spa     027              ; Versatz 0327
f327:           000     esp              ; Sprung
                spa     031              ; Versatz 0331
m1o:            210     c31_23           ; AC := 2 lo + Za
                spa     032              ; Versatz 0332
                240     lo               ; lo := 2 lo + Za
                spa     033              ; Versatz 0333
                000     f417             ; Fuellsprung
                spa     034              ; Versatz 0334
f334:           215     hi               ; hi := 2 hi + 1
                spa     035              ; Versatz 0335
                000     f456             ; Fuellsprung
                spa     036              ; Versatz 0336
x3:             215     cn               ; Zaehler schieben
                spa     037              ; Versatz 0337
                000     f140             ; Fuellsprung
                spa     042              ; Versatz 0342
c_eins_342:     dw     1                ; 1
                spa     043              ; Versatz 0343
m_p1_343:       dw     07000            ; Maske der Bits 9 bis 11 (p1 * 01000)
                spa     044              ; Versatz 0344
f344:           220     zbm              ; 2 r + 1 - Zb
                spa     045              ; Versatz 0345
                040     n1               ; negativ: Quotientenbit 0
                spa     046              ; Versatz 0346
                240     hi               ; r := 2 r + 1 - Zb
                spa     047              ; Versatz 0347
                215     lo               ; y := 2 y
                spa     050              ; Versatz 0350
                210     c_eins_342       ; + Quotientenbit 1
                spa     051              ; Versatz 0351
                000     f507             ; Fuellsprung
                spa     052              ; Versatz 0352
f352:           240     za               ; za := Za
                spa     053              ; Versatz 0353
                000     f501             ; Fuellsprung
                spa     060              ; Versatz 0360
f360:           240     dsh              ; Sprung
                spa     061              ; Versatz 0361
                040     m1               ; Bit 1 (oder Endmarke)
                spa     062              ; Versatz 0362
                000     f146             ; Fuellsprung
                spa     065              ; Versatz 0365
sp:             211     r3               ; a >= 0: b
                spa     066              ; Versatz 0366
                050     pos              ; b >= 0: positiv
                spa     067              ; Versatz 0367
                000     neg              ; Sprung
                spa     072              ; Versatz 0372
f372:           240     lo               ; Sprung
                spa     073              ; Versatz 0373
                040     d1               ; erstes Dividendenbit 1
                spa     074              ; Versatz 0374
                000     f477             ; Fuellsprung
                spa     075              ; Versatz 0375
x1:             215     cn               ; Zaehler schieben
                spa     076              ; Versatz 0376
                240     cn               ; Sprung
                spa     077              ; Versatz 0377
                040     d1               ; weiter, Bit 1
                equ100  *                ; naechster 0100-Block
                spa     000              ; Versatz 0400
                000     dx               ; fertig
                spa     001              ; Versatz 0401
f401:           040     d1               ; weiter, Bit 1
                spa     002              ; Versatz 0402
                000     f42              ; Fuellsprung
                spa     003              ; Versatz 0403
ueber:          211     c_max_156        ; kuenstlicher Ueberlauf: AC := 2^32 - 1
                spa     004              ; Versatz 0404
                210     c_eins_53        ; + 1: Ueberlauf (FUE, US), Halt vor dem naechsten Befehl
                spa     005              ; Versatz 0405
                000     rs               ; Wiederaufnahme: Rueckkehr ohne Ergebnis
                spa     006              ; Versatz 0406
f406:           220     c_e1_100         ; AC := Adresse der Aufrufzelle (Folgeadresse - 1) im Adressfeld
                spa     007              ; Versatz 0407
                251     0                ; R-Lesebefehl: AC := Aufrufwort p1 * 2^30 + 754x * 01000 + 025
                spa     010              ; Versatz 0410
                616     z12              ; 12 mal links drehen (Nullspur): p1 auf die Bits 9 bis 11
                spa     011              ; Versatz 0411
                200     m_p1_343         ; p1 * 01000 ausblenden
                spa     012              ; Versatz 0412
                000     f536             ; Fuellsprung
                spa     013              ; Versatz 0413
f413:           240     cn               ; Sprung
                spa     014              ; Versatz 0414
                000     f401             ; Fuellsprung
                spa     017              ; Versatz 0417
f417:           215     hi               ; hi := 2 hi
                spa     020              ; Versatz 0420
                000     f434             ; Fuellsprung
                spa     022              ; Versatz 0422
esp:            240     t                ; t := Ergebnis
                spa     023              ; Versatz 0423
                311     mod              ; mit Rueckspeicherung?
                spa     024              ; Versatz 0424
                000     f534             ; Fuellsprung
                spa     025              ; Versatz 0425
f425:           223     r3               ; AC := -b / 2 = Zb
                spa     026              ; Versatz 0426
                000     bw               ; Sprung
                spa     027              ; Versatz 0427
beginn:         211     rs               ; Rueckkehrwort
                spa     030              ; Versatz 0430
                000     f406             ; Fuellsprung
                spa     032              ; Versatz 0432
f432:           215     lo               ; y := 2 y
                spa     033              ; Versatz 0433
                000     f122             ; Fuellsprung
                spa     034              ; Versatz 0434
f434:           240     hi               ; Sprung
                spa     035              ; Versatz 0435
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     036              ; Versatz 0436
                000     f260             ; Fuellsprung
                spa     037              ; Versatz 0437
c_sent_437:     dw     040000000000     ; nur Bit 32: Endmarke im Schieberegister dsh
                spa     040              ; Versatz 0440
c_eins_440:     dw     1                ; 1
                spa     043              ; Versatz 0443
f443:           000     dx               ; fertig
                spa     045              ; Versatz 0445
m1:             330     c_sent_437       ; Endmarke? (Vergleich AC mit nur Bit 32, keine Operation)
                spa     046              ; Versatz 0446
                170     mfert            ; ja: Produkt fertig
                spa     047              ; Versatz 0447
                215     lo               ; Bit 1: P := 2 P + Za; AC := 2 lo
                spa     050              ; Versatz 0450
                220     c31_17           ; 2 lo - 2^31
                spa     051              ; Versatz 0451
                040     m1n              ; negativ: kein Uebertrag aus 2 lo
                spa     052              ; Versatz 0452
                210     za               ; 2 lo - 2^31 + Za
                spa     053              ; Versatz 0453
                220     c31_162          ; 2 lo - 2^32 + Za
                spa     054              ; Versatz 0454
                000     f200             ; Fuellsprung
                spa     056              ; Versatz 0456
f456:           210     c_eins_125       ; Sprung
                spa     057              ; Versatz 0457
                240     hi               ; Sprung
                spa     060              ; Versatz 0460
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     061              ; Versatz 0461
                240     dsh              ; Sprung
                spa     062              ; Versatz 0462
                040     m1               ; Bit 1 (oder Endmarke)
                spa     063              ; Versatz 0463
                000     m0               ; Bit 0
                spa     070              ; Versatz 0470
m0n:            210     c31_137          ; AC := 2 lo
                spa     071              ; Versatz 0471
                000     f472             ; Fuellsprung
                spa     072              ; Versatz 0472
f472:           240     lo               ; lo := 2 lo
                spa     073              ; Versatz 0473
                215     hi               ; hi := 2 hi
                spa     074              ; Versatz 0474
                240     hi               ; Sprung
                spa     075              ; Versatz 0475
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     076              ; Versatz 0476
                000     f20              ; Fuellsprung
                spa     077              ; Versatz 0477
f477:           000     d0               ; erstes Dividendenbit 0
                equ100  *                ; naechster 0100-Block
                spa     001              ; Versatz 0501
f501:           241     hi               ; hi := 0
                spa     002              ; Versatz 0502
                211     r3               ; b
                spa     003              ; Versatz 0503
                000     f40              ; Fuellsprung
                spa     005              ; Versatz 0505
c_tab_505:      000     tab              ; Adresse der Tabelle 10^p1 im Adressfeld (wird verschoben)
                spa     007              ; Versatz 0507
f507:           240     lo               ; y := neues y
                spa     010              ; Versatz 0510
                000     f11              ; Fuellsprung
                spa     015              ; Versatz 0515
f515:           215     hi               ; hi := 2 hi + 2
                spa     016              ; Versatz 0516
                210     c_zwei_325       ; Sprung
                spa     017              ; Versatz 0517
                240     hi               ; Sprung
                spa     020              ; Versatz 0520
                215     dsh              ; naechstes Bit von 10^p1 nach Bit 32
                spa     021              ; Versatz 0521
                240     dsh              ; Sprung
                spa     022              ; Versatz 0522
                040     m1               ; Bit 1 (oder Endmarke)
                spa     023              ; Versatz 0523
                000     m0               ; Bit 0
                spa     024              ; Versatz 0524
f524:           040     d0               ; weiter, Bit 0
                spa     025              ; Versatz 0525
                000     dx               ; fertig
                spa     027              ; Versatz 0527
c_cn_527:       dw     037777777774     ; Zaehler: 31 Durchlaeufe der Division
                spa     034              ; Versatz 0534
f534:           170     eend             ; nein
                spa     035              ; Versatz 0535
                000     f105             ; Fuellsprung
                spa     036              ; Versatz 0536
f536:           210     c_tab_505        ; + Adresse der Tabelle
                spa     037              ; Versatz 0537
                251     0                ; R-Lesebefehl: AC := Tabellenwort von 10^p1
                spa     040              ; Versatz 0540
                240     dsh              ; Schieberegister der Bits
                spa     041              ; Versatz 0541
                211     r1               ; a
                spa     042              ; Versatz 0542
                050     ap               ; a >= 0
                spa     043              ; Versatz 0543
                223     r1               ; AC := -a / 2 = Za
                spa     044              ; Versatz 0544
                000     aw               ; Sprung
                spa     047              ; Versatz 0547
f547:           240     lo               ; y := neues y
                spa     050              ; Versatz 0550
                040     x1               ; naechstes Dividendenbit 1
                spa     051              ; Versatz 0551
                000     f36              ; Fuellsprung
                spa     057              ; Versatz 0557
f557:           215     hi               ; hi := 2 hi + 1
                spa     060              ; Versatz 0560
                000     f31              ; Fuellsprung
                spa     061              ; Versatz 0561
dx:             215     lo               ; Wort := 2 * Quotient
                spa     062              ; Versatz 0562
                240     t                ; Sprung
                spa     063              ; Versatz 0563
                211     r1               ; a
                spa     064              ; Versatz 0564
                050     sp               ; a >= 0
                spa     065              ; Versatz 0565
                211     r3               ; a < 0: b
                spa     066              ; Versatz 0566
                050     neg              ; b >= 0: negativ
                spa     067              ; Versatz 0567
                000     pos              ; Sprung
                spa     070              ; Versatz 0570
tab:            dw      020000000000     ; 10^0 = 1: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     071              ; Versatz 0571
                dw      012000000000     ; 10^1 = 10: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     072              ; Versatz 0572
                dw      022200000000     ; 10^2 = 100: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     073              ; Versatz 0573
                dw      036420000000     ; 10^3 = 1000: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     074              ; Versatz 0574
                dw      007041000000     ; 10^4 = 10000: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     075              ; Versatz 0575
                dw      020650100000     ; 10^5 = 100000: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     076              ; Versatz 0576
                dw      035022010000     ; 10^6 = 1000000: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
                spa     077              ; Versatz 0577
                dw      006113200400     ; 10^7 = 10000000: Bits ohne das hoechste ab Bit 31, dahinter die Endmarke
; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei
anschl_o:       abs     07540            ; Ansprungzelle ohne Rueckspeicherung
anschl_m:       abs     07541            ; Ansprungzelle mit Rueckspeicherung
init_55:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rueckkehrwort (AC) sichern
                211     upruf_o          ; Sprung 000 einspr_o holen (Ansprungzelle 7540: unbedingter Sprung)
                240     anschl_o         ; in Zelle 7540 schreiben
                211     upruf_m          ; Sprung 000 einspr_m holen (Ansprungzelle 7541: unbedingter Sprung)
                240     anschl_m         ; in Zelle 7541 schreiben
                000     rs               ; Rueckkehr: Folgezelle der Ausfuehrungszelle des Sofortbefehls (Stopp sx)
upruf_o:        000     einspr_o         ; Inhalt der Ansprungzelle 7540
upruf_m:        000     einspr_m         ; Inhalt der Ansprungzelle 7541
                end
