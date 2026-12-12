; direkt.asm - direkter Testrahmen fuer B 5.5 (Baustein bei Hauptleitadresse 0, Aufruf 025 einspr_o / einspr_m mit p1 im Aufrufwort) - erzeugt von gen/direkt_gen.py, nicht von Hand aendern
; 90 Faelle; Ergebniszellen ab 03000 (je Fall: AC nach dem Aufruf, R1, R3)
                start                    ; Zaehlung beginnt bei 0000
                000     anf_d            ; Zelle 0000: Sprung zum Testrahmen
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
anf_d:
                211     za0             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb0             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e0              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef0
                211     r3               ; R3
                240     eg0
                211     za1             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb1             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e1              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef1
                211     r3               ; R3
                240     eg1
                211     za2             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb2             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e2              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef2
                211     r3               ; R3
                240     eg2
                211     za3             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb3             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e3              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef3
                211     r3               ; R3
                240     eg3
                211     za4             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb4             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e4              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef4
                211     r3               ; R3
                240     eg4
                211     za5             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb5             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e5              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef5
                211     r3               ; R3
                240     eg5
                211     za6             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb6             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e6              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef6
                211     r3               ; R3
                240     eg6
                211     za7             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb7             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e7              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef7
                211     r3               ; R3
                240     eg7
                211     za8             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb8             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e8              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef8
                211     r3               ; R3
                240     eg8
                211     za9             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb9             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7540 (einspr_o)
                240     e9              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef9
                211     r3               ; R3
                240     eg9
                211     za10             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb10             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e10              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef10
                211     r3               ; R3
                240     eg10
                211     za11             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb11             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e11              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef11
                211     r3               ; R3
                240     eg11
                211     za12             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb12             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7540 (einspr_o)
                240     e12              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef12
                211     r3               ; R3
                240     eg12
                211     za13             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb13             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7540 (einspr_o)
                240     e13              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef13
                211     r3               ; R3
                240     eg13
                211     za14             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb14             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e14              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef14
                211     r3               ; R3
                240     eg14
                211     za15             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb15             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e15              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef15
                211     r3               ; R3
                240     eg15
                211     za16             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb16             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e16              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef16
                211     r3               ; R3
                240     eg16
                211     za17             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb17             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e17              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef17
                211     r3               ; R3
                240     eg17
                211     za18             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb18             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7540 (einspr_o)
                240     e18              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef18
                211     r3               ; R3
                240     eg18
                211     za19             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb19             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e19              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef19
                211     r3               ; R3
                240     eg19
                211     za20             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb20             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e20              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef20
                211     r3               ; R3
                240     eg20
                211     za21             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb21             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e21              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef21
                211     r3               ; R3
                240     eg21
                211     za22             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb22             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e22              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef22
                211     r3               ; R3
                240     eg22
                211     za23             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb23             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e23              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef23
                211     r3               ; R3
                240     eg23
                211     za24             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb24             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7541 (einspr_m)
                240     e24              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef24
                211     r3               ; R3
                240     eg24
                211     za25             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb25             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7541 (einspr_m)
                240     e25              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef25
                211     r3               ; R3
                240     eg25
                211     za26             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb26             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7541 (einspr_m)
                240     e26              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef26
                211     r3               ; R3
                240     eg26
                211     za27             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb27             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7541 (einspr_m)
                240     e27              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef27
                211     r3               ; R3
                240     eg27
                211     za28             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb28             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e28              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef28
                211     r3               ; R3
                240     eg28
                211     za29             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb29             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e29              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef29
                211     r3               ; R3
                240     eg29
                211     za30             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb30             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7541 (einspr_m)
                240     e30              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef30
                211     r3               ; R3
                240     eg30
                211     za31             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb31             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e31              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef31
                211     r3               ; R3
                240     eg31
                211     za32             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb32             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7541 (einspr_m)
                240     e32              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef32
                211     r3               ; R3
                240     eg32
                211     za33             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb33             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7540 (einspr_o)
                240     e33              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef33
                211     r3               ; R3
                240     eg33
                211     za34             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb34             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e34              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef34
                211     r3               ; R3
                240     eg34
                211     za35             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb35             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e35              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef35
                211     r3               ; R3
                240     eg35
                211     za36             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb36             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7541 (einspr_m)
                240     e36              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef36
                211     r3               ; R3
                240     eg36
                211     za37             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb37             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e37              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef37
                211     r3               ; R3
                240     eg37
                211     za38             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb38             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7540 (einspr_o)
                240     e38              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef38
                211     r3               ; R3
                240     eg38
                211     za39             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb39             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e39              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef39
                211     r3               ; R3
                240     eg39
                211     za40             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb40             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e40              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef40
                211     r3               ; R3
                240     eg40
                211     za41             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb41             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e41              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef41
                211     r3               ; R3
                240     eg41
                211     za42             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb42             ; AC := b
                240     r3               ; R3 := b
                dw      040000001025   ; Aufrufwort p1=4, 7540 (einspr_o)
                240     e42              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef42
                211     r3               ; R3
                240     eg42
                211     za43             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb43             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e43              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef43
                211     r3               ; R3
                240     eg43
                211     za44             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb44             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e44              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef44
                211     r3               ; R3
                240     eg44
                211     za45             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb45             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e45              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef45
                211     r3               ; R3
                240     eg45
                211     za46             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb46             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7541 (einspr_m)
                240     e46              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef46
                211     r3               ; R3
                240     eg46
                211     za47             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb47             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e47              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef47
                211     r3               ; R3
                240     eg47
                211     za48             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb48             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7541 (einspr_m)
                240     e48              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef48
                211     r3               ; R3
                240     eg48
                211     za49             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb49             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e49              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef49
                211     r3               ; R3
                240     eg49
                211     za50             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb50             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7540 (einspr_o)
                240     e50              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef50
                211     r3               ; R3
                240     eg50
                211     za51             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb51             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e51              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef51
                211     r3               ; R3
                240     eg51
                211     za52             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb52             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7541 (einspr_m)
                240     e52              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef52
                211     r3               ; R3
                240     eg52
                211     za53             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb53             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7541 (einspr_m)
                240     e53              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef53
                211     r3               ; R3
                240     eg53
                211     za54             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb54             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7540 (einspr_o)
                240     e54              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef54
                211     r3               ; R3
                240     eg54
                211     za55             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb55             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e55              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef55
                211     r3               ; R3
                240     eg55
                211     za56             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb56             ; AC := b
                240     r3               ; R3 := b
                dw      040000001025   ; Aufrufwort p1=4, 7540 (einspr_o)
                240     e56              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef56
                211     r3               ; R3
                240     eg56
                211     za57             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb57             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e57              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef57
                211     r3               ; R3
                240     eg57
                211     za58             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb58             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e58              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef58
                211     r3               ; R3
                240     eg58
                211     za59             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb59             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7541 (einspr_m)
                240     e59              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef59
                211     r3               ; R3
                240     eg59
                211     za60             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb60             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e60              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef60
                211     r3               ; R3
                240     eg60
                211     za61             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb61             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e61              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef61
                211     r3               ; R3
                240     eg61
                211     za62             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb62             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e62              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef62
                211     r3               ; R3
                240     eg62
                211     za63             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb63             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7540 (einspr_o)
                240     e63              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef63
                211     r3               ; R3
                240     eg63
                211     za64             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb64             ; AC := b
                240     r3               ; R3 := b
                dw      040000001025   ; Aufrufwort p1=4, 7540 (einspr_o)
                240     e64              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef64
                211     r3               ; R3
                240     eg64
                211     za65             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb65             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7540 (einspr_o)
                240     e65              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef65
                211     r3               ; R3
                240     eg65
                211     za66             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb66             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e66              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef66
                211     r3               ; R3
                240     eg66
                211     za67             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb67             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e67              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef67
                211     r3               ; R3
                240     eg67
                211     za68             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb68             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7540 (einspr_o)
                240     e68              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef68
                211     r3               ; R3
                240     eg68
                211     za69             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb69             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e69              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef69
                211     r3               ; R3
                240     eg69
                211     za70             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb70             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e70              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef70
                211     r3               ; R3
                240     eg70
                211     za71             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb71             ; AC := b
                240     r3               ; R3 := b
                dw      040000001025   ; Aufrufwort p1=4, 7540 (einspr_o)
                240     e71              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef71
                211     r3               ; R3
                240     eg71
                211     za72             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb72             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e72              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef72
                211     r3               ; R3
                240     eg72
                211     za73             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb73             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7540 (einspr_o)
                240     e73              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef73
                211     r3               ; R3
                240     eg73
                211     za74             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb74             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7540 (einspr_o)
                240     e74              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef74
                211     r3               ; R3
                240     eg74
                211     za75             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb75             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7540 (einspr_o)
                240     e75              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef75
                211     r3               ; R3
                240     eg75
                211     za76             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb76             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e76              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef76
                211     r3               ; R3
                240     eg76
                211     za77             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb77             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7541 (einspr_m)
                240     e77              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef77
                211     r3               ; R3
                240     eg77
                211     za78             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb78             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e78              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef78
                211     r3               ; R3
                240     eg78
                211     za79             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb79             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e79              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef79
                211     r3               ; R3
                240     eg79
                211     za80             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb80             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7541 (einspr_m)
                240     e80              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef80
                211     r3               ; R3
                240     eg80
                211     za81             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb81             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7541 (einspr_m)
                240     e81              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef81
                211     r3               ; R3
                240     eg81
                211     za82             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb82             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7540 (einspr_o)
                240     e82              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef82
                211     r3               ; R3
                240     eg82
                211     za83             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb83             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7540 (einspr_o)
                240     e83              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef83
                211     r3               ; R3
                240     eg83
                211     za84             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb84             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7541 (einspr_m)
                240     e84              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef84
                211     r3               ; R3
                240     eg84
                211     za85             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb85             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e85              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef85
                211     r3               ; R3
                240     eg85
                211     za86             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb86             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7541 (einspr_m)
                240     e86              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef86
                211     r3               ; R3
                240     eg86
                211     za87             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb87             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7541 (einspr_m)
                240     e87              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef87
                211     r3               ; R3
                240     eg87
                211     za88             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb88             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7540 (einspr_o)
                240     e88              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef88
                211     r3               ; R3
                240     eg88
                211     za89             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb89             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7541 (einspr_m)
                240     e89              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef89
                211     r3               ; R3
                240     eg89
                020     0                ; Stopp
