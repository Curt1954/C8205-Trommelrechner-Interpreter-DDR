; direkt.asm - direkter Testrahmen fuer B 5.4 (Baustein bei Hauptleitadresse 0, Aufruf 025 einspr_o / einspr_m mit p1 im Aufrufwort) - erzeugt von gen/direkt_gen.py, nicht von Hand aendern
; 90 Faelle; Ergebniszellen ab 03000 (je Fall: AC nach dem Aufruf, R1, R3)
                start                    ; Zaehlung beginnt bei 0000
                000     anf_d            ; Zelle 0000: Sprung zum Testrahmen
; Arbeitszellen (Arbeitsbereich, nie verschoben; ohne die gesperrten Zellen der Tabelle 11 und ohne jw0 bis jw9 von B 4.4; Wahl nach Sektor)
rs:             abs     07765            ; Rueckkehrwort
mod:            abs     07751            ; 0 = ohne Rueckspeicherung, sonst mit
za:             abs     07747            ; Multiplikand Zc (der groessere Betrag / 2)
ua:             abs     07761            ; |a| (Wort)
ub:             abs     07746            ; |b| (Wort)
dd:             abs     07763            ; Teiler D = 10^p1
ddm:            abs     07752            ; D - 1
dsh:            abs     07755            ; Schieberegister der Bits des Multiplikators (mit Endmarke)
lo:             abs     07767            ; Produkt P, niederer Teil (Basis 2^31); in der Division Schieberegister y
hi:             abs     07766            ; Produkt P, hoeherer Teil; in der Division Rest r
cn:             abs     07701            ; Zaehler der Division (215 je Schritt)
t:              abs     07754            ; Zwischenzelle (Ergebniswort)
r1:             abs     07773            ; R1 (a, Ergebnis bei Rueckspeicherung)
r3:             abs     07774            ; R3 (b)
z12:            abs     07644            ; Nullzelle des Minimalprogramms: 616 dreht 12 mal links
; ---- Fenster (erzeugt von testscripte/b54_lage.py, nicht von Hand aendern). Zeit vor Speicher; jede Zelle mit spa auf ihrem Versatz.
;      Konstanten liegen in Kopien auf dem Sektor, den der Befehl braucht (Name <konstante>_<relativadresse>).
;      Modellzeiten je Kette (Takte, ein Durchlauf): d0 129, x0 64, n0 113, x1 71, d1 130, x2 53, n1 113, x3 66
;      fl 25, m0 152, m0n 125, m1 193, m1c 158, m1n 136, m1o 125, beginn 232
;      aw 97, bw 110, ma 65, mfert 163, ueber 74, dx 66, sp 10, neg 13
;      pos 5, esp 56, eend 5
                spa     001              ; Versatz 0001
einspr_o:       240     rs               ; 7542: Rueckkehrwort 000 <Folgeadresse> sichern
                spa     002              ; Versatz 0002
                241     mod              ; mod := 0 (ohne Rueckspeicherung)
                spa     003              ; Versatz 0003
                000     beginn           ; Sprung
                spa     004              ; Versatz 0004
einspr_m:       240     rs               ; 7543: Rueckkehrwort sichern
                spa     005              ; Versatz 0005
                211     c_eins_514       ; AC := 1
                spa     006              ; Versatz 0006
                240     mod              ; mod := 1 (mit Rueckspeicherung)
                spa     007              ; Versatz 0007
                000     beginn           ; Sprung
                spa     010              ; Versatz 0010
c31_10:         dw     020000000000     ; 2^31
                spa     011              ; Versatz 0011
f11:            000     m0               ; Bit 0
                spa     014              ; Versatz 0014
f14:            211     ub               ; Sprung
                spa     015              ; Versatz 0015
                210     c_eins_64        ; AC := |b| + 1 (Endmarke in Bit 0)
                spa     016              ; Versatz 0016
                000     f542             ; Fuellsprung
                spa     017              ; Versatz 0017
f17:            240     hi               ; r := 2 r + 1 - D
                spa     020              ; Versatz 0020
                215     lo               ; y := 2 y
                spa     021              ; Versatz 0021
                210     c_eins_253       ; + Quotientenbit 1
                spa     022              ; Versatz 0022
                000     f535             ; Fuellsprung
                spa     024              ; Versatz 0024
f24:            241     hi               ; hi := 0
                spa     025              ; Versatz 0025
                311     r3               ; b = 0?
                spa     026              ; Versatz 0026
                000     f112             ; Fuellsprung
                spa     027              ; Versatz 0027
f27:            213     ua               ; Multiplikator b: AC := |a| / 2 = Zc
                spa     030              ; Versatz 0030
                000     f340             ; Fuellsprung
                spa     031              ; Versatz 0031
x2:             215     cn               ; Zaehler schieben
                spa     032              ; Versatz 0032
                240     cn               ; Sprung
                spa     033              ; Versatz 0033
                040     d1               ; weiter, Bit 1
                spa     034              ; Versatz 0034
                000     f512             ; Fuellsprung
                spa     035              ; Versatz 0035
m0:             215     lo               ; Bit 0: P := 2 P; AC := 2 lo
                spa     036              ; Versatz 0036
                220     c31_70           ; 2 lo - 2^31
                spa     037              ; Versatz 0037
                040     m0n              ; negativ: kein Uebertrag
                spa     040              ; Versatz 0040
                000     f556             ; Fuellsprung
                spa     041              ; Versatz 0041
c_eins_41:      dw     1                ; 1
                spa     043              ; Versatz 0043
m1c:            210     c31_212          ; AC := 2 lo + Zc - 2^31
                spa     044              ; Versatz 0044
                000     f470             ; Fuellsprung
                spa     045              ; Versatz 0045
f45:            215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     046              ; Versatz 0046
                240     dsh              ; Sprung
                spa     047              ; Versatz 0047
                040     m1               ; Bit 1 (oder Endmarke)
                spa     050              ; Versatz 0050
                000     m0               ; Bit 0
                spa     052              ; Versatz 0052
f52:            220     ua               ; |b| - |a|
                spa     053              ; Versatz 0053
                050     ma               ; |b| >= |a|: Multiplikator a
                spa     054              ; Versatz 0054
                000     f27              ; Fuellsprung
                spa     057              ; Versatz 0057
m1o:            210     c31_551          ; AC := 2 lo + Zc
                spa     060              ; Versatz 0060
                240     lo               ; lo := 2 lo + Zc
                spa     061              ; Versatz 0061
                000     f357             ; Fuellsprung
                spa     062              ; Versatz 0062
eend:           211     t                ; AC := Ergebnis
                spa     063              ; Versatz 0063
                000     rs               ; Rueckkehr
                spa     064              ; Versatz 0064
c_eins_64:      dw     1                ; 1
                spa     065              ; Versatz 0065
ueber:          211     c_max_173        ; kuenstlicher Ueberlauf: AC := 2^32 - 1
                spa     066              ; Versatz 0066
                210     c_eins_41        ; + 1: Ueberlauf (FUE, US), Halt vor dem naechsten Befehl
                spa     067              ; Versatz 0067
                000     rs               ; Wiederaufnahme: Rueckkehr ohne Ergebnis
                spa     070              ; Versatz 0070
c31_70:         dw     020000000000     ; 2^31
                spa     071              ; Versatz 0071
x0:             215     cn               ; Zaehler schieben
                spa     072              ; Versatz 0072
                240     cn               ; Sprung
                spa     073              ; Versatz 0073
                040     d1               ; weiter, Bit 1
                spa     074              ; Versatz 0074
                000     f171             ; Fuellsprung
                spa     075              ; Versatz 0075
f75:            240     lo               ; y := neues y
                spa     076              ; Versatz 0076
                040     x1               ; naechstes Dividendenbit 1
                spa     077              ; Versatz 0077
                000     f272             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     003              ; Versatz 0103
m_p1_103:       dw     07000            ; Maske der Bits 9 bis 11 (p1 * 01000)
                spa     006              ; Versatz 0106
f106:           215     cn               ; Zaehler schieben
                spa     007              ; Versatz 0107
                240     cn               ; Sprung
                spa     010              ; Versatz 0110
                040     d0               ; weiter, Bit 0
                spa     011              ; Versatz 0111
                000     dx               ; fertig
                spa     012              ; Versatz 0112
f112:           170     esp              ; ja: Ergebnis 0 (AC = 0)
                spa     013              ; Versatz 0113
                050     bw               ; b > 0: AC = |b|
                spa     014              ; Versatz 0114
                000     f465             ; Fuellsprung
                spa     015              ; Versatz 0115
m1n:            210     za               ; AC := 2 lo + Zc - 2^31
                spa     016              ; Versatz 0116
                040     m1o              ; negativ: kein Uebertrag
                spa     017              ; Versatz 0117
                000     f335             ; Fuellsprung
                spa     020              ; Versatz 0120
f120:           240     lo               ; P := Zc (hoechstes Bit des Multiplikators)
                spa     021              ; Versatz 0121
                000     f14              ; Fuellsprung
                spa     022              ; Versatz 0122
f122:           240     t                ; Sprung
                spa     023              ; Versatz 0123
                000     f301             ; Fuellsprung
                spa     031              ; Versatz 0131
