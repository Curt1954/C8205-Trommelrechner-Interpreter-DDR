; bst2_2.asm - BIS-Baustein B 2.2 (Eingabe von Dezimalzahlen als Festkommazahlen, höchstens 10 Ziffern, auch als Satz), ENTWICKLUNGSSTAND 1 (04.12.2026), ladbarer Streifen mit Hilfscode init_22
;
; Zweck:    Baustein für das BIS (B 1.1, Minimalprogramm). Drei Einsprünge: einspr_k5 (Ansprungzelle 7573, +61, und Anschlusszelle 0205, K1 = 5; einspr61 ist nur ein Name darauf),
;           einspr65 (Ansprungzelle 7565, +65 Satz, Leitadresse in R4) und einspr_k9 (Anschlusszelle 0211, K1 = 9, Satz auf HLA + RA).
; Stand:    PROGRAMMIERT UND GEPRÜFT (bst2_2_ladetest.sh, 04.12.2026, Sollwerte von Hand): Laden, Einzelzahl (+61, K1 = 5), Satz K1 = 9 (Satzende :, SM, BM), Satz +65.
;           Platzprüfung 04.12.2026: 86 (0126) bleibende Zellen ohne die 10 Arbeitszellen (96 mit ihnen) statt 139 (einspr61 = einspr_k5, minus und fk10 mit gemeinsamem Schluss,
;           Arbeitszelle w2 entfällt, tabN entfällt, ein Ausführungsweg für +65 und K1 = 9, keine Folgesprünge, sps/sra statt wra/c_d27, c_eins entfällt).
; Satz:     Die Zahlen des Satzes stehen hintereinander, jede endet mit Punkt; ZR und Komma zwischen den Zahlen werden überlesen, Doppelpunkt, SM (032) oder BM (072)
;           beendet den Satz. K1 = 9: Der Baustein speichert alle Zahlen außer der letzten selbst auf HLA + RA und setzt RA und PS des Minimalprogramms nach
;           (bewusste Ausnahme von der Sperrliste, siehe unten); die letzte Zahl kommt im AC zurück, B 1.1 speichert sie. +65: alle Zahlen über den Befehl in R4.
; Satzende: Doppelpunkt, SM und BM beenden den Satz auch als 1. Zeichen einer Zahl ohne Wort-Daten (nach ZR in der neu begonnenen Zahl, nach Minus, als erstes Zeichen
;           des Satzes): tab kennt sie (0115, 0132, 0172). Die dann begonnene Zahl entfällt, die letzte fertige Zahl ist die letzte des Satzes; ein Satz ganz ohne
;           Zahl liefert 0 (wz wird am Satzanfang gelöscht). Außerhalb eines Satzes (+61, K1 = 5) wirken sie wie der Punkt (Wert 0): smod steht dort auf 000 sgn.
; Grenzen:  +65 beruht auf einer Annahme des Inhabers (ungeprüft).
; Format:   Das Ergebnis ist die FIPS-Festkommazahl im Sinn von dwf (Assemblerdokumentation 3.3.6): Wort = 2 * Z, negativ im Zweierkomplement über 33 Stellen
;           (2^33 - 2 * |Z|), Zahlenbereich |Z| <= 2147483647. Die Ziffertabellen enthalten deshalb dwf 0 bis dwf 9 (Wörter 0, 2, 4 ... 022). Die Ziffernschleife
;           (Wert * 10 + Ziffer) ist die von B 2.3 (Fk8) und bleibt richtig, weil 10 * (2 * Z) + 2 * d = 2 * (10 * Z + d) gilt. Das Komma wird überlesen
;           (Eingabecode 073: die Tabellenzelle springt zurück zum Lesebefehl). Der Baustein prüft nichts (kein Bereichs- und kein Formatfehler).
; Quelle:   Funktionale Nachprogrammierung BIS-Bausteine, Tabelle 006 und Vorlage B 2.2; Eingabecodes: Kodetabellen 1.4 (Ziffern 0 bis 011, Punkt 033, Minus 040, Komma 073).
; Laden:    Hauptleitadresse vom Bediener (2 1 aaaa .), ein Vielfaches von 0100 (die Eingabetabelle liegt auf der Grenze 0100). Kein PRECOMMAND. Ganz relativ (K2 = 1).
;           Der Hilfscode init_22 wird mit Aufruf gestartet (Sofortbefehl 11 "init_22" 025), trägt die vier Zellen ein und kehrt mit 000 rs zurück (dort Stopp sx).
; Anschluss: 7573 = 000 <HLA + einspr61 (= einspr_k5)>, 7565 = 000 <HLA + einspr65>, 0205 = 000 <HLA + einspr_k5>, 0211 = 000 <HLA + einspr_k9> (alle vier unbedingte Sprünge, Festlegung des Inhabers 05.12.2026).
; Hinweis:  Die Zelle 0000 und alles ab init_22 gehört nach dem Laden nicht mehr zum Baustein.
; Assemblieren: wie alle BIS-Bausteine (außer B 1.1) mit ;#VERSCHIEBEGRENZE=07540 und --BAUSTEIN --OHNE-ENDEKZ: c82ass -WARN=ALLE --BAUSTEIN --OHNE-ENDEKZ --QLISTE.
;#POSTCOMMAND=11"init_22"025.
;#VERSCHIEBEGRENZE=07540
;#ASMOPTIONEN --BAUSTEIN --OHNE-ENDEKZ
;
                start                    ; Zählung beginnt bei 0000 (relativ zur Hauptleitadresse)
                equ     0001             ; erste Zelle des Bausteins ist 0001, Zelle 0000 bleibt unbelegt