za0:            dw      030   ; a = 12
zb0:            dw      010   ; b = 4
e0:             abs     03000
ef0:            abs     03001
eg0:            abs     03002
za1:            dw      077777777750   ; a = -12
zb1:            dw      010   ; b = 4
e1:             abs     03003
ef1:            abs     03004
eg1:            abs     03005
za2:            dw      077777777750   ; a = -12
zb2:            dw      077777777770   ; b = -4
e2:             abs     03006
ef2:            abs     03007
eg2:            abs     03010
za3:            dw      030   ; a = 12
zb3:            dw      077777777770   ; b = -4
e3:             abs     03011
ef3:            abs     03012
eg3:            abs     03013
za4:            dw      00   ; a = 0
zb4:            dw      012   ; b = 5
e4:             abs     03014
ef4:            abs     03015
eg4:            abs     03016
za5:            dw      00   ; a = 0
zb5:            dw      077777777776   ; b = -1
e5:             abs     03017
ef5:            abs     03020
eg5:            abs     03021
za6:            dw      016   ; a = 7
zb6:            dw      04   ; b = 2
e6:             abs     03022
ef6:            abs     03023
eg6:            abs     03024
za7:            dw      077777777762   ; a = -7
zb7:            dw      04   ; b = 2
e7:             abs     03025
ef7:            abs     03026
eg7:            abs     03027
za8:            dw      02   ; a = 1
zb8:            dw      06   ; b = 3
e8:             abs     03030
ef8:            abs     03031
eg8:            abs     03032
za9:            dw      04   ; a = 2
zb9:            dw      06   ; b = 3
e9:             abs     03033
ef9:            abs     03034
eg9:            abs     03035
za10:            dw      02   ; a = 1
zb10:            dw      02   ; b = 1
e10:             abs     03036
ef10:            abs     03037
eg10:            abs     03040
za11:            dw      012   ; a = 5
zb11:            dw      016   ; b = 7
e11:             abs     03041
ef11:            abs     03042
eg11:            abs     03043
za12:            dw      0310   ; a = 100
zb12:            dw      016   ; b = 7
e12:             abs     03044
ef12:            abs     03045
eg12:            abs     03046
za13:            dw      077777777776   ; a = -1
zb13:            dw      06   ; b = 3
e13:             abs     03047
ef13:            abs     03050
eg13:            abs     03051
za14:            dw      037777777776   ; a = 2147483647
zb14:            dw      02   ; b = 1
e14:             abs     03052
ef14:            abs     03053
eg14:            abs     03054
za15:            dw      040000000002   ; a = -2147483647
zb15:            dw      02   ; b = 1
e15:             abs     03055
ef15:            abs     03056
eg15:            abs     03057
za16:            dw      037777777776   ; a = 2147483647
zb16:            dw      040000000002   ; b = -2147483647
e16:             abs     03060
ef16:            abs     03061
eg16:            abs     03062
za17:            dw      037777777776   ; a = 2147483647
zb17:            dw      037777777776   ; b = 2147483647
e17:             abs     03063
ef17:            abs     03064
eg17:            abs     03065
za18:            dw      037777777776   ; a = 2147483647
zb18:            dw      024   ; b = 10
e18:             abs     03066
ef18:            abs     03067
eg18:            abs     03070
za19:            dw      037777777776   ; a = 2147483647
zb19:            dw      0114226400   ; b = 10000000
e19:             abs     03071
ef19:            abs     03072
eg19:            abs     03073
za20:            dw      0654   ; a = 214
zb20:            dw      02   ; b = 1
e20:             abs     03074
ef20:            abs     03075
eg20:            abs     03076
za21:            dw      037777777774   ; a = 2147483646
zb21:            dw      037777777776   ; b = 2147483647
e21:             abs     03077
ef21:            abs     03100
eg21:            abs     03101
za22:            dw      030   ; a = 12
zb22:            dw      010   ; b = 4
e22:             abs     03102
ef22:            abs     03103
eg22:            abs     03104
za23:            dw      077777777762   ; a = -7
zb23:            dw      04   ; b = 2
e23:             abs     03105
ef23:            abs     03106
eg23:            abs     03107
za24:            dw      02   ; a = 1
zb24:            dw      06   ; b = 3
e24:             abs     03110
ef24:            abs     03111
eg24:            abs     03112
za25:            dw      00   ; a = 0
zb25:            dw      012   ; b = 5
e25:             abs     03113
ef25:            abs     03114
eg25:            abs     03115
za26:            dw      037777777776   ; a = 2147483647
zb26:            dw      024   ; b = 10
e26:             abs     03116
ef26:            abs     03117
eg26:            abs     03120
za27:            dw      077777777470   ; a = -100
zb27:            dw      016   ; b = 7
e27:             abs     03121
ef27:            abs     03122
eg27:            abs     03123
za28:            dw      077777777022   ; a = -247
zb28:            dw      01020   ; b = 264
e28:             abs     03124
ef28:            abs     03125
eg28:            abs     03126
za29:            dw      077777777732   ; a = -19
zb29:            dw      077777170030   ; b = -100340
e29:             abs     03127
ef29:            abs     03130
eg29:            abs     03131
za30:            dw      077777040064   ; a = -122854
zb30:            dw      015156   ; b = 3383
e30:             abs     03132
ef30:            abs     03133
eg30:            abs     03134
za31:            dw      0331256   ; a = 55639
zb31:            dw      077777655052   ; b = -21227
e31:             abs     03135
ef31:            abs     03136
eg31:            abs     03137
za32:            dw      077707136100   ; a = -7447008
zb32:            dw      077777777720   ; b = -24
e32:             abs     03140
ef32:            abs     03141
eg32:            abs     03142
za33:            dw      02   ; a = 1
zb33:            dw      0115624716   ; b = 10196199
e33:             abs     03143
ef33:            abs     03144
eg33:            abs     03145
za34:            dw      077543201356   ; a = -20545161
zb34:            dw      02273262656   ; b = 158773975
e34:             abs     03146
ef34:            abs     03147
eg34:            abs     03150
za35:            dw      011720242   ; a = 1298513
zb35:            dw      072014   ; b = 14854
e35:             abs     03151
ef35:            abs     03152
eg35:            abs     03153
za36:            dw      0174162   ; a = 31801
zb36:            dw      033620   ; b = 7112
e36:             abs     03154
ef36:            abs     03155
eg36:            abs     03156
za37:            dw      061150   ; a = 12596
zb37:            dw      077777631614   ; b = -26170
e37:             abs     03157
ef37:            abs     03160
eg37:            abs     03161
za38:            dw      077777560554   ; a = -36682
zb38:            dw      077763463514   ; b = -1625178
e38:             abs     03162
ef38:            abs     03163
eg38:            abs     03164
za39:            dw      077765240314   ; a = -1400730
zb39:            dw      037112   ; b = 7973
e39:             abs     03165
ef39:            abs     03166
eg39:            abs     03167
za40:            dw      077777777600   ; a = -64
zb40:            dw      01076152   ; b = 146997
e40:             abs     03170
ef40:            abs     03171
eg40:            abs     03172
za41:            dw      070426716   ; a = 7411431
zb41:            dw      0167170   ; b = 30524
e41:             abs     03173
ef41:            abs     03174
eg41:            abs     03175
za42:            dw      077777537620   ; a = -41016
zb42:            dw      0262743232   ; b = 23454541
e42:             abs     03176
ef42:            abs     03177
eg42:            abs     03200
za43:            dw      077777776156   ; a = -457
zb43:            dw      077772210576   ; b = -751425
e43:             abs     03201
ef43:            abs     03202
eg43:            abs     03203
za44:            dw      077777777776   ; a = -1
zb44:            dw      077777771274   ; b = -1698
e44:             abs     03204
ef44:            abs     03205
eg44:            abs     03206
za45:            dw      021702   ; a = 4577
zb45:            dw      0710   ; b = 228
e45:             abs     03207
ef45:            abs     03210
eg45:            abs     03211
za46:            dw      077777727152   ; a = -10443
zb46:            dw      077777777776   ; b = -1
e46:             abs     03212
ef46:            abs     03213
eg46:            abs     03214
za47:            dw      077777777734   ; a = -18
zb47:            dw      016   ; b = 7
e47:             abs     03215
ef47:            abs     03216
eg47:            abs     03217
za48:            dw      077777777474   ; a = -98
zb48:            dw      06522253752   ; b = 446999541
e48:             abs     03220
ef48:            abs     03221
eg48:            abs     03222
za49:            dw      0144232446   ; a = 13146771
zb49:            dw      0166366   ; b = 30331
e49:             abs     03223
ef49:            abs     03224
eg49:            abs     03225
za50:            dw      077753447644   ; a = -2676782
zb50:            dw      077777777740   ; b = -16
e50:             abs     03226
ef50:            abs     03227
eg50:            abs     03230
za51:            dw      0254030   ; a = 44044
zb51:            dw      077777777736   ; b = -17
e51:             abs     03231
ef51:            abs     03232
eg51:            abs     03233
za52:            dw      077102645134   ; a = -58350290
zb52:            dw      05141254   ; b = 680278
e52:             abs     03234
ef52:            abs     03235
eg52:            abs     03236
za53:            dw      074367241612   ; a = -236019259
zb53:            dw      077614564254   ; b = -15109034
e53:             abs     03237
ef53:            abs     03240
eg53:            abs     03241
za54:            dw      0365522   ; a = 62889
zb54:            dw      0372204   ; b = 64066
e54:             abs     03242
ef54:            abs     03243
eg54:            abs     03244
za55:            dw      077704506760   ; a = -7780616
zb55:            dw      077777777452   ; b = -107
e55:             abs     03245
ef55:            abs     03246
eg55:            abs     03247
za56:            dw      05074221056   ; a = 343445783
zb56:            dw      077777727734   ; b = -10258
e56:             abs     03250
ef56:            abs     03251
eg56:            abs     03252
za57:            dw      077777761730   ; a = -3604
zb57:            dw      072666303510   ; b = -345193564
e57:             abs     03253
ef57:            abs     03254
eg57:            abs     03255
za58:            dw      077777776024   ; a = -502
zb58:            dw      01225265114   ; b = 86684966
e58:             abs     03256
ef58:            abs     03257
eg58:            abs     03260
za59:            dw      077777765216   ; a = -2745
zb59:            dw      01751244220   ; b = 131245128
e59:             abs     03261
ef59:            abs     03262
eg59:            abs     03263
za60:            dw      01374016   ; a = 195591
zb60:            dw      077777743060   ; b = -7400
e60:             abs     03264
ef60:            abs     03265
eg60:            abs     03266
za61:            dw      077777415560   ; a = -62024
zb61:            dw      077777611064   ; b = -30438
e61:             abs     03267
ef61:            abs     03270
eg61:            abs     03271
za62:            dw      077443603744   ; a = -28867598
zb62:            dw      05711434272   ; b = 395517021
e62:             abs     03272
ef62:            abs     03273
eg62:            abs     03274
za63:            dw      02076532   ; a = 278189
zb63:            dw      0447256   ; b = 75607
e63:             abs     03275
ef63:            abs     03276
eg63:            abs     03277
za64:            dw      0214   ; a = 70
zb64:            dw      077777771646   ; b = -1581
e64:             abs     03300
ef64:            abs     03301
eg64:            abs     03302
za65:            dw      054003230232   ; a = -1341745075
zb65:            dw      073400364504   ; b = -301927262
e65:             abs     03303
ef65:            abs     03304
eg65:            abs     03305
za66:            dw      077777776500   ; a = -352
zb66:            dw      0255500   ; b = 44448
e66:             abs     03306
ef66:            abs     03307
eg66:            abs     03310
za67:            dw      020   ; a = 8
zb67:            dw      03713555134   ; b = 261582126
e67:             abs     03311
ef67:            abs     03312
eg67:            abs     03313
za68:            dw      077777762724   ; a = -3350
zb68:            dw      077777777772   ; b = -3
e68:             abs     03314
ef68:            abs     03315
eg68:            abs     03316
za69:            dw      077777764522   ; a = -2903
zb69:            dw      077777330220   ; b = -75704
e69:             abs     03317
ef69:            abs     03320
eg69:            abs     03321
za70:            dw      0674   ; a = 222
zb70:            dw      022730264066   ; b = 1269871643
e70:             abs     03322
ef70:            abs     03323
eg70:            abs     03324
za71:            dw      02704   ; a = 738
zb71:            dw      0112   ; b = 37
e71:             abs     03325
ef71:            abs     03326
eg71:            abs     03327
za72:            dw      077777777746   ; a = -13
zb72:            dw      0370561550   ; b = 32600500
e72:             abs     03330
ef72:            abs     03331
eg72:            abs     03332
za73:            dw      077775671470   ; a = -280164
zb73:            dw      014365706   ; b = 1635811
e73:             abs     03333
ef73:            abs     03334
eg73:            abs     03335
za74:            dw      077777777742   ; a = -15
zb74:            dw      0116   ; b = 39
e74:             abs     03336
ef74:            abs     03337
eg74:            abs     03340
za75:            dw      077777777652   ; a = -43
zb75:            dw      012122   ; b = 2601
e75:             abs     03341
ef75:            abs     03342
eg75:            abs     03343
za76:            dw      0335606   ; a = 56771
zb76:            dw      077706723736   ; b = -7482385
e76:             abs     03344
ef76:            abs     03345
eg76:            abs     03346
za77:            dw      032425670550   ; a = 1781250228
zb77:            dw      036522   ; b = 7849
e77:             abs     03347
ef77:            abs     03350
eg77:            abs     03351
za78:            dw      077777777562   ; a = -71
zb78:            dw      02   ; b = 1
e78:             abs     03352
ef78:            abs     03353
eg78:            abs     03354
za79:            dw      0171620214   ; a = 15962182
zb79:            dw      035742624   ; b = 3924682
e79:             abs     03355
ef79:            abs     03356
eg79:            abs     03357
za80:            dw      063756   ; a = 13303
zb80:            dw      077777777476   ; b = -97
e80:             abs     03360
ef80:            abs     03361
eg80:            abs     03362
za81:            dw      066   ; a = 27
zb81:            dw      04541564   ; b = 614842
e81:             abs     03363
ef81:            abs     03364
eg81:            abs     03365
za82:            dw      0326170   ; a = 54844
zb82:            dw      074516774   ; b = 7950078
e82:             abs     03366
ef82:            abs     03367
eg82:            abs     03370
za83:            dw      077522024334   ; a = -22801298
zb83:            dw      077315455504   ; b = -40161886
e83:             abs     03371
ef83:            abs     03372
eg83:            abs     03373
za84:            dw      077777777124   ; a = -214
zb84:            dw      02540   ; b = 688
e84:             abs     03374
ef84:            abs     03375
eg84:            abs     03376
za85:            dw      0125664   ; a = 21978
zb85:            dw      077777777724   ; b = -22
e85:             abs     03377
ef85:            abs     03400
eg85:            abs     03401
za86:            dw      077777777770   ; a = -4
zb86:            dw      077777772442   ; b = -1391
e86:             abs     03402
ef86:            abs     03403
eg86:            abs     03404
za87:            dw      017130404   ; a = 1988738
zb87:            dw      077777777540   ; b = -80
e87:             abs     03405
ef87:            abs     03406
eg87:            abs     03407
za88:            dw      06310170   ; a = 837692
zb88:            dw      077214757370   ; b = -48631940
e88:             abs     03410
ef88:            abs     03411
eg88:            abs     03412
za89:            dw      0231342   ; a = 39281
zb89:            dw      0174   ; b = 62
e89:             abs     03413
ef89:            abs     03414
eg89:            abs     03415
ende:           end

