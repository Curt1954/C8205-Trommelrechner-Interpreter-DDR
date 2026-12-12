; spa_equ_raster.asm -- Pruefprogramm: spa zusammen mit equ100 * und equ40 * (Zaehler, Spuren, Rueckwaertssprung).
; Zweck: Man weiss danach, wann vor einem spa equ100 * richtig ist, wann equ40 * noetig ist und wann gar kein equ stehen darf.
;   Eine Spur hat 040 Zellen (Sektor = Adresse mod 040), ein 0100-Block hat zwei Spuren; spa ersetzt nur die rechten zwei Oktalziffern des Zaehlers
;   (Wert 00..77) und kann dabei auch zurueckspringen (Assemblerdokumentation 3.3.14). Jede Zelle traegt als Wert ihre Soll-Adresse.
; Ablauf: nichts wird gerechnet; das Programm haelt auf 0001, geprueft werden nur die Zellen. Sie stehen alle unter 07600 (Optimierer: kein Sprungbereich ausserhalb).
;#TROMMEL=LEER
;#BZ=0002
;#TASTENFOLGE H M+ E M- R
                start                ; Zaehlung beginnt bei 0000
                000     haupt        ; Zelle 0000: Sprung zum Halt
haupt:          020     0            ; Zelle 0001: Halt, BZ danach 0002
$SET            lage 0               ; Ausloeser fuer $CALCO in Quelltextzeilen (Assemblerdokumentation 3.3.14)

; ---- A: Fenster auf 0100-Grenze (equ100 *), spa mit festem Wert, neuer Block wieder mit equ100 *
                equ     0400         ; Zaehler 0400
                db      1            ; 0400: belegt, Zaehler danach 0401 (untere Spur)
                equ100  *            ; 0401 -> 0500 (naechste 0100-Grenze)
a_fenster:      spa     003          ; Zelle 0503
                dw      0503         ; 0503
                spa     044          ; Zelle 0544 (obere Spur desselben Blocks, vorwaerts)
                dw      0544         ; 0544
                equ100  *            ; 0545 -> 0600 (neuer Block)
                spa     001          ; Zelle 0601
                dw      0601         ; 0601

; ---- B: equ100 * ist falsch, wenn die Zelle in der oberen Spur desselben Blocks liegen soll (Zaehler in der unteren Spur)
                equ     0700         ; Zaehler 0700
                db      1            ; 0700: belegt, Zaehler danach 0701 (untere Spur)
                spa     045          ; richtig: Zelle 0745, kein equ davor
                dw      0745         ; 0745
                equ     01000        ; Zaehler 01000
                db      1            ; 01000: belegt, Zaehler danach 01001 (untere Spur)
                equ100  *            ; 01001 -> 01100: ueberspringt die obere Spur 01040..01077
                spa     045          ; landet auf 01145 (nicht 01045): bei diesem Wert ist equ100 * davor ein Fehler
                dw      01145        ; 01145

; ---- C: spa kann zurueckspringen: nach equ40 * in der oberen Spur liegt ein spa mit Wert der unteren Spur wieder davor
                equ     01200        ; Zaehler 01200
                db      1            ; 01200: belegt, Zaehler danach 01201
                equ40   *            ; 01201 -> 01240 (obere Spur)
                spa     003          ; springt zurueck auf 01203 (untere Spur, noch frei)
                dw      01203        ; 01203

; ---- D: Fenster nur auf 040-Grenze (equ40 *), spa mit adr und equ40 * vor jeder neuen Spur (spart bis zu 037 Zellen gegenueber equ100 *)
                equ     01300        ; Zaehler 01300
                db      1            ; 01300: belegt, Zaehler danach 01301 (untere Spur)
                equ40   *            ; 01301 -> 01340 (obere Spur, Sektor 0)
d_fenster:                           ; Marke auf dem Fensteranfang 01340
                spa     $CALCO((adr(d_fenster)+03)&077)    ; Versatz 03: Wert 043 -> 01343
                dw      01343        ; 01343
                equ40   *            ; Versatz 040: neue Spur, 01344 -> 01400
                spa     $CALCO((adr(d_fenster)+042)&077)   ; Versatz 042: (01340+042)&077 = 002 -> 01402
                dw      01402        ; 01402

                equ     02000        ; Ende hinter den Zellen
ende:           end                  ; Ende

; Sollwerte von Hand hergeleitet (Zeile je Fall oben). A: 0503, 0544, 0601. B: 0745 (spa direkt), 01145 (equ100 * davor, Fehlerfall).
; C: spa 003 nach equ40 * auf 01240 springt zurueck auf 01203. D: 01343 und 01402. Halt auf 0001, BZ = 0002.
;#PRUEFE-START
; BZ=0002 US=1
; 0503: 00000000503   # A: equ100 *, spa 003
; 0544: 00000000544   # A: obere Spur desselben Blocks
; 0601: 00000000601   # A: naechster Block
; 0745: 00000000745   # B: spa 045 ohne equ davor
; 1145: 00000001145   # B: equ100 * davor, landet im naechsten Block
; 1203: 00000001203   # C: spa zurueck
; 1343: 00000001343   # D: equ40 *, spa mit adr
; 1402: 00000001402   # D: neue Spur mit equ40 *
;#PRUEFE-ENDE