R4:             abs     07745            ; Leitadresse der Satzeingabe (BIS-Doku Tabelle 14)
PS:             abs     07740            ; Minimalprogramm: Leitbefehl 240 auf LA1 + RA (nur gelesen)
RA:             abs     07717            ; Minimalprogramm: Relativadresse * 01000 (nur über berechneten Befehl beschrieben)
LAC:            abs     07762            ; Minimalprogramm: LA1 + 0240 (nur gelesen)
; Fk10: +61 (Ansprungzelle 7573) und K1 = 5 (Anschlusszelle 0205), beide gleich (Übergabe keine)
einspr61:       equ     *                ; +61 und K1 = 5 haben denselben Einsprung (keine Übergabe): beide Anschlusszellen rufen einspr_k5 (Symbol einspr61 nur als Name, belegt keine Zelle)
einspr_k5:      240     rs               ; +61 und K1 = 5: Rückkehrwort sichern
fk10:           211     c_p              ; AC := Befehl 211 t (Vorzeichen positiv)
                000     sgn_s            ; weiter beim Eintragen des Vorzeichens
minus:          211     c_n              ; Minuszeichen: AC := Befehl 221 t (Vorzeichen negativ)
sgn_s:          240     sgn              ; sgn := 211 t oder 221 t
                241     t                ; t := 0 (Punkt als 1. Zeichen liefert 0), AC := 0; auch nach dem Minus (AC bleibt 0 für das nächste Zeichen)
f5:             010     tab              ; Zeichen lesen: Ziffer (AC + 2 * Ziffer, beim 1. Zeichen ist AC = 0), Punkt nach sgn, Minus nach minus, ZR nach fk10, Komma zurück nach f5
                240     t                ; t := AC (Wert vor dem Malnehmen)
                006     f2               ; AC * 2
f2:             006     f3               ; AC * 4
f3:             210     t                ; AC * 5
                006     f5               ; AC * 10, weiter mit dem nächsten Zeichen
sgn:            db      1                ; Ausführungszelle des Punktes (Laufzeit: 211 t oder 221 t); die Folgezelle rs ist die nächste Zelle
rs:             db      1                ; gemeinsame Rücksprungzelle (Laufzeit: 000 <Rückkehradresse>)
t:              db      1                ; Wert vor dem Malnehmen (wird vor dem Lesen beschrieben)
c_p:            211     t                ; Konstante: Befehl 211 t (AC := t)
c_n:            221     t                ; Konstante: Befehl 221 t (AC := -t, Zweierkomplement über 33 Stellen, wie dwf)
; Eingabetabelle (Zelle = Tabelle ODER Eingabecode; Ziffern 0 bis 9 = Code 0 bis 011, ZR 012, Doppelpunkt 015, SM 032, Punkt 033, Minus 040, BM 072, Komma 073); Ziffernwert dwf = 2 * Ziffer
                equ     0100
tab:            dwf     0                ; 0100: Ziffer 0
                dwf     1                ; 0101: Ziffer 1 (Wort 2)
                dwf     2                ; 0102: Ziffer 2
                dwf     3                ; 0103: Ziffer 3
                dwf     4                ; 0104: Ziffer 4
                dwf     5                ; 0105: Ziffer 5
                dwf     6                ; 0106: Ziffer 6
                dwf     7                ; 0107: Ziffer 7
                dwf     8                ; 0110: Ziffer 8
                dwf     9                ; 0111: Ziffer 9
                equ     0112
                000     fk10             ; 0112: ZR (Leertaste) löscht die Zahl, Eingabe beginnt von vorn
                equ     0115
                000     smod             ; 0115: Doppelpunkt: Satzende (außerhalb des Satzes wirkt er wie der Punkt)
                equ     0132
                000     smod             ; 0132: SM: Satzende
                equ     0133