;#PRUEFE-START
; US=1
; 3000: 00000000006   # Fall 0 AC: 12 : 4 * 10^0 = 3
; 3001: 00000000030   # Fall 0 R1
; 3002: 00000000010   # Fall 0 R3
; 3003: 77777777772   # Fall 1 AC: -12 : 4 * 10^0 = -3
; 3004: 77777777750   # Fall 1 R1
; 3005: 00000000010   # Fall 1 R3
; 3006: 00000000006   # Fall 2 AC: -12 : -4 * 10^0 = 3
; 3007: 77777777750   # Fall 2 R1
; 3010: 77777777770   # Fall 2 R3
; 3011: 77777777772   # Fall 3 AC: 12 : -4 * 10^0 = -3
; 3012: 00000000030   # Fall 3 R1
; 3013: 77777777770   # Fall 3 R3
; 3014: 00000000000   # Fall 4 AC: 0 : 5 * 10^0 = 0
; 3015: 00000000000   # Fall 4 R1
; 3016: 00000000012   # Fall 4 R3
; 3017: 00000000000   # Fall 5 AC: 0 : -1 * 10^7 = 0
; 3020: 00000000000   # Fall 5 R1
; 3021: 77777777776   # Fall 5 R3
; 3022: 00000000006   # Fall 6 AC: 7 : 2 * 10^0 = 3
; 3023: 00000000016   # Fall 6 R1
; 3024: 00000000004   # Fall 6 R3
; 3025: 77777777772   # Fall 7 AC: -7 : 2 * 10^0 = -3
; 3026: 77777777762   # Fall 7 R1
; 3027: 00000000004   # Fall 7 R3
; 3030: 00031334652   # Fall 8 AC: 1 : 3 * 10^7 = 3333333
; 3031: 00000000002   # Fall 8 R1
; 3032: 00000000006   # Fall 8 R3
; 3033: 00000000014   # Fall 9 AC: 2 : 3 * 10^1 = 6
; 3034: 00000000004   # Fall 9 R1
; 3035: 00000000006   # Fall 9 R3
; 3036: 00114226400   # Fall 10 AC: 1 : 1 * 10^7 = 10000000
; 3037: 00000000002   # Fall 10 R1
; 3040: 00000000002   # Fall 10 R3
; 3041: 00000000000   # Fall 11 AC: 5 : 7 * 10^0 = 0
; 3042: 00000000012   # Fall 11 R1
; 3043: 00000000016   # Fall 11 R3
; 3044: 00000005450   # Fall 12 AC: 100 : 7 * 10^2 = 1428
; 3045: 00000000310   # Fall 12 R1
; 3046: 00000000016   # Fall 12 R3
; 3047: 77777776546   # Fall 13 AC: -1 : 3 * 10^3 = -333
; 3050: 77777777776   # Fall 13 R1
; 3051: 00000000006   # Fall 13 R3
; 3052: 37777777776   # Fall 14 AC: 2147483647 : 1 * 10^0 = 2147483647
; 3053: 37777777776   # Fall 14 R1
; 3054: 00000000002   # Fall 14 R3
; 3055: 40000000002   # Fall 15 AC: -2147483647 : 1 * 10^0 = -2147483647
; 3056: 40000000002   # Fall 15 R1
; 3057: 00000000002   # Fall 15 R3
; 3060: 77777777776   # Fall 16 AC: 2147483647 : -2147483647 * 10^0 = -1
; 3061: 37777777776   # Fall 16 R1
; 3062: 40000000002   # Fall 16 R3
; 3063: 00114226400   # Fall 17 AC: 2147483647 : 2147483647 * 10^7 = 10000000
; 3064: 37777777776   # Fall 17 R1
; 3065: 37777777776   # Fall 17 R3
; 3066: 37777777776   # Fall 18 AC: 2147483647 : 10 * 10^1 = 2147483647
; 3067: 37777777776   # Fall 18 R1
; 3070: 00000000024   # Fall 18 R3
; 3071: 37777777776   # Fall 19 AC: 2147483647 : 10000000 * 10^7 = 2147483647
; 3072: 37777777776   # Fall 19 R1
; 3073: 00114226400   # Fall 19 R3
; 3074: 37706717000   # Fall 20 AC: 214 : 1 * 10^7 = 2140000000
; 3075: 00000000654   # Fall 20 R1
; 3076: 00000000002   # Fall 20 R3
; 3077: 00114226376   # Fall 21 AC: 2147483646 : 2147483647 * 10^7 = 9999999
; 3100: 37777777774   # Fall 21 R1
; 3101: 37777777776   # Fall 21 R3
; 3102: 00000000006   # Fall 22 AC: 12 : 4 * 10^0 = 3
; 3103: 00000000006   # Fall 22 R1
; 3104: 00000000010   # Fall 22 R3
; 3105: 77777777772   # Fall 23 AC: -7 : 2 * 10^0 = -3
; 3106: 77777777772   # Fall 23 R1
; 3107: 00000000004   # Fall 23 R3
; 3110: 00031334652   # Fall 24 AC: 1 : 3 * 10^7 = 3333333
; 3111: 00031334652   # Fall 24 R1
; 3112: 00000000006   # Fall 24 R3
; 3113: 00000000000   # Fall 25 AC: 0 : 5 * 10^2 = 0
; 3114: 00000000000   # Fall 25 R1
; 3115: 00000000012   # Fall 25 R3
; 3116: 37777777776   # Fall 26 AC: 2147483647 : 10 * 10^1 = 2147483647
; 3117: 37777777776   # Fall 26 R1
; 3120: 00000000024   # Fall 26 R3
; 3121: 77777772330   # Fall 27 AC: -100 : 7 * 10^2 = -1428
; 3122: 77777772330   # Fall 27 R1
; 3123: 00000000016   # Fall 27 R3
; 3124: 00000000000   # Fall 28 AC: -247 : 264 * 10^0 = 0
; 3125: 00000000000   # Fall 28 R1
; 3126: 00000001020   # Fall 28 R3
; 3127: 00000000000   # Fall 29 AC: -19 : -100340 * 10^0 = 0
; 3130: 00000000000   # Fall 29 R1
; 3131: 77777170030   # Fall 29 R3
; 3132: 77775165342   # Fall 30 AC: -122854 : 3383 * 10^4 = -363151
; 3133: 77775165342   # Fall 30 R1
; 3134: 00000015156   # Fall 30 R3
; 3135: 77777777774   # Fall 31 AC: 55639 : -21227 * 10^0 = -2
; 3136: 77777777774   # Fall 31 R1
; 3137: 77777655052   # Fall 31 R3
; 3140: 04477256100   # Fall 32 AC: -7447008 : -24 * 10^3 = 310292000
; 3141: 04477256100   # Fall 32 R1
; 3142: 77777777720   # Fall 32 R3
; 3143: 00000000000   # Fall 33 AC: 1 : 10196199 * 10^3 = 0
; 3144: 00000000002   # Fall 33 R1
; 3145: 00115624716   # Fall 33 R3
; 3146: 00000000000   # Fall 34 AC: -20545161 : 158773975 * 10^0 = 0
; 3147: 00000000000   # Fall 34 R1
; 3150: 02273262656   # Fall 34 R3
; 3151: 00102543640   # Fall 35 AC: 1298513 : 14854 * 10^5 = 8741840
; 3152: 00102543640   # Fall 35 R1
; 3153: 00000072014   # Fall 35 R3
; 3154: 00000256524   # Fall 36 AC: 31801 : 7112 * 10^4 = 44714
; 3155: 00000256524   # Fall 36 R1
; 3156: 00000033620   # Fall 36 R3
; 3157: 77777503772   # Fall 37 AC: 12596 : -26170 * 10^5 = -48131
; 3160: 00000061150   # Fall 37 R1
; 3161: 77777631614   # Fall 37 R3
; 3162: 00000000004   # Fall 38 AC: -36682 : -1625178 * 10^2 = 2
; 3163: 77777560554   # Fall 38 R1
; 3164: 77763463514   # Fall 38 R3
; 3165: 75303505520   # Fall 39 AC: -1400730 : 7973 * 10^6 = -175684184
; 3166: 77765240314   # Fall 39 R1
; 3167: 00000037112   # Fall 39 R3
; 3170: 00000000000   # Fall 40 AC: -64 : 146997 * 10^0 = 0
; 3171: 00000000000   # Fall 40 R1
; 3172: 00001076152   # Fall 40 R3
; 3173: 03474357450   # Fall 41 AC: 7411431 : 30524 * 10^6 = 242806676
; 3174: 00070426716   # Fall 41 R1
; 3175: 00000167170   # Fall 41 R3
; 3176: 77777777736   # Fall 42 AC: -41016 : 23454541 * 10^4 = -17
; 3177: 77777537620   # Fall 42 R1
; 3200: 00262743232   # Fall 42 R3
; 3201: 00000002300   # Fall 43 AC: -457 : -751425 * 10^6 = 608
; 3202: 77777776156   # Fall 43 R1
; 3203: 77772210576   # Fall 43 R3
; 3204: 00000000164   # Fall 44 AC: -1 : -1698 * 10^5 = 58
; 3205: 00000000164   # Fall 44 R1
; 3206: 77777771274   # Fall 44 R3
; 3207: 00017241500   # Fall 45 AC: 4577 : 228 * 10^5 = 2007456
; 3210: 00000021702   # Fall 45 R1
; 3211: 00000000710   # Fall 45 R3
; 3212: 00000627734   # Fall 46 AC: -10443 : -1 * 10^1 = 104430
; 3213: 00000627734   # Fall 46 R1
; 3214: 77777777776   # Fall 46 R3
; 3215: 77776023424   # Fall 47 AC: -18 : 7 * 10^5 = -257142
; 3216: 77777777734   # Fall 47 R1
; 3217: 00000000016   # Fall 47 R3
; 3220: 00000000000   # Fall 48 AC: -98 : 446999541 * 10^2 = 0
; 3221: 00000000000   # Fall 48 R1
; 3222: 06522253752   # Fall 48 R3
; 3223: 00000001542   # Fall 49 AC: 13146771 : 30331 * 10^0 = 433
; 3224: 00000001542   # Fall 49 R1
; 3225: 00000166366   # Fall 49 R3
; 3226: 00177507076   # Fall 50 AC: -2676782 : -16 * 10^2 = 16729887
; 3227: 77753447644   # Fall 50 R1
; 3230: 77777777740   # Fall 50 R3
; 3231: 77777765704   # Fall 51 AC: 44044 : -17 * 10^0 = -2590
; 3232: 77777765704   # Fall 51 R1
; 3233: 77777777736   # Fall 51 R3
; 3234: 77777260744   # Fall 52 AC: -58350290 : 680278 * 10^3 = -85774
; 3235: 77777260744   # Fall 52 R1
; 3236: 00005141254   # Fall 52 R3
; 3237: 00000000470   # Fall 53 AC: -236019259 : -15109034 * 10^1 = 156
; 3240: 00000000470   # Fall 53 R1
; 3241: 77614564254   # Fall 53 R3
; 3242: 00000000304   # Fall 54 AC: 62889 : 64066 * 10^2 = 98
; 3243: 00000365522   # Fall 54 R1
; 3244: 00000372204   # Fall 54 R3
; 3245: 00000434030   # Fall 55 AC: -7780616 : -107 * 10^0 = 72716
; 3246: 00000434030   # Fall 55 R1
; 3247: 77777777452   # Fall 55 R3
; 3250: 73005475202   # Fall 56 AC: 343445783 : -10258 * 10^4 = -334807743
; 3251: 05074221056   # Fall 56 R1
; 3252: 77777727734   # Fall 56 R3
; 3253: 00000000002   # Fall 57 AC: -3604 : -345193564 * 10^5 = 1
; 3254: 77777761730   # Fall 57 R1
; 3255: 72666303510   # Fall 57 R3
; 3256: 00000000000   # Fall 58 AC: -502 : 86684966 * 10^5 = 0
; 3257: 00000000000   # Fall 58 R1
; 3260: 01225265114   # Fall 58 R3
; 3261: 00000000000   # Fall 59 AC: -2745 : 131245128 * 10^4 = 0
; 3262: 00000000000   # Fall 59 R1
; 3263: 01751244220   # Fall 59 R3
; 3264: 77466261040   # Fall 60 AC: 195591 : -7400 * 10^6 = -26431216
; 3265: 00001374016   # Fall 60 R1
; 3266: 77777743060   # Fall 60 R3
; 3267: 00017427650   # Fall 61 AC: -62024 : -30438 * 10^6 = 2037716
; 3270: 77777415560   # Fall 61 R1
; 3271: 77777611064   # Fall 61 R3
; 3272: 77777743374   # Fall 62 AC: -28867598 : 395517021 * 10^5 = -7298
; 3273: 77777743374   # Fall 62 R1
; 3274: 05711434272   # Fall 62 R3
; 3275: 00000016276   # Fall 63 AC: 278189 : 75607 * 10^3 = 3679
; 3276: 00002076532   # Fall 63 R1
; 3277: 00000447256   # Fall 63 R3
; 3300: 77777776214   # Fall 64 AC: 70 : -1581 * 10^4 = -442
; 3301: 00000000214   # Fall 64 R1
; 3302: 77777771646   # Fall 64 R3
; 3303: 00000000130   # Fall 65 AC: -1341745075 : -301927262 * 10^1 = 44
; 3304: 54003230232   # Fall 65 R1
; 3305: 73400364504   # Fall 65 R3
; 3306: 77777774722   # Fall 66 AC: -352 : 44448 * 10^5 = -791
; 3307: 77777776500   # Fall 66 R1
; 3310: 00000255500   # Fall 66 R3
; 3311: 00000000000   # Fall 67 AC: 8 : 261582126 * 10^5 = 0
; 3312: 00000000020   # Fall 67 R1
; 3313: 03713555134   # Fall 67 R3
; 3314: 00000053474   # Fall 68 AC: -3350 : -3 * 10^1 = 11166
; 3315: 77777762724   # Fall 68 R1
; 3316: 77777777772   # Fall 68 R3
; 3317: 00000225624   # Fall 69 AC: -2903 : -75704 * 10^6 = 38346
; 3320: 77777764522   # Fall 69 R1
; 3321: 77777330220   # Fall 69 R3
; 3322: 00000000000   # Fall 70 AC: 222 : 1269871643 * 10^6 = 0
; 3323: 00000000674   # Fall 70 R1
; 3324: 22730264066   # Fall 70 R3
; 3325: 00001413106   # Fall 71 AC: 738 : 37 * 10^4 = 199459
; 3326: 00000002704   # Fall 71 R1
; 3327: 00000000112   # Fall 71 R3
; 3330: 00000000000   # Fall 72 AC: -13 : 32600500 * 10^0 = 0
; 3331: 77777777746   # Fall 72 R1
; 3332: 00370561550   # Fall 72 R3
; 3333: 00000000000   # Fall 73 AC: -280164 : 1635811 * 10^0 = 0
; 3334: 77775671470   # Fall 73 R1
; 3335: 00014365706   # Fall 73 R3
; 3336: 77742517756   # Fall 74 AC: -15 : 39 * 10^7 = -3846153
; 3337: 77777777742   # Fall 74 R1
; 3340: 00000000116   # Fall 74 R3
; 3341: 77777777740   # Fall 75 AC: -43 : 2601 * 10^3 = -16
; 3342: 77777777652   # Fall 75 R1
; 3343: 00000012122   # Fall 75 R3
; 3344: 00000000000   # Fall 76 AC: 56771 : -7482385 * 10^0 = 0
; 3345: 00000000000   # Fall 76 R1
; 3346: 77706723736   # Fall 76 R3
; 3347: 00255110260   # Fall 77 AC: 1781250228 : 7849 * 10^2 = 22693976
; 3350: 00255110260   # Fall 77 R1
; 3351: 00000036522   # Fall 77 R3
; 3352: 77777777562   # Fall 78 AC: -71 : 1 * 10^0 = -71
; 3353: 77777777562   # Fall 78 R1
; 3354: 00000000002   # Fall 78 R3
; 3355: 00003064560   # Fall 79 AC: 15962182 : 3924682 * 10^5 = 406712
; 3356: 00003064560   # Fall 79 R1
; 3357: 00035742624   # Fall 79 R3
; 3360: 75751527756   # Fall 80 AC: 13303 : -97 * 10^6 = -137144329
; 3361: 75751527756   # Fall 80 R1
; 3362: 77777777476   # Fall 80 R3
; 3363: 00000000000   # Fall 81 AC: 27 : 614842 * 10^1 = 0
; 3364: 00000000000   # Fall 81 R1
; 3365: 00004541564   # Fall 81 R3
; 3366: 00000000000   # Fall 82 AC: 54844 : 7950078 * 10^1 = 0
; 3367: 00000326170   # Fall 82 R1
; 3370: 00074516774   # Fall 82 R3
; 3371: 00000335612   # Fall 83 AC: -22801298 : -40161886 * 10^5 = 56773
; 3372: 77522024334   # Fall 83 R1
; 3373: 77315455504   # Fall 83 R3
; 3374: 77777606400   # Fall 84 AC: -214 : 688 * 10^5 = -31104
; 3375: 77777606400   # Fall 84 R1
; 3376: 00000002540   # Fall 84 R3
; 3377: 61072170200   # Fall 85 AC: 21978 : -22 * 10^6 = -999000000
; 3400: 00000125664   # Fall 85 R1
; 3401: 77777777724   # Fall 85 R3
; 3402: 00000000000   # Fall 86 AC: -4 : -1391 * 10^1 = 0
; 3403: 00000000000   # Fall 86 R1
; 3404: 77777772442   # Fall 86 R3
; 3405: 77777636712   # Fall 87 AC: 1988738 : -80 * 10^0 = -24859
; 3406: 77777636712   # Fall 87 R1
; 3407: 77777777540   # Fall 87 R3
; 3410: 77777674556   # Fall 88 AC: 837692 : -48631940 * 10^6 = -17225
; 3411: 00006310170   # Fall 88 R1
; 3412: 77214757370   # Fall 88 R3
; 3413: 00000367370   # Fall 89 AC: 39281 : 62 * 10^2 = 63356
; 3414: 00000367370   # Fall 89 R1
; 3415: 00000000174   # Fall 89 R3
;#PRUEFE-ENDE