f131:           211     c_cn_323         ; Zaehler
                spa     032              ; Versatz 0132
                240     cn               ; Sprung
                spa     033              ; Versatz 0133
                211     lo               ; y := 4 lo: die 31 Bits von lo ab Bit 32
                spa     034              ; Versatz 0134
                214     lo               ; (lo + lo) * 2
                spa     035              ; Versatz 0135
                240     lo               ; Sprung
                spa     036              ; Versatz 0136
                040     d1               ; erstes Dividendenbit 1
                spa     037              ; Versatz 0137
                000     d0               ; erstes Dividendenbit 0
                spa     041              ; Versatz 0141
f141:           240     r1               ; R1 := Ergebnis
                spa     042              ; Versatz 0142
                000     f552             ; Fuellsprung
                spa     044              ; Versatz 0144
f144:           170     eend             ; nein
                spa     045              ; Versatz 0145
                211     t                ; Sprung
                spa     046              ; Versatz 0146
                000     f141             ; Fuellsprung
                spa     047              ; Versatz 0147
f147:           240     cn               ; Sprung
                spa     050              ; Versatz 0150
                040     d0               ; weiter, Bit 0
                spa     051              ; Versatz 0151
                000     dx               ; fertig
                spa     052              ; Versatz 0152
c_eins_152:     dw     1                ; 1
                spa     054              ; Versatz 0154
n0:             210     dd               ; AC := 2 r
                spa     055              ; Versatz 0155
                000     f417             ; Fuellsprung
                spa     056              ; Versatz 0156
f156:           040     n0               ; negativ: Quotientenbit 0
                spa     057              ; Versatz 0157
                240     hi               ; r := 2 r - D
                spa     060              ; Versatz 0160
                215     lo               ; y := 2 y
                spa     061              ; Versatz 0161
                210     c_eins_253       ; + Quotientenbit 1
                spa     062              ; Versatz 0162
                000     f375             ; Fuellsprung
                spa     063              ; Versatz 0163
f163:           000     dx               ; fertig
                spa     065              ; Versatz 0165
sp:             211     r3               ; a >= 0: b
                spa     066              ; Versatz 0166
                050     pos              ; b >= 0: positiv
                spa     067              ; Versatz 0167
                000     neg              ; Sprung
                spa     071              ; Versatz 0171
f171:           000     dx               ; fertig
                spa     073              ; Versatz 0173
c_max_173:      dw     037777777777     ; 2^32 - 1
                spa     074              ; Versatz 0174
d0:             215     hi               ; Dividendenbit 0: AC := 2 r
                spa     075              ; Versatz 0175
                000     f354             ; Fuellsprung
                spa     077              ; Versatz 0177
c_null_177:     dw     0                ; 0 (214 c_null: AC := 2 AC)
                equ100  *                ; naechster 0100-Block
                spa     001              ; Versatz 0201
f201:           311     r1               ; a = 0?
                spa     002              ; Versatz 0202
                170     esp              ; ja: Ergebnis 0 (AC = 0)
                spa     003              ; Versatz 0203
                050     aw               ; a > 0: AC = |a|
                spa     004              ; Versatz 0204
                000     f441             ; Fuellsprung
                spa     007              ; Versatz 0207
f207:           215     cn               ; Zaehler schieben
                spa     010              ; Versatz 0210
                000     f147             ; Fuellsprung
                spa     012              ; Versatz 0212
c31_212:        dw     020000000000     ; 2^31
                spa     013              ; Versatz 0213
f213:           220     c_e1_305         ; AC := Adresse der Aufrufzelle (Folgeadresse - 1) im Adressfeld
                spa     014              ; Versatz 0214
                251     0                ; R-Lesebefehl: AC := Aufrufwort p1 * 2^30 + 754x * 01000 + 025
                spa     015              ; Versatz 0215
                616     z12              ; 12 mal links drehen (Nullspur): p1 auf die Bits 9 bis 11
                spa     016              ; Versatz 0216
                000     f411             ; Fuellsprung
                spa     017              ; Versatz 0217
f217:           215     hi               ; hi := 2 hi + 1
                spa     020              ; Versatz 0220
                210     c_eins_152       ; Sprung
                spa     021              ; Versatz 0221
                000     f222             ; Fuellsprung
                spa     022              ; Versatz 0222
f222:           240     hi               ; Sprung
                spa     023              ; Versatz 0223
                215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     024              ; Versatz 0224
                000     f363             ; Fuellsprung
                spa     031              ; Versatz 0231
x1:             215     cn               ; Zaehler schieben
                spa     032              ; Versatz 0232
                240     cn               ; Sprung
                spa     033              ; Versatz 0233
                040     d1               ; weiter, Bit 1
                spa     034              ; Versatz 0234
                000     f524             ; Fuellsprung
                spa     035              ; Versatz 0235
dx:             215     lo               ; Wort := 2 * Quotient
                spa     036              ; Versatz 0236
                000     f122             ; Fuellsprung
                spa     043              ; Versatz 0243
fl:             214     c_null_352       ; hoechstes Bit suchen: AC := 2 AC
                spa     044              ; Versatz 0244
                050     fl               ; noch nicht in Bit 32
                spa     045              ; Versatz 0245
                214     c_null_177       ; hoechstes Bit hinaus, naechstes nach Bit 32
                spa     046              ; Versatz 0246
                240     dsh              ; Sprung
                spa     047              ; Versatz 0247
                040     m1               ; Bit 1 (oder Endmarke)
                spa     050              ; Versatz 0250
                000     m0               ; Bit 0
                spa     053              ; Versatz 0253
c_eins_253:     dw     1                ; 1
                spa     054              ; Versatz 0254
n1:             210     dd               ; AC := 2 r + 1
                spa     055              ; Versatz 0255
                000     f434             ; Fuellsprung
                spa     057              ; Versatz 0257
d1:             215     hi               ; Dividendenbit 1: AC := 2 r
                spa     060              ; Versatz 0260
                220     ddm              ; 2 r + 1 - D
                spa     061              ; Versatz 0261
                040     n1               ; negativ: Quotientenbit 0
                spa     062              ; Versatz 0262
                000     f17              ; Fuellsprung
                spa     063              ; Versatz 0263
f263:           215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     064              ; Versatz 0264
                000     f306             ; Fuellsprung
                spa     065              ; Versatz 0265
f265:           211     r3               ; a < 0: b
                spa     066              ; Versatz 0266
                050     neg              ; b >= 0: negativ
                spa     067              ; Versatz 0267
                000     pos              ; Sprung
                spa     072              ; Versatz 0272
f272:           215     cn               ; Zaehler schieben
                spa     073              ; Versatz 0273
                000     f347             ; Fuellsprung
                spa     074              ; Versatz 0274
f274:           215     hi               ; hi := 2 hi + 2
                spa     075              ; Versatz 0275
                210     c_zwei_567       ; Sprung
                spa     076              ; Versatz 0276
                240     hi               ; Sprung
                spa     077              ; Versatz 0277
                000     f263             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     001              ; Versatz 0301
f301:           211     r1               ; a
                spa     002              ; Versatz 0302
                000     f445             ; Fuellsprung
                spa     003              ; Versatz 0303
f303:           240     ddm              ; ddm := D - 1
                spa     004              ; Versatz 0304
                000     f201             ; Fuellsprung
                spa     005              ; Versatz 0305
c_e1_305:       dw     01000            ; Adresseneinheit
                spa     006              ; Versatz 0306
f306:           240     dsh              ; Sprung
                spa     007              ; Versatz 0307
                040     m1               ; Bit 1 (oder Endmarke)
                spa     010              ; Versatz 0310
                000     m0               ; Bit 0
                spa     014              ; Versatz 0314
ma:             213     ub               ; AC := |b| / 2 = Zc
                spa     015              ; Versatz 0315
                240     za               ; Sprung
                spa     016              ; Versatz 0316
                240     lo               ; P := Zc (hoechstes Bit des Multiplikators)
                spa     017              ; Versatz 0317
                000     f367             ; Fuellsprung
                spa     020              ; Versatz 0320
f320:           240     lo               ; y := neues y
                spa     021              ; Versatz 0321
                040     x3               ; naechstes Dividendenbit 1
                spa     022              ; Versatz 0322
                000     f106             ; Fuellsprung
                spa     023              ; Versatz 0323
c_cn_323:       dw     037777777774     ; Zaehler: 31 Durchlaeufe der Division
                spa     031              ; Versatz 0331
x3:             215     cn               ; Zaehler schieben
                spa     032              ; Versatz 0332
                240     cn               ; Sprung
                spa     033              ; Versatz 0333
                040     d1               ; weiter, Bit 1
                spa     034              ; Versatz 0334
                000     f163             ; Fuellsprung
                spa     035              ; Versatz 0335
f335:           240     lo               ; lo := 2 lo + Zc - 2^31
                spa     036              ; Versatz 0336
                000     f217             ; Fuellsprung
                spa     040              ; Versatz 0340
f340:           240     za               ; Sprung
                spa     041              ; Versatz 0341
                000     f120             ; Fuellsprung
                spa     042              ; Versatz 0342
f342:           311     mod              ; mit Rueckspeicherung?
                spa     043              ; Versatz 0343
                000     f144             ; Fuellsprung
                spa     044              ; Versatz 0344
f344:           000     bw               ; Sprung
                spa     047              ; Versatz 0347
f347:           240     cn               ; Sprung
                spa     050              ; Versatz 0350
                040     d0               ; weiter, Bit 0
                spa     051              ; Versatz 0351
                000     dx               ; fertig
                spa     052              ; Versatz 0352
