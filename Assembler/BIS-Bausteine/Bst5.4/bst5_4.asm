; bst5_4.asm - BIS-Baustein B 5.4 (Festkommamultiplikation c = a * b * 10^(-p1)), ladbarer Streifen mit Hilfscode init_54
;             ERZEUGT von testscripte/b54_lage_sa.py (Lage) aus dem Aufbau in testscripte/b54_lage.py; nicht von Hand aendern.
;             Aufruf: suchen 3000000 34, Ausgangslage bst5_4.asm (Ablage nach suchen 3000000 32, davor die Zwischenlage aus Lieferung 200).
;
; Zweck:    Externbefehl-Anschluss 7542 (ohne Rueckspeicherung) und 7543 (mit Rueckspeicherung), Aufruf 025 <Anschlusszelle>, Korrekturfaktor p1 (0 bis 7) in z0 bis z2 des Aufrufworts
;           (p1 * 2^30 + Ansprungzelle * 01000 + 025). a = R1 (7773), b = R3 (7774), Zahlen im Festkommaformat dwf (Wort = 2 * Z, |Z| <= 2147483647).
;           7542: AC := a * b * 10^(-p1), R1 und R3 unveraendert. 7543: R1 := AC := a * b * 10^(-p1), R3 bleibt.
; Verfahren: D = 10^p1 aus einer Tabelle (R-Lesebefehl 251 ueber c_tab). Betraege |a|, |b|; Multiplikator ist der kleinere Betrag (kuerzere Horner-Schleife),
;           Multiplikand Zc = der andere Betrag / 2 (213: Laden mit Rechtsverschiebung). Hoechstes Bit des Multiplikators: AC := |m| + 1 (Endmarke in Bit 0),
;           Linksschieben mit 214 c_null, bis Bit 32 gesetzt ist; zweiwortiges Produkt P = Zc * Zm (Basis 2^31) nach Horner ueber die Bits von oben:
;           P := 2 P bzw. 2 P + Zc, die Bits stehen mit der Endmarke im Schieberegister dsh (wie B 5.5). Ueberlaufpruefung: P / D >= 2^31 genau dann, wenn Hochteil >= D;
;           p1 = 0 (D = 1): Ergebnis ist der niedere Teil, keine Division; sonst Division P / D in 31 Schritten wie B 5.5 (Schieberegister y, Rest r < D,
;           Vergleich 2 r - D bzw. 2 r + 1 - D). Ergebnis abgeschnitten (gegen Null), Vorzeichen zuletzt aus R1 und R3. a = 0 oder b = 0 liefert 0 (Weg ueber esp).
;           Der Operand Z = -2^31 (Wort -2^32) fuehrt (ausser mit 0) ueber die Negation zum Ueberlauf (wie bei fk_mul).
; Ueberlauf: |Ergebnis| > 2^31 - 1: kuenstlicher Ueberlauf (AC := 2^32 - 1, + 1): FUE und US, Halt vor dem naechsten Befehl; die Wiederaufnahme kehrt ohne Ergebnis zurueck (R1 bleibt).
; Lage:     zeitoptimiert (Sektor n bei Takt 5n mod 32, Modell testscripte/trommel_zeitmodell.py); wirkt nur bei einer Hauptleitadresse, die ein Vielfaches
;           von 040 ist (sonst rechnet der Baustein richtig, nur langsamer). Einsprung einspr_o = 0001, einspr_m = 0004 (fest).
; Read-only: Der Baustein schreibt zur Laufzeit nur in nicht gesperrte Zellen des Arbeitsbereichs 7700 bis 7777 (Tabelle 11 der BIS-Dokumentation), nie unter 02000 und
;           nicht in die dauerhaften Zellen jw0 bis jw9 von B 4.4. Drehbefehl 616 ueber die Nullspur 7644 des Minimalprogramms (12 Drehungen, nur gelesen).
; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), beliebig (der Baustein ist ganz relativ geschrieben, K2 = 1). Hilfscode init_54 wird mit Aufruf gestartet
;           (Sofortbefehl 11 "init_54" 025), traegt 7542 und 7543 ein und kehrt mit 000 rs zurueck (Halt im Stopp sx, wie bei B 2.3 und B 4.4).
; Anschluss: 7542 = 000 <HLA + einspr_o>, 7543 = 000 <HLA + einspr_m> (unbedingte Spruenge).
; Hinweis:  Die Zelle 0000 und alles ab init_54 gehoert nach dem Laden nicht mehr zum Baustein.
; Assemblieren: wie alle BIS-Bausteine (ausser B 1.1) immer mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN, dazu --OHNE-ENDEKZ: c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.
;#POSTCOMMAND=11"init_54"025.
;#VERSCHIEBEGRENZE=07540
;#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ
;
                start                    ; Zaehlung beginnt bei 0000 (relativ zur Hauptleitadresse)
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
; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei
anschl_o:       abs     07542            ; Ansprungzelle ohne Rueckspeicherung
anschl_m:       abs     07543            ; Ansprungzelle mit Rueckspeicherung
init_54:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rueckkehrwort (AC) sichern
                211     upruf_o          ; Sprung 000 einspr_o holen (Ansprungzelle 7542: unbedingter Sprung)
                240     anschl_o         ; in Zelle 7542 schreiben
                211     upruf_m          ; Sprung 000 einspr_m holen (Ansprungzelle 7543: unbedingter Sprung)
                240     anschl_m         ; in Zelle 7543 schreiben
                000     rs               ; Rueckkehr: Folgezelle der Ausfuehrungszelle des Sofortbefehls (Stopp sx)
upruf_o:        000     einspr_o         ; Inhalt der Ansprungzelle 7542
upruf_m:        000     einspr_m         ; Inhalt der Ansprungzelle 7543
                end