fk_pk:          000     sgn              ; 0133: Punkt: Zahl fertig (auch als 1. Zeichen: Wert 0; auch als Grundwert von smod gelesen)
                equ     0140
                000     minus            ; 0140: Minuszeichen
                equ     0172
                000     smod             ; 0172: BM: Satzende
                equ     0173
                000     f5               ; 0173: Komma wird überlesen

                equ     0174             ; Satz hinter der Tabelle (die Lücken der Tabelle bleiben unbenutzt)
; Satz: +65 (Ansprungzelle 7565, Leitadresse in R4 = 7745) und K1 = 9 (Anschlusszelle 0211, Ablage auf HLA + RA).
; Ablauf: Die erste Zahl liest fk10 (Rückkehr über rs nach s_ers, rs ist dazu umgesetzt, das Rückkehrwort des Aufrufers liegt in rs_s). Jede weitere Zahl wird
; erst gespeichert, wenn ihre Nachfolgerin fertig ist (satz_w): so bleibt die letzte Zahl des Satzes in wz, ungespeichert (K1 = 9: Rückgabe im AC, B 1.1 speichert sie).
; Die nächste Zahl liest wieder fk10 mit tab (seit der Platzprüfung 04.12.2026 gibt es keine eigene Tabelle für das Zeichen nach dem Punkt): Ziffer, Minus, Punkt = Zahl;
; ZR, Komma = überlesen (ZR löscht nur die noch leere Zahl); Doppelpunkt, SM, BM = Satzende.
; Ziel der Ablage: Zähler ic (Schreibbefehl 240 auf die Zielzelle, Wort + 01000 je Zahl). K1 = 9: ic := PS am Anfang, am Ende PS := ic und RA := ic - LAC.
; BEWUSSTE AUSNAHME: Die Zellen PS und RA des Minimalprogramms (Sperrliste) werden nur über die Schreibbefehle sps und sra beschrieben (Datenwörter 240 PS und 240 RA,
; ausgeführt in den Ausführungszellen ex2, ex3), --BAUSTEIN meldet das nicht (Assemblerdokumentation 3.1g.2). Grund: Der Baustein speichert den Satz selbst, B 1.1 speichert danach nur noch das letzte Wort.
; +65: ic := R4, jede Zahl, auch die letzte, wird gespeichert (die letzte über ex3), R4 := ic noch vor dem Speichern der letzten Zahl (ANNAHME des Inhabers, ungeprüft).
; Ausführungszellen: ex (Zahl im Satz), ex2 (PS), ex3 (RA, bei +65 die letzte Zahl); der Befehl dahinter folgt ohne Sprung (die Zelle nach der Ausführungszelle ist die nächste Zelle).
einspr_k9:      240     rs_s             ; K1 = 9: Rückkehrwort des Aufrufers sichern
                211     PS               ; AC := Leitbefehl 240 auf HLA + RA (nächstes Wort)
                240     ic               ; ic := Zielzelle des ersten Wortes
                211     c_jk9            ; AC := Sprung zum Satzende K1 = 9
                000     s_ein
einspr65:       240     rs_s             ; +65: Rückkehrwort des Aufrufers sichern
                211     R4               ; AC := Transportbefehl aaaa 240 aus R4
                240     ic               ; ic := Zielzelle des ersten Wortes
                211     c_j65            ; AC := Sprung zum Satzende +65
s_ein:          240     smod             ; smod := Sprung zum Satzende (AC aus dem Einsprung)
                241     wz               ; wz := 0 (ein Satz ganz ohne Zahl liefert 0), AC := 0
                211     c_jers           ; AC := Sprung für das Ende der ersten Zahl
                240     rs               ; rs zeigt in den Satz
                000     fk10             ; erste Zahl lesen
s_ers:          240     wz               ; erste Zahl merken (noch nicht gespeichert)
                211     c_jsw            ; AC := Sprung für das Ende jeder weiteren Zahl
                240     rs
                000     fk10             ; nächste Zahl: wie die erste (tab kennt alle Zeichen nach dem Punkt: Ziffer, Minus, Punkt, ZR, Komma, Satzende)
satz_w:         240     t                ; weitere Zahl fertig: neue Zahl merken (t ist hier frei, fk10 setzt es neu)
                211     ic
                240     ex               ; ex := Schreibbefehl 240 auf die Zielzelle (ic ist selbst dieser Befehl)
                210     c_adr
                240     ic               ; ic := nächste Zielzelle
                211     wz               ; vorherige Zahl
                000     ex               ; speichern (ex)
ex:             db      1                ; Ausführungszelle, wird mit dem Schreibbefehl beschrieben; der Befehl dahinter folgt ohne Sprung (Folgezelle = nächste Zelle)
                211     t                ; neue Zahl
                240     wz               ; wz := neue Zahl
                000     fk10             ; nächste Zahl