c_null_352:     dw     0                ; 0 (214 c_null: AC := 2 AC)
                spa     054              ; Versatz 0354
f354:           220     dd               ; 2 r - D
                spa     055              ; Versatz 0355
                000     f156             ; Fuellsprung
                spa     057              ; Versatz 0357
f357:           215     hi               ; hi := 2 hi
                spa     060              ; Versatz 0360
                240     hi               ; Sprung
                spa     061              ; Versatz 0361
                000     f45              ; Fuellsprung
                spa     062              ; Versatz 0362
c_eins_362:     dw     1                ; 1
                spa     063              ; Versatz 0363
f363:           240     dsh              ; Sprung
                spa     064              ; Versatz 0364
                040     m1               ; Bit 1 (oder Endmarke)
                spa     065              ; Versatz 0365
                000     m0               ; Bit 0
                spa     067              ; Versatz 0367
f367:           211     ua               ; Sprung
                spa     070              ; Versatz 0370
                210     c_eins_362       ; AC := |a| + 1 (Endmarke in Bit 0)
                spa     071              ; Versatz 0371
                000     fl               ; Sprung
                spa     073              ; Versatz 0373
f373:           000     esp              ; Sprung
                spa     075              ; Versatz 0375
f375:           240     lo               ; y := neues y
                spa     076              ; Versatz 0376
                040     x0               ; naechstes Dividendenbit 1
                spa     077              ; Versatz 0377
                000     f207             ; Fuellsprung
                equ100  *                ; naechster 0100-Block
                spa     002              ; Versatz 0402
f402:           050     ueber            ; Sprung
                spa     003              ; Versatz 0403
                311     ddm              ; p1 = 0 (D = 1)?
                spa     004              ; Versatz 0404
                170     dx               ; ja: Ergebnis ist lo, keine Division
                spa     005              ; Versatz 0405
                000     f131             ; Fuellsprung
                spa     006              ; Versatz 0406
f406:           240     dsh              ; Sprung
                spa     007              ; Versatz 0407
                040     m1               ; Bit 1 (oder Endmarke)
                spa     010              ; Versatz 0410
                000     m0               ; Bit 0
                spa     011              ; Versatz 0411
f411:           200     m_p1_103         ; p1 * 01000 ausblenden
                spa     012              ; Versatz 0412
                210     c_tab_444        ; + Adresse der Tabelle
                spa     013              ; Versatz 0413
                251     0                ; R-Lesebefehl: AC := D = 10^p1
                spa     014              ; Versatz 0414
                240     dd               ; dd := D
                spa     015              ; Versatz 0415
                220     c_eins_64        ; Sprung
                spa     016              ; Versatz 0416
                000     f303             ; Fuellsprung
                spa     017              ; Versatz 0417
f417:           240     hi               ; r := 2 r
                spa     020              ; Versatz 0420
                215     lo               ; y := 2 y (Quotientenbit 0)
                spa     021              ; Versatz 0421
                000     f75              ; Fuellsprung
                spa     022              ; Versatz 0422
esp:            240     t                ; t := Ergebnis
                spa     023              ; Versatz 0423
                000     f342             ; Fuellsprung
                spa     025              ; Versatz 0425
c_sent_425:     dw     040000000000     ; nur Bit 32: Endmarke im Schieberegister dsh
                spa     027              ; Versatz 0427
aw:             240     ua               ; ua := |a|
                spa     030              ; Versatz 0430
                000     f24              ; Fuellsprung
                spa     034              ; Versatz 0434
f434:           240     hi               ; r := 2 r + 1
                spa     035              ; Versatz 0435
                215     lo               ; y := 2 y (Quotientenbit 0)
                spa     036              ; Versatz 0436
                000     f320             ; Fuellsprung
                spa     041              ; Versatz 0441
f441:           221     r1               ; AC := -a = |a|
                spa     042              ; Versatz 0442
                000     f443             ; Fuellsprung
                spa     043              ; Versatz 0443
f443:           000     aw               ; Sprung
                spa     044              ; Versatz 0444
c_tab_444:      000     tab              ; Adresse der Tabelle 10^p1 im Adressfeld (wird verschoben)
                spa     045              ; Versatz 0445
f445:           050     sp               ; a >= 0
                spa     046              ; Versatz 0446
                000     f265             ; Fuellsprung
                spa     047              ; Versatz 0447
f447:           240     cn               ; Sprung
                spa     050              ; Versatz 0450
                040     d0               ; weiter, Bit 0
                spa     051              ; Versatz 0451
                000     dx               ; fertig
                spa     057              ; Versatz 0457
m0n:            210     c31_551          ; AC := 2 lo
                spa     060              ; Versatz 0460
                240     lo               ; lo := 2 lo
                spa     061              ; Versatz 0461
                215     hi               ; hi := 2 hi
                spa     062              ; Versatz 0462
                240     hi               ; Sprung
                spa     063              ; Versatz 0463
                215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     064              ; Versatz 0464
                000     f406             ; Fuellsprung
                spa     065              ; Versatz 0465
f465:           221     r3               ; AC := -b = |b|
                spa     066              ; Versatz 0466
                000     f344             ; Fuellsprung
                spa     070              ; Versatz 0470
f470:           240     lo               ; lo
                spa     071              ; Versatz 0471
                000     f515             ; Fuellsprung
                spa     073              ; Versatz 0473
m1:             330     c_sent_425       ; Endmarke? (Vergleich AC mit nur Bit 32, keine Operation)
                spa     074              ; Versatz 0474
                170     mfert            ; ja: Produkt fertig
                spa     075              ; Versatz 0475
                215     lo               ; Bit 1: P := 2 P + Zc; AC := 2 lo
                spa     076              ; Versatz 0476
                220     c31_70           ; 2 lo - 2^31
                spa     077              ; Versatz 0477
                040     m1n              ; negativ: kein Uebertrag aus 2 lo
                equ100  *                ; naechster 0100-Block
                spa     000              ; Versatz 0500
                210     za               ; 2 lo - 2^31 + Zc
                spa     001              ; Versatz 0501
                220     c31_10           ; 2 lo - 2^32 + Zc
                spa     002              ; Versatz 0502
                040     m1c              ; negativ: ein Uebertrag
                spa     003              ; Versatz 0503
                240     lo               ; zwei Uebertraege: lo := 2 lo + Zc - 2^32
                spa     004              ; Versatz 0504
                000     f274             ; Fuellsprung
                spa     006              ; Versatz 0506
f506:           240     dsh              ; Sprung
                spa     007              ; Versatz 0507
                040     m1               ; Bit 1 (oder Endmarke)
                spa     010              ; Versatz 0510
                000     f11              ; Fuellsprung
                spa     012              ; Versatz 0512
f512:           000     dx               ; fertig
                spa     014              ; Versatz 0514
c_eins_514:     dw     1                ; 1
                spa     015              ; Versatz 0515
f515:           215     hi               ; hi := 2 hi + 1
                spa     016              ; Versatz 0516
                210     c_eins_525       ; Sprung
                spa     017              ; Versatz 0517
                240     hi               ; Sprung
                spa     020              ; Versatz 0520
                215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     021              ; Versatz 0521
                000     f506             ; Fuellsprung
                spa     022              ; Versatz 0522
neg:            221     t                ; AC := -Wort
                spa     023              ; Versatz 0523
                000     f373             ; Fuellsprung
                spa     024              ; Versatz 0524
f524:           000     dx               ; fertig
                spa     025              ; Versatz 0525
c_eins_525:     dw     1                ; 1
                spa     030              ; Versatz 0530
mfert:          211     hi               ; Ueberlauf, wenn Hochteil >= D (dann P / D >= 2^31)
                spa     031              ; Versatz 0531
                220     dd               ; Sprung
                spa     032              ; Versatz 0532
                000     f402             ; Fuellsprung
                spa     033              ; Versatz 0533
beginn:         211     rs               ; Rueckkehrwort
                spa     034              ; Versatz 0534
                000     f213             ; Fuellsprung
                spa     035              ; Versatz 0535
f535:           240     lo               ; y := neues y
                spa     036              ; Versatz 0536
                040     x2               ; naechstes Dividendenbit 1
                spa     037              ; Versatz 0537
                000     f547             ; Fuellsprung
                spa     042              ; Versatz 0542
f542:           000     fl               ; Sprung
                spa     045              ; Versatz 0545
pos:            211     t                ; AC := Wort
                spa     046              ; Versatz 0546
                000     esp              ; Sprung
                spa     047              ; Versatz 0547
f547:           215     cn               ; Zaehler schieben
                spa     050              ; Versatz 0550
                000     f447             ; Fuellsprung
                spa     051              ; Versatz 0551
c31_551:        dw     020000000000     ; 2^31
                spa     052              ; Versatz 0552
f552:           000     eend             ; Sprung
                spa     054              ; Versatz 0554
bw:             240     ub               ; ub := |b|
                spa     055              ; Versatz 0555
                000     f52              ; Fuellsprung
                spa     056              ; Versatz 0556
f556:           240     lo               ; lo := 2 lo - 2^31
                spa     057              ; Versatz 0557
                215     hi               ; hi := 2 hi + 1
                spa     060              ; Versatz 0560
                210     c_eins_152       ; Sprung
                spa     061              ; Versatz 0561
                240     hi               ; Sprung
                spa     062              ; Versatz 0562
                215     dsh              ; naechstes Bit des Multiplikators nach Bit 32
                spa     063              ; Versatz 0563
                240     dsh              ; Sprung
                spa     064              ; Versatz 0564
                040     m1               ; Bit 1 (oder Endmarke)
                spa     065              ; Versatz 0565
                000     m0               ; Bit 0
                spa     067              ; Versatz 0567
c_zwei_567:     dw     2                ; 2
                spa     070              ; Versatz 0570
tab:            dw      000000000001     ; 10^0 = 1 (Teiler D)
                spa     071              ; Versatz 0571
                dw      000000000012     ; 10^1 = 10 (Teiler D)
                spa     072              ; Versatz 0572
                dw      000000000144     ; 10^2 = 100 (Teiler D)
                spa     073              ; Versatz 0573
                dw      000000001750     ; 10^3 = 1000 (Teiler D)
                spa     074              ; Versatz 0574
                dw      000000023420     ; 10^4 = 10000 (Teiler D)
                spa     075              ; Versatz 0575
                dw      000000303240     ; 10^5 = 100000 (Teiler D)
                spa     076              ; Versatz 0576
                dw      000003641100     ; 10^6 = 1000000 (Teiler D)
                spa     077              ; Versatz 0577
                dw      000046113200     ; 10^7 = 10000000 (Teiler D)
anf_d:
                211     za0             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb0             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e0              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef0
                211     r3               ; R3
                240     eg0
                211     za1             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb1             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e1              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef1
                211     r3               ; R3
                240     eg1
                211     za2             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb2             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e2              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef2
                211     r3               ; R3
                240     eg2
                211     za3             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb3             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e3              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef3
                211     r3               ; R3
                240     eg3
                211     za4             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb4             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e4              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef4
                211     r3               ; R3
                240     eg4
                211     za5             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb5             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e5              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef5
                211     r3               ; R3
                240     eg5
                211     za6             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb6             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7542 (einspr_o)
                240     e6              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef6
                211     r3               ; R3
                240     eg6
                211     za7             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb7             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e7              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef7
                211     r3               ; R3
                240     eg7
                211     za8             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb8             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e8              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef8
                211     r3               ; R3
                240     eg8
                211     za9             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb9             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e9              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef9
                211     r3               ; R3
                240     eg9
                211     za10             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb10             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e10              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef10
                211     r3               ; R3
                240     eg10
                211     za11             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb11             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e11              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef11
                211     r3               ; R3
                240     eg11
                211     za12             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb12             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e12              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef12
                211     r3               ; R3
                240     eg12
                211     za13             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb13             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e13              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef13
                211     r3               ; R3
                240     eg13
                211     za14             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb14             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e14              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef14
                211     r3               ; R3
                240     eg14
                211     za15             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb15             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e15              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef15
                211     r3               ; R3
                240     eg15
                211     za16             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb16             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e16              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef16
                211     r3               ; R3
                240     eg16
                211     za17             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb17             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e17              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef17
                211     r3               ; R3
                240     eg17
                211     za18             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb18             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e18              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef18
                211     r3               ; R3
                240     eg18
                211     za19             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb19             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e19              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef19
                211     r3               ; R3
                240     eg19
                211     za20             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb20             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e20              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef20
                211     r3               ; R3
                240     eg20
                211     za21             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb21             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e21              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef21
                211     r3               ; R3
                240     eg21
                211     za22             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb22             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e22              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef22
                211     r3               ; R3
                240     eg22
                211     za23             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb23             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e23              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef23
                211     r3               ; R3
                240     eg23
                211     za24             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb24             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e24              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef24
                211     r3               ; R3
                240     eg24
                211     za25             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb25             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e25              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef25
                211     r3               ; R3
                240     eg25
                211     za26             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb26             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e26              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef26
                211     r3               ; R3
                240     eg26
                211     za27             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb27             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e27              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef27
                211     r3               ; R3
                240     eg27
                211     za28             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb28             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e28              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef28
                211     r3               ; R3
                240     eg28
                211     za29             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb29             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e29              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef29
                211     r3               ; R3
                240     eg29
                211     za30             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb30             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e30              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef30
                211     r3               ; R3
                240     eg30
                211     za31             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb31             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e31              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef31
                211     r3               ; R3
                240     eg31
                211     za32             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb32             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e32              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef32
                211     r3               ; R3
                240     eg32
                211     za33             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb33             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e33              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef33
                211     r3               ; R3
                240     eg33
                211     za34             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb34             ; AC := b
                240     r3               ; R3 := b
                dw      020000001025   ; Aufrufwort p1=2, 7542 (einspr_o)
                240     e34              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef34
                211     r3               ; R3
                240     eg34
                211     za35             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb35             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e35              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef35
                211     r3               ; R3
                240     eg35
                211     za36             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb36             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e36              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef36
                211     r3               ; R3
                240     eg36
                211     za37             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb37             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e37              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef37
                211     r3               ; R3
                240     eg37
                211     za38             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb38             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e38              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef38
                211     r3               ; R3
                240     eg38
                211     za39             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb39             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e39              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef39
                211     r3               ; R3
                240     eg39
                211     za40             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb40             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7543 (einspr_m)
                240     e40              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef40
                211     r3               ; R3
                240     eg40
                211     za41             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb41             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e41              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef41
                211     r3               ; R3
                240     eg41
                211     za42             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb42             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7543 (einspr_m)
                240     e42              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef42
                211     r3               ; R3
                240     eg42
                211     za43             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb43             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e43              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef43
                211     r3               ; R3
                240     eg43
                211     za44             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb44             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e44              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef44
                211     r3               ; R3
                240     eg44
                211     za45             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb45             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e45              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef45
                211     r3               ; R3
                240     eg45
                211     za46             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb46             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7543 (einspr_m)
                240     e46              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef46
                211     r3               ; R3
                240     eg46
                211     za47             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb47             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e47              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef47
                211     r3               ; R3
                240     eg47
                211     za48             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb48             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7543 (einspr_m)
                240     e48              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef48
                211     r3               ; R3
                240     eg48
                211     za49             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb49             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7542 (einspr_o)
                240     e49              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef49
                211     r3               ; R3
                240     eg49
                211     za50             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb50             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e50              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef50
                211     r3               ; R3
                240     eg50
                211     za51             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb51             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e51              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef51
                211     r3               ; R3
                240     eg51
                211     za52             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb52             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e52              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef52
                211     r3               ; R3
                240     eg52
                211     za53             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb53             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e53              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef53
                211     r3               ; R3
                240     eg53
                211     za54             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb54             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e54              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef54
                211     r3               ; R3
                240     eg54
                211     za55             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb55             ; AC := b
                240     r3               ; R3 := b
                dw      01025   ; Aufrufwort p1=0, 7542 (einspr_o)
                240     e55              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef55
                211     r3               ; R3
                240     eg55
                211     za56             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb56             ; AC := b
                240     r3               ; R3 := b
                dw      040000001025   ; Aufrufwort p1=4, 7542 (einspr_o)
                240     e56              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef56
                211     r3               ; R3
                240     eg56
                211     za57             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb57             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7542 (einspr_o)
                240     e57              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef57
                211     r3               ; R3
                240     eg57
                211     za58             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb58             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7543 (einspr_m)
                240     e58              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef58
                211     r3               ; R3
                240     eg58
                211     za59             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb59             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7542 (einspr_o)
                240     e59              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef59
                211     r3               ; R3
                240     eg59
                211     za60             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb60             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e60              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef60
                211     r3               ; R3
                240     eg60
                211     za61             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb61             ; AC := b
                240     r3               ; R3 := b
                dw      050000001025   ; Aufrufwort p1=5, 7542 (einspr_o)
                240     e61              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef61
                211     r3               ; R3
                240     eg61
                211     za62             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb62             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7543 (einspr_m)
                240     e62              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef62
                211     r3               ; R3
                240     eg62
                211     za63             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb63             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7543 (einspr_m)
                240     e63              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef63
                211     r3               ; R3
                240     eg63
                211     za64             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb64             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7543 (einspr_m)
                240     e64              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef64
                211     r3               ; R3
                240     eg64
                211     za65             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb65             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7543 (einspr_m)
                240     e65              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef65
                211     r3               ; R3
                240     eg65
                211     za66             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb66             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7543 (einspr_m)
                240     e66              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef66
                211     r3               ; R3
                240     eg66
                211     za67             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb67             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7543 (einspr_m)
                240     e67              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef67
                211     r3               ; R3
                240     eg67
                211     za68             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb68             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7542 (einspr_o)
                240     e68              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef68
                211     r3               ; R3
                240     eg68
                211     za69             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb69             ; AC := b
                240     r3               ; R3 := b
                dw      070000001025   ; Aufrufwort p1=7, 7542 (einspr_o)
                240     e69              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef69
                211     r3               ; R3
                240     eg69
                211     za70             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb70             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7542 (einspr_o)
                240     e70              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef70
                211     r3               ; R3
                240     eg70
                211     za71             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb71             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7543 (einspr_m)
                240     e71              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef71
                211     r3               ; R3
                240     eg71
                211     za72             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb72             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7543 (einspr_m)
                240     e72              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef72
                211     r3               ; R3
                240     eg72
                211     za73             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb73             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7543 (einspr_m)
                240     e73              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef73
                211     r3               ; R3
                240     eg73
                211     za74             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb74             ; AC := b
                240     r3               ; R3 := b
                dw      040000004025   ; Aufrufwort p1=4, 7543 (einspr_m)
                240     e74              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef74
                211     r3               ; R3
                240     eg74
                211     za75             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb75             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7542 (einspr_o)
                240     e75              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef75
                211     r3               ; R3
                240     eg75
                211     za76             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb76             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e76              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef76
                211     r3               ; R3
                240     eg76
                211     za77             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb77             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7542 (einspr_o)
                240     e77              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef77
                211     r3               ; R3
                240     eg77
                211     za78             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb78             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7543 (einspr_m)
                240     e78              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef78
                211     r3               ; R3
                240     eg78
                211     za79             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb79             ; AC := b
                240     r3               ; R3 := b
                dw      010000001025   ; Aufrufwort p1=1, 7542 (einspr_o)
                240     e79              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef79
                211     r3               ; R3
                240     eg79
                211     za80             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb80             ; AC := b
                240     r3               ; R3 := b
                dw      030000001025   ; Aufrufwort p1=3, 7542 (einspr_o)
                240     e80              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef80
                211     r3               ; R3
                240     eg80
                211     za81             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb81             ; AC := b
                240     r3               ; R3 := b
                dw      04025   ; Aufrufwort p1=0, 7543 (einspr_m)
                240     e81              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef81
                211     r3               ; R3
                240     eg81
                211     za82             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb82             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7543 (einspr_m)
                240     e82              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef82
                211     r3               ; R3
                240     eg82
                211     za83             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb83             ; AC := b
                240     r3               ; R3 := b
                dw      050000004025   ; Aufrufwort p1=5, 7543 (einspr_m)
                240     e83              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef83
                211     r3               ; R3
                240     eg83
                211     za84             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb84             ; AC := b
                240     r3               ; R3 := b
                dw      060000004025   ; Aufrufwort p1=6, 7543 (einspr_m)
                240     e84              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef84
                211     r3               ; R3
                240     eg84
                211     za85             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb85             ; AC := b
                240     r3               ; R3 := b
                dw      010000004025   ; Aufrufwort p1=1, 7543 (einspr_m)
                240     e85              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef85
                211     r3               ; R3
                240     eg85
                211     za86             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb86             ; AC := b
                240     r3               ; R3 := b
                dw      030000004025   ; Aufrufwort p1=3, 7543 (einspr_m)
                240     e86              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef86
                211     r3               ; R3
                240     eg86
                211     za87             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb87             ; AC := b
                240     r3               ; R3 := b
                dw      070000004025   ; Aufrufwort p1=7, 7543 (einspr_m)
                240     e87              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef87
                211     r3               ; R3
                240     eg87
                211     za88             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb88             ; AC := b
                240     r3               ; R3 := b
                dw      020000004025   ; Aufrufwort p1=2, 7543 (einspr_m)
                240     e88              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef88
                211     r3               ; R3
                240     eg88
                211     za89             ; AC := a (Wort = 2 * Z)
                240     r1               ; R1 := a
                211     zb89             ; AC := b
                240     r3               ; R3 := b
                dw      060000001025   ; Aufrufwort p1=6, 7542 (einspr_o)
                240     e89              ; Ergebnis (AC) ablegen
                211     r1               ; R1
                240     ef89
                211     r3               ; R3
                240     eg89
                020     0                ; Stopp