x_k9:           211     sps              ; K1 = 9: Schreibbefehl 240 PS (Datenwort)
                240     ex2
                211     ic
                000     ex2              ; PS := ic
ex2:            db      1                ; Ausführungszelle, dahinter folgt der nächste Befehl
                211     sra              ; Schreibbefehl 240 RA (Datenwort)
                240     ex3
                211     ic
                220     LAC              ; ic - LAC = RA (PS = LAC + RA)
                000     ex3              ; RA := ic - LAC
ex3:            db      1                ; Ausführungszelle (auch für +65), dahinter folgt x_ende
                211     fk_pk            ; x_ende (Folgezelle von ex3): Grundwert 000 sgn holen (fk_pk, Zelle 0133)
                240     smod             ; smod zurück: außerhalb des Satzes wirkt das Satzende als 1. Zeichen wie der Punkt
                211     wz               ; letzte Zahl des Satzes im AC
                000     rs_s             ; Rücksprung (rs wird bei jedem Einsprung neu beschrieben)
x_65:           211     ic               ; +65: auch die letzte Zahl speichern, Zielzelle ic
                240     ex3              ; ex3 := Schreibbefehl 240 auf die Zielzelle
                210     c_adr
                240     ic               ; ic := nächste Zielzelle
                240     R4               ; R4 := nächste Zielzelle (schon vor dem Speichern, der AC bleibt stehen)
                211     wz
                000     ex3              ; letzte Zahl speichern, weiter mit x_ende
sps:            dw      PS*01000+0240    ; Schreibbefehl 240 PS, nur als Datenwort gelesen und in ex2 ausgeführt (kein Befehl im Quelltext: Sperrliste)
sra:            dw      RA*01000+0240    ; Schreibbefehl 240 RA, nur als Datenwort gelesen und in ex3 ausgeführt
rs_s:           db      1                ; Rückkehrwort des Aufrufers (Satz)
wz:             db      1                ; letzte Zahl des Satzes (noch ungespeichert)
ic:             db      1                ; Schreibbefehl 240 auf die nächste Zielzelle
smod:           000     sgn              ; im Satz: Sprung zum Satzende (K1 = 9 oder +65), sonst (geladen, nach jedem Satz) Sprung zum Wert 0
c_jk9:          000     x_k9             ; Konstante: Sprung nach x_k9
c_j65:          000     x_65             ; Konstante: Sprung nach x_65
c_jers:         000     s_ers            ; Konstante: Sprung nach s_ers
c_jsw:          000     satz_w           ; Konstante: Sprung nach satz_w
c_adr:          dw      01000            ; eine Adresseinheit im Adressfeld


; Hilfscode: nur beim Laden gebraucht, liegt hinter allen bleibenden Zellen und ist nach dem Laden frei
anschl61:       abs     07573            ; Ansprungzelle +61
anschl65:       abs     07565            ; Ansprungzelle +65
k1_5:           abs     0205             ; Anschlusszelle K1 = 5
k1_9:           abs     0211             ; Anschlusszelle K1 = 9
init_22:        240     rs               ; Hilfscode ab hier, nach dem Laden frei (Start mit 025): Rückkehrwort (AC) sichern
                211     upruf_k5         ; Sprung 000 einspr_k5 holen (nur für +61, Ansprungzelle 7573: unbedingter Sprung)
                240     anschl61         ; in Zelle 7573 schreiben
                211     sprung_k5        ; Sprung 000 einspr_k5 holen (Anschlusszelle K1 = 5: unbedingter Sprung, das Minimalprogramm ruft sie mit 025 auf)
                240     k1_5             ; in Anschlusszelle 0205 schreiben
                211     upruf_65         ; Sprung 000 einspr65 holen (Ansprungzelle 7565: unbedingter Sprung)
                240     anschl65         ; in Zelle 7565 schreiben
                211     sprung_k9        ; Sprung 000 einspr_k9 holen (Anschlusszelle K1 = 9: unbedingter Sprung)
                240     k1_9             ; in Anschlusszelle 0211 schreiben
                000     rs               ; Rückkehr: Folgezelle der Ausführungszelle des Sofortbefehls, dort hält der Rechner (Stopp sx)
upruf_65:       000     einspr65         ; Inhalt der Ansprungzelle 7565: unbedingter Sprung zum Baustein
upruf_k5:       000     einspr_k5        ; Inhalt der Ansprungzelle 7573: unbedingter Sprung zum Baustein (beim Laden plus Hauptleitadresse)
sprung_k5:      000     einspr_k5        ; Inhalt der Anschlusszelle 0205: unbedingter Sprung zum Baustein
sprung_k9:      000     einspr_k9        ; Inhalt der Anschlusszelle 0211: unbedingter Sprung zum Baustein
                end