za0:            dw      06   ; a = 3
zb0:            dw      010   ; b = 4
e0:             abs     03000
ef0:            abs     03001
eg0:            abs     03002
za1:            dw      077777777772   ; a = -3
zb1:            dw      010   ; b = 4
e1:             abs     03003
ef1:            abs     03004
eg1:            abs     03005
za2:            dw      077777777772   ; a = -3
zb2:            dw      077777777770   ; b = -4
e2:             abs     03006
ef2:            abs     03007
eg2:            abs     03010
za3:            dw      06   ; a = 3
zb3:            dw      077777777770   ; b = -4
e3:             abs     03011
ef3:            abs     03012
eg3:            abs     03013
za4:            dw      00   ; a = 0
zb4:            dw      012   ; b = 5
e4:             abs     03014
ef4:            abs     03015
eg4:            abs     03016
za5:            dw      012   ; a = 5
zb5:            dw      00   ; b = 0
e5:             abs     03017
ef5:            abs     03020
eg5:            abs     03021
za6:            dw      00   ; a = 0
zb6:            dw      00   ; b = 0
e6:             abs     03022
ef6:            abs     03023
eg6:            abs     03024
za7:            dw      00   ; a = 0
zb7:            dw      037777777776   ; b = 2147483647
e7:             abs     03025
ef7:            abs     03026
eg7:            abs     03027
za8:            dw      037777777776   ; a = 2147483647
zb8:            dw      00   ; b = 0
e8:             abs     03030
ef8:            abs     03031
eg8:            abs     03032
za9:            dw      062   ; a = 25
zb9:            dw      010   ; b = 4
e9:             abs     03033
ef9:            abs     03034
eg9:            abs     03035
za10:            dw      016   ; a = 7
zb10:            dw      06   ; b = 3
e10:             abs     03036
ef10:            abs     03037
eg10:            abs     03040
za11:            dw      077777777762   ; a = -7
zb11:            dw      06   ; b = 3
e11:             abs     03041
ef11:            abs     03042
eg11:            abs     03043
za12:            dw      016   ; a = 7
zb12:            dw      077777777772   ; b = -3
e12:             abs     03044
ef12:            abs     03045
eg12:            abs     03046
za13:            dw      077777777762   ; a = -7
zb13:            dw      077777777772   ; b = -3
e13:             abs     03047
ef13:            abs     03050
eg13:            abs     03051
za14:            dw      03720   ; a = 1000
zb14:            dw      03720   ; b = 1000
e14:             abs     03052
ef14:            abs     03053
eg14:            abs     03054
za15:            dw      0606500   ; a = 100000
zb15:            dw      0606500   ; b = 100000
e15:             abs     03055
ef15:            abs     03056
eg15:            abs     03057
za16:            dw      037777777776   ; a = 2147483647
zb16:            dw      02   ; b = 1
e16:             abs     03060
ef16:            abs     03061
eg16:            abs     03062
za17:            dw      037777777776   ; a = 2147483647
zb17:            dw      02   ; b = 1
e17:             abs     03063
ef17:            abs     03064
eg17:            abs     03065
za18:            dw      040000000002   ; a = -2147483647
zb18:            dw      02   ; b = 1
e18:             abs     03066
ef18:            abs     03067
eg18:            abs     03070
za19:            dw      02   ; a = 1
zb19:            dw      040000000002   ; b = -2147483647
e19:             abs     03071
ef19:            abs     03072
eg19:            abs     03073
za20:            dw      0265010   ; a = 46340
zb20:            dw      0265010   ; b = 46340
e20:             abs     03074
ef20:            abs     03075
eg20:            abs     03076
za21:            dw      0200000   ; a = 32768
zb21:            dw      0200000   ; b = 32768
e21:             abs     03077
ef21:            abs     03100
eg21:            abs     03101
za22:            dw      017777777776   ; a = 1073741823
zb22:            dw      04   ; b = 2
e22:             abs     03102
ef22:            abs     03103
eg22:            abs     03104
za23:            dw      012525252524   ; a = 715827882
zb23:            dw      06   ; b = 3
e23:             abs     03105
ef23:            abs     03106
eg23:            abs     03107
za24:            dw      037777777776   ; a = 2147483647
zb24:            dw      024   ; b = 10
e24:             abs     03110
ef24:            abs     03111
eg24:            abs     03112
za25:            dw      037777777776   ; a = 2147483647
zb25:            dw      0310   ; b = 100
e25:             abs     03113
ef25:            abs     03114
eg25:            abs     03115
za26:            dw      040000000002   ; a = -2147483647
zb26:            dw      0310   ; b = 100
e26:             abs     03116
ef26:            abs     03117
eg26:            abs     03120
za27:            dw      077777777776   ; a = -1
zb27:            dw      02   ; b = 1
e27:             abs     03121
ef27:            abs     03122
eg27:            abs     03123
za28:            dw      02   ; a = 1
zb28:            dw      02   ; b = 1
e28:             abs     03124
ef28:            abs     03125
eg28:            abs     03126
za29:            dw      022   ; a = 9
zb29:            dw      02   ; b = 1
e29:             abs     03127
ef29:            abs     03130
eg29:            abs     03131
za30:            dw      024   ; a = 10
zb30:            dw      02   ; b = 1
e30:             abs     03132
ef30:            abs     03133
eg30:            abs     03134
za31:            dw      0306   ; a = 99
zb31:            dw      02   ; b = 1
e31:             abs     03135
ef31:            abs     03136
eg31:            abs     03137
za32:            dw      0310   ; a = 100
zb32:            dw      02   ; b = 1
e32:             abs     03140
ef32:            abs     03141
eg32:            abs     03142
za33:            dw      035632624000   ; a = 2000000000
zb33:            dw      07502200   ; b = 1000000
e33:             abs     03143
ef33:            abs     03144
eg33:            abs     03145
za34:            dw      01655715052   ; a = 123456789
zb34:            dw      0310   ; b = 100
e34:             abs     03146
ef34:            abs     03147
eg34:            abs     03150
za35:            dw      06   ; a = 3
zb35:            dw      010   ; b = 4
e35:             abs     03151
ef35:            abs     03152
eg35:            abs     03153
za36:            dw      077777777772   ; a = -3
zb36:            dw      010   ; b = 4
e36:             abs     03154
ef36:            abs     03155
eg36:            abs     03156
za37:            dw      062   ; a = 25
zb37:            dw      010   ; b = 4
e37:             abs     03157
ef37:            abs     03160
eg37:            abs     03161
za38:            dw      077777777762   ; a = -7
zb38:            dw      06   ; b = 3
e38:             abs     03162
ef38:            abs     03163
eg38:            abs     03164
za39:            dw      00   ; a = 0
zb39:            dw      012   ; b = 5
e39:             abs     03165
ef39:            abs     03166
eg39:            abs     03167
za40:            dw      012   ; a = 5
zb40:            dw      00   ; b = 0
e40:             abs     03170
ef40:            abs     03171
eg40:            abs     03172
za41:            dw      037777777776   ; a = 2147483647
zb41:            dw      024   ; b = 10
e41:             abs     03173
ef41:            abs     03174
eg41:            abs     03175
za42:            dw      040000000002   ; a = -2147483647
zb42:            dw      0310   ; b = 100
e42:             abs     03176
ef42:            abs     03177
eg42:            abs     03200
za43:            dw      0606500   ; a = 100000
zb43:            dw      0606500   ; b = 100000
e43:             abs     03201
ef43:            abs     03202
eg43:            abs     03203
za44:            dw      077777777022   ; a = -247
zb44:            dw      01020   ; b = 264
e44:             abs     03204
ef44:            abs     03205
eg44:            abs     03206
za45:            dw      077777777732   ; a = -19
zb45:            dw      077777170030   ; b = -100340
e45:             abs     03207
ef45:            abs     03210
eg45:            abs     03211
za46:            dw      077777040064   ; a = -122854
zb46:            dw      015156   ; b = 3383
e46:             abs     03212
ef46:            abs     03213
eg46:            abs     03214
za47:            dw      0331256   ; a = 55639
zb47:            dw      077777655052   ; b = -21227
e47:             abs     03215
ef47:            abs     03216
eg47:            abs     03217
za48:            dw      077707136100   ; a = -7447008
zb48:            dw      077777777720   ; b = -24
e48:             abs     03220
ef48:            abs     03221
eg48:            abs     03222
za49:            dw      02   ; a = 1
zb49:            dw      0115624716   ; b = 10196199
e49:             abs     03223
ef49:            abs     03224
eg49:            abs     03225
za50:            dw      077777777772   ; a = -3
zb50:            dw      016   ; b = 7
e50:             abs     03226
ef50:            abs     03227
eg50:            abs     03230
za51:            dw      077637562256   ; a = -12619177
zb51:            dw      0352   ; b = 117
e51:             abs     03231
ef51:            abs     03232
eg51:            abs     03233
za52:            dw      073463540540   ; a = -295214928
zb52:            dw      061150   ; b = 12596
e52:             abs     03234
ef52:            abs     03235
eg52:            abs     03236
za53:            dw      077755675030   ; a = -2376436
zb53:            dw      016372   ; b = 3709
e53:             abs     03237
ef53:            abs     03240
eg53:            abs     03241
za54:            dw      077777777646   ; a = -45
zb54:            dw      013072   ; b = 2845
e54:             abs     03242
ef54:            abs     03243
eg54:            abs     03244
za55:            dw      077777760224   ; a = -4022
zb55:            dw      066   ; b = 27
e55:             abs     03245
ef55:            abs     03246
eg55:            abs     03247
za56:            dw      077777537620   ; a = -41016
zb56:            dw      0262743232   ; b = 23454541
e56:             abs     03250
ef56:            abs     03251
eg56:            abs     03252
za57:            dw      077777776156   ; a = -457
zb57:            dw      077772210576   ; b = -751425
e57:             abs     03253
ef57:            abs     03254
eg57:            abs     03255
za58:            dw      077777777776   ; a = -1
zb58:            dw      077777771274   ; b = -1698
e58:             abs     03256
ef58:            abs     03257
eg58:            abs     03260
za59:            dw      021702   ; a = 4577
zb59:            dw      0710   ; b = 228
e59:             abs     03261
ef59:            abs     03262
eg59:            abs     03263
za60:            dw      077777727152   ; a = -10443
zb60:            dw      077777777776   ; b = -1
e60:             abs     03264
ef60:            abs     03265
eg60:            abs     03266
za61:            dw      077777777734   ; a = -18
zb61:            dw      016   ; b = 7
e61:             abs     03267
ef61:            abs     03270
eg61:            abs     03271
za62:            dw      077777777474   ; a = -98
zb62:            dw      06522253752   ; b = 446999541
e62:             abs     03272
ef62:            abs     03273
eg62:            abs     03274
za63:            dw      02712   ; a = 741
zb63:            dw      03006   ; b = 771
e63:             abs     03275
ef63:            abs     03276
eg63:            abs     03277
za64:            dw      077757602740   ; a = -2129168
zb64:            dw      0261166   ; b = 45371
e64:             abs     03300
ef64:            abs     03301
eg64:            abs     03302
za65:            dw      01052   ; a = 277
zb65:            dw      070512462   ; b = 7424665
e65:             abs     03303
ef65:            abs     03304
eg65:            abs     03305
za66:            dw      01154465436   ; a = 81343887
zb66:            dw      077777776222   ; b = -439
e66:             abs     03306
ef66:            abs     03307
eg66:            abs     03310
za67:            dw      011734   ; a = 2542
zb67:            dw      077777761730   ; b = -3604
e67:             abs     03311
ef67:            abs     03312
eg67:            abs     03313
za68:            dw      077777700570   ; a = -16196
zb68:            dw      077710212434   ; b = -7304562
e68:             abs     03314
ef68:            abs     03315
eg68:            abs     03316
za69:            dw      077777777756   ; a = -9
zb69:            dw      077777743060   ; b = -7400
e69:             abs     03317
ef69:            abs     03320
eg69:            abs     03321
za70:            dw      077777415560   ; a = -62024
zb70:            dw      077777611064   ; b = -30438
e70:             abs     03322
ef70:            abs     03323
eg70:            abs     03324
za71:            dw      0375202   ; a = 64833
zb71:            dw      077770672114   ; b = -935386
e71:             abs     03325
ef71:            abs     03326
eg71:            abs     03327
za72:            dw      061346023120   ; a = -976481496
zb72:            dw      0214   ; b = 70
e72:             abs     03330
ef72:            abs     03331
eg72:            abs     03332
za73:            dw      077777777742   ; a = -15
zb73:            dw      03502   ; b = 929
e73:             abs     03333
ef73:            abs     03334
eg73:            abs     03335
za74:            dw      017476   ; a = 3999
zb74:            dw      077777775576   ; b = -577
e74:             abs     03336
ef74:            abs     03337
eg74:            abs     03340
za75:            dw      077777560562   ; a = -36679
zb75:            dw      04   ; b = 2
e75:             abs     03341
ef75:            abs     03342
eg75:            abs     03343
za76:            dw      077777762724   ; a = -3350
zb76:            dw      077777777772   ; b = -3
e76:             abs     03344
ef76:            abs     03345
eg76:            abs     03346
za77:            dw      077777764522   ; a = -2903
zb77:            dw      077777330220   ; b = -75704
e77:             abs     03347
ef77:            abs     03350
eg77:            abs     03351
za78:            dw      073756314676   ; a = -270742305
zb78:            dw      077777777762   ; b = -7
e78:             abs     03352
ef78:            abs     03353
eg78:            abs     03354
za79:            dw      023130   ; a = 4908
zb79:            dw      07614   ; b = 1990
e79:             abs     03355
ef79:            abs     03356
eg79:            abs     03357
za80:            dw      022202   ; a = 4673
zb80:            dw      077771071072   ; b = -902883
e80:             abs     03360
ef80:            abs     03361
eg80:            abs     03362
za81:            dw      074   ; a = 30
zb81:            dw      077706723736   ; b = -7482385
e81:             abs     03363
ef81:            abs     03364
eg81:            abs     03365
za82:            dw      05064   ; a = 1306
zb82:            dw      02   ; b = 1
e82:             abs     03366
ef82:            abs     03367
eg82:            abs     03370
za83:            dw      0171620214   ; a = 15962182
zb83:            dw      035742624   ; b = 3924682
e83:             abs     03371
ef83:            abs     03372
eg83:            abs     03373
za84:            dw      063756   ; a = 13303
zb84:            dw      077777777476   ; b = -97
e84:             abs     03374
ef84:            abs     03375
eg84:            abs     03376
za85:            dw      066   ; a = 27
zb85:            dw      04541564   ; b = 614842
e85:             abs     03377
ef85:            abs     03400
eg85:            abs     03401
za86:            dw      077777777102   ; a = -223
zb86:            dw      077777777120   ; b = -216
e86:             abs     03402
ef86:            abs     03403
eg86:            abs     03404
za87:            dw      077777777572   ; a = -67
zb87:            dw      077777721042   ; b = -12015
e87:             abs     03405
ef87:            abs     03406
eg87:            abs     03407
za88:            dw      077777611440   ; a = -30320
zb88:            dw      077777777734   ; b = -18
e88:             abs     03410
ef88:            abs     03411
eg88:            abs     03412
za89:            dw      0125664   ; a = 21978
zb89:            dw      077777777724   ; b = -22
e89:             abs     03413
ef89:            abs     03414
eg89:            abs     03415
ende:           end

;#PRUEFE-START
; US=1
; 3000: 00000000030   # Fall 0 AC: 3 * 4 * 10^-0 = 12
; 3001: 00000000006   # Fall 0 R1
; 3002: 00000000010   # Fall 0 R3
; 3003: 77777777750   # Fall 1 AC: -3 * 4 * 10^-0 = -12
; 3004: 77777777772   # Fall 1 R1
; 3005: 00000000010   # Fall 1 R3
; 3006: 00000000030   # Fall 2 AC: -3 * -4 * 10^-0 = 12
; 3007: 77777777772   # Fall 2 R1
; 3010: 77777777770   # Fall 2 R3
; 3011: 77777777750   # Fall 3 AC: 3 * -4 * 10^-0 = -12
; 3012: 00000000006   # Fall 3 R1
; 3013: 77777777770   # Fall 3 R3
; 3014: 00000000000   # Fall 4 AC: 0 * 5 * 10^-0 = 0
; 3015: 00000000000   # Fall 4 R1
; 3016: 00000000012   # Fall 4 R3
; 3017: 00000000000   # Fall 5 AC: 5 * 0 * 10^-0 = 0
; 3020: 00000000012   # Fall 5 R1
; 3021: 00000000000   # Fall 5 R3
; 3022: 00000000000   # Fall 6 AC: 0 * 0 * 10^-3 = 0
; 3023: 00000000000   # Fall 6 R1
; 3024: 00000000000   # Fall 6 R3
; 3025: 00000000000   # Fall 7 AC: 0 * 2147483647 * 10^-7 = 0
; 3026: 00000000000   # Fall 7 R1
; 3027: 37777777776   # Fall 7 R3
; 3030: 00000000000   # Fall 8 AC: 2147483647 * 0 * 10^-7 = 0
; 3031: 37777777776   # Fall 8 R1
; 3032: 00000000000   # Fall 8 R3
; 3033: 00000000024   # Fall 9 AC: 25 * 4 * 10^-1 = 10
; 3034: 00000000062   # Fall 9 R1
; 3035: 00000000010   # Fall 9 R3
; 3036: 00000000004   # Fall 10 AC: 7 * 3 * 10^-1 = 2
; 3037: 00000000016   # Fall 10 R1
; 3040: 00000000006   # Fall 10 R3
; 3041: 77777777774   # Fall 11 AC: -7 * 3 * 10^-1 = -2
; 3042: 77777777762   # Fall 11 R1
; 3043: 00000000006   # Fall 11 R3
; 3044: 77777777774   # Fall 12 AC: 7 * -3 * 10^-1 = -2
; 3045: 00000000016   # Fall 12 R1
; 3046: 77777777772   # Fall 12 R3
; 3047: 00000000004   # Fall 13 AC: -7 * -3 * 10^-1 = 2
; 3050: 77777777762   # Fall 13 R1
; 3051: 77777777772   # Fall 13 R3
; 3052: 00000047040   # Fall 14 AC: 1000 * 1000 * 10^-2 = 10000
; 3053: 00000003720   # Fall 14 R1
; 3054: 00000003720   # Fall 14 R3
; 3055: 00000003720   # Fall 15 AC: 100000 * 100000 * 10^-7 = 1000
; 3056: 00000606500   # Fall 15 R1
; 3057: 00000606500   # Fall 15 R3
; 3060: 00000000654   # Fall 16 AC: 2147483647 * 1 * 10^-7 = 214
; 3061: 37777777776   # Fall 16 R1
; 3062: 00000000002   # Fall 16 R3
; 3063: 37777777776   # Fall 17 AC: 2147483647 * 1 * 10^-0 = 2147483647
; 3064: 37777777776   # Fall 17 R1
; 3065: 00000000002   # Fall 17 R3
; 3066: 40000000002   # Fall 18 AC: -2147483647 * 1 * 10^-0 = -2147483647
; 3067: 40000000002   # Fall 18 R1
; 3070: 00000000002   # Fall 18 R3
; 3071: 40000000002   # Fall 19 AC: 1 * -2147483647 * 10^-0 = -2147483647
; 3072: 00000000002   # Fall 19 R1
; 3073: 40000000002   # Fall 19 R3
; 3074: 37777250040   # Fall 20 AC: 46340 * 46340 * 10^-0 = 2147395600
; 3075: 00000265010   # Fall 20 R1
; 3076: 00000265010   # Fall 20 R3
; 3077: 20000000000   # Fall 21 AC: 32768 * 32768 * 10^-0 = 1073741824
; 3100: 00000200000   # Fall 21 R1
; 3101: 00000200000   # Fall 21 R3
; 3102: 37777777774   # Fall 22 AC: 1073741823 * 2 * 10^-0 = 2147483646
; 3103: 17777777776   # Fall 22 R1
; 3104: 00000000004   # Fall 22 R3
; 3105: 37777777774   # Fall 23 AC: 715827882 * 3 * 10^-0 = 2147483646
; 3106: 12525252524   # Fall 23 R1
; 3107: 00000000006   # Fall 23 R3
; 3110: 37777777776   # Fall 24 AC: 2147483647 * 10 * 10^-1 = 2147483647
; 3111: 37777777776   # Fall 24 R1
; 3112: 00000000024   # Fall 24 R3
; 3113: 37777777776   # Fall 25 AC: 2147483647 * 100 * 10^-2 = 2147483647
; 3114: 37777777776   # Fall 25 R1
; 3115: 00000000310   # Fall 25 R3
; 3116: 40000000002   # Fall 26 AC: -2147483647 * 100 * 10^-2 = -2147483647
; 3117: 40000000002   # Fall 26 R1
; 3120: 00000000310   # Fall 26 R3
; 3121: 00000000000   # Fall 27 AC: -1 * 1 * 10^-1 = 0
; 3122: 77777777776   # Fall 27 R1
; 3123: 00000000002   # Fall 27 R3
; 3124: 00000000000   # Fall 28 AC: 1 * 1 * 10^-7 = 0
; 3125: 00000000002   # Fall 28 R1
; 3126: 00000000002   # Fall 28 R3
; 3127: 00000000000   # Fall 29 AC: 9 * 1 * 10^-1 = 0
; 3130: 00000000022   # Fall 29 R1
; 3131: 00000000002   # Fall 29 R3
; 3132: 00000000002   # Fall 30 AC: 10 * 1 * 10^-1 = 1
; 3133: 00000000024   # Fall 30 R1
; 3134: 00000000002   # Fall 30 R3
; 3135: 00000000000   # Fall 31 AC: 99 * 1 * 10^-2 = 0
; 3136: 00000000306   # Fall 31 R1
; 3137: 00000000002   # Fall 31 R3
; 3140: 00000000002   # Fall 32 AC: 100 * 1 * 10^-2 = 1
; 3141: 00000000310   # Fall 32 R1
; 3142: 00000000002   # Fall 32 R3
; 3143: 02765702000   # Fall 33 AC: 2000000000 * 1000000 * 10^-7 = 200000000
; 3144: 35632624000   # Fall 33 R1
; 3145: 00007502200   # Fall 33 R3
; 3146: 01655715052   # Fall 34 AC: 123456789 * 100 * 10^-2 = 123456789
; 3147: 01655715052   # Fall 34 R1
; 3150: 00000000310   # Fall 34 R3
; 3151: 00000000030   # Fall 35 AC: 3 * 4 * 10^-0 = 12
; 3152: 00000000030   # Fall 35 R1
; 3153: 00000000010   # Fall 35 R3
; 3154: 77777777750   # Fall 36 AC: -3 * 4 * 10^-0 = -12
; 3155: 77777777750   # Fall 36 R1
; 3156: 00000000010   # Fall 36 R3
; 3157: 00000000024   # Fall 37 AC: 25 * 4 * 10^-1 = 10
; 3160: 00000000024   # Fall 37 R1
; 3161: 00000000010   # Fall 37 R3
; 3162: 77777777774   # Fall 38 AC: -7 * 3 * 10^-1 = -2
; 3163: 77777777774   # Fall 38 R1
; 3164: 00000000006   # Fall 38 R3
; 3165: 00000000000   # Fall 39 AC: 0 * 5 * 10^-0 = 0
; 3166: 00000000000   # Fall 39 R1
; 3167: 00000000012   # Fall 39 R3
; 3170: 00000000000   # Fall 40 AC: 5 * 0 * 10^-2 = 0
; 3171: 00000000000   # Fall 40 R1
; 3172: 00000000000   # Fall 40 R3
; 3173: 37777777776   # Fall 41 AC: 2147483647 * 10 * 10^-1 = 2147483647
; 3174: 37777777776   # Fall 41 R1
; 3175: 00000000024   # Fall 41 R3
; 3176: 40000000002   # Fall 42 AC: -2147483647 * 100 * 10^-2 = -2147483647
; 3177: 40000000002   # Fall 42 R1
; 3200: 00000000310   # Fall 42 R3
; 3201: 00000003720   # Fall 43 AC: 100000 * 100000 * 10^-7 = 1000
; 3202: 00000003720   # Fall 43 R1
; 3203: 00000606500   # Fall 43 R3
; 3204: 77777401220   # Fall 44 AC: -247 * 264 * 10^-0 = -65208
; 3205: 77777401220   # Fall 44 R1
; 3206: 00000001020   # Fall 44 R3
; 3207: 00016427070   # Fall 45 AC: -19 * -100340 * 10^-0 = 1906460
; 3210: 00016427070   # Fall 45 R1
; 3211: 77777170030   # Fall 45 R3
; 3212: 77777535516   # Fall 46 AC: -122854 * 3383 * 10^-4 = -41561
; 3213: 77777535516   # Fall 46 R1
; 3214: 00000015156   # Fall 46 R3
; 3215: 56315237106   # Fall 47 AC: 55639 * -21227 * 10^-0 = -1181049053
; 3216: 56315237106   # Fall 47 R1
; 3217: 77777655052   # Fall 47 R3
; 3220: 00001272120   # Fall 48 AC: -7447008 * -24 * 10^-3 = 178728
; 3221: 00001272120   # Fall 48 R1
; 3222: 77777777720   # Fall 48 R3
; 3223: 00000047650   # Fall 49 AC: 1 * 10196199 * 10^-3 = 10196
; 3224: 00000000002   # Fall 49 R1
; 3225: 00115624716   # Fall 49 R3
; 3226: 00000000000   # Fall 50 AC: -3 * 7 * 10^-7 = 0
; 3227: 00000000000   # Fall 50 R1
; 3230: 00000000016   # Fall 50 R3
; 3231: 77777777332   # Fall 51 AC: -12619177 * 117 * 10^-7 = -147
; 3232: 77777777332   # Fall 51 R1
; 3233: 00000000352   # Fall 51 R3
; 3234: 77775123350   # Fall 52 AC: -295214928 * 12596 * 10^-7 = -371852
; 3235: 77775123350   # Fall 52 R1
; 3236: 00000061150   # Fall 52 R3
; 3237: 77777774436   # Fall 53 AC: -2376436 * 3709 * 10^-7 = -881
; 3240: 77777774436   # Fall 53 R1
; 3241: 00000016372   # Fall 53 R3
; 3242: 77777715774   # Fall 54 AC: -45 * 2845 * 10^-1 = -12802
; 3243: 77777715774   # Fall 54 R1
; 3244: 00000013072   # Fall 54 R3
; 3245: 77777127634   # Fall 55 AC: -4022 * 27 * 10^-0 = -108594
; 3246: 77777760224   # Fall 55 R1
; 3247: 00000000066   # Fall 55 R3
; 3250: 76442026216   # Fall 56 AC: -41016 * 23454541 * 10^-4 = -96201145
; 3251: 77777537620   # Fall 56 R1
; 3252: 00262743232   # Fall 56 R3
; 3253: 00000001256   # Fall 57 AC: -457 * -751425 * 10^-6 = 343
; 3254: 77777776156   # Fall 57 R1
; 3255: 77772210576   # Fall 57 R3
; 3256: 00000000000   # Fall 58 AC: -1 * -1698 * 10^-5 = 0
; 3257: 00000000000   # Fall 58 R1
; 3260: 77777771274   # Fall 58 R3
; 3261: 00000000024   # Fall 59 AC: 4577 * 228 * 10^-5 = 10
; 3262: 00000021702   # Fall 59 R1
; 3263: 00000000710   # Fall 59 R3
; 3264: 00000004050   # Fall 60 AC: -10443 * -1 * 10^-1 = 1044
; 3265: 00000004050   # Fall 60 R1
; 3266: 77777777776   # Fall 60 R3
; 3267: 00000000000   # Fall 61 AC: -18 * 7 * 10^-5 = 0
; 3270: 77777777734   # Fall 61 R1
; 3271: 00000000016   # Fall 61 R3
; 3272: 71361675704   # Fall 62 AC: -98 * 446999541 * 10^-2 = -438059550
; 3273: 71361675704   # Fall 62 R1
; 3274: 06522253752   # Fall 62 R3
; 3275: 00000000162   # Fall 63 AC: 741 * 771 * 10^-4 = 57
; 3276: 00000000162   # Fall 63 R1
; 3277: 00000003006   # Fall 63 R3
; 3300: 77777206514   # Fall 64 AC: -2129168 * 45371 * 10^-6 = -96602
; 3301: 77777206514   # Fall 64 R1
; 3302: 00000261166   # Fall 64 R3
; 3303: 00017541560   # Fall 65 AC: 277 * 7424665 * 10^-3 = 2056632
; 3304: 00017541560   # Fall 65 R1
; 3305: 00070512462   # Fall 65 R3
; 3306: 77744602630   # Fall 66 AC: 81343887 * -439 * 10^-4 = -3570996
; 3307: 77744602630   # Fall 66 R1
; 3310: 77777776222   # Fall 66 R3
; 3311: 77777777756   # Fall 67 AC: 2542 * -3604 * 10^-6 = -9
; 3312: 77777777756   # Fall 67 R1
; 3313: 77777761730   # Fall 67 R3
; 3314: 00000716100   # Fall 68 AC: -16196 * -7304562 * 10^-6 = 118304
; 3315: 77777700570   # Fall 68 R1
; 3316: 77710212434   # Fall 68 R3
; 3317: 00000000000   # Fall 69 AC: -9 * -7400 * 10^-7 = 0
; 3320: 77777777756   # Fall 69 R1
; 3321: 77777743060   # Fall 69 R3
; 3322: 00000007276   # Fall 70 AC: -62024 * -30438 * 10^-6 = 1887
; 3323: 77777415560   # Fall 70 R1
; 3324: 77777611064   # Fall 70 R3
; 3325: 77773277064   # Fall 71 AC: 64833 * -935386 * 10^-5 = -606438
; 3326: 77773277064   # Fall 71 R1
; 3327: 77770672114   # Fall 71 R3
; 3330: 76766401260   # Fall 72 AC: -976481496 * 70 * 10^-3 = -68353704
; 3331: 76766401260   # Fall 72 R1
; 3332: 00000000214   # Fall 72 R3
; 3333: 00000000000   # Fall 73 AC: -15 * 929 * 10^-5 = 0
; 3334: 00000000000   # Fall 73 R1
; 3335: 00000003502   # Fall 73 R3
; 3336: 77777777064   # Fall 74 AC: 3999 * -577 * 10^-4 = -230
; 3337: 77777777064   # Fall 74 R1
; 3340: 77777775576   # Fall 74 R3
; 3341: 77777777556   # Fall 75 AC: -36679 * 2 * 10^-3 = -73
; 3342: 77777560562   # Fall 75 R1
; 3343: 00000000004   # Fall 75 R3
; 3344: 00000003732   # Fall 76 AC: -3350 * -3 * 10^-1 = 1005
; 3345: 77777762724   # Fall 76 R1
; 3346: 77777777772   # Fall 76 R3
; 3347: 00000000666   # Fall 77 AC: -2903 * -75704 * 10^-6 = 219
; 3350: 77777764522   # Fall 77 R1
; 3351: 77777330220   # Fall 77 R3
; 3352: 00000007316   # Fall 78 AC: -270742305 * -7 * 10^-6 = 1895
; 3353: 00000007316   # Fall 78 R1
; 3354: 77777777762   # Fall 78 R3
; 3355: 00007347150   # Fall 79 AC: 4908 * 1990 * 10^-1 = 976692
; 3356: 00000023130   # Fall 79 R1
; 3357: 00000007614   # Fall 79 R3
; 3360: 77737636670   # Fall 80 AC: 4673 * -902883 * 10^-3 = -4219172
; 3361: 00000022202   # Fall 80 R1
; 3362: 77771071072   # Fall 80 R3
; 3363: 74517326004   # Fall 81 AC: 30 * -7482385 * 10^-0 = -224471550
; 3364: 74517326004   # Fall 81 R1
; 3365: 77706723736   # Fall 81 R3
; 3366: 00000000000   # Fall 82 AC: 1306 * 1 * 10^-6 = 0
; 3367: 00000000000   # Fall 82 R1
; 3370: 00000000002   # Fall 82 R3
; 3371: 11253430346   # Fall 83 AC: 15962182 * 3924682 * 10^-5 = 626464883
; 3372: 11253430346   # Fall 83 R1
; 3373: 00035742624   # Fall 83 R3
; 3374: 77777777776   # Fall 84 AC: 13303 * -97 * 10^-6 = -1
; 3375: 77777777776   # Fall 84 R1
; 3376: 77777777476   # Fall 84 R3
; 3377: 00014524522   # Fall 85 AC: 27 * 614842 * 10^-1 = 1660073
; 3400: 00014524522   # Fall 85 R1
; 3401: 00004541564   # Fall 85 R3
; 3402: 00000000140   # Fall 86 AC: -223 * -216 * 10^-3 = 48
; 3403: 00000000140   # Fall 86 R1
; 3404: 77777777120   # Fall 86 R3
; 3405: 00000000000   # Fall 87 AC: -67 * -12015 * 10^-7 = 0
; 3406: 00000000000   # Fall 87 R1
; 3407: 77777721042   # Fall 87 R3
; 3410: 00000025242   # Fall 88 AC: -30320 * -18 * 10^-2 = 5457
; 3411: 00000025242   # Fall 88 R1
; 3412: 77777777734   # Fall 88 R3
; 3413: 00000000000   # Fall 89 AC: 21978 * -22 * 10^-6 = 0
; 3414: 00000125664   # Fall 89 R1
; 3415: 77777777724   # Fall 89 R3
;#PRUEFE-ENDE
