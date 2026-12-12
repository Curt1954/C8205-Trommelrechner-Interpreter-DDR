; C8205 BIS - Testprogramm für die Anschlusszellen des BIS-Minimalprogramms (K1 = 3 bis 9, +, B, D)
;
; Speicherung des Hauptprogrammes nach 02000: kein PRECOMMAND (Festlegung des Inhabers 05.12.2026: Baender im Ordner Lochstreifen sind frei ladbar);
; der Bediener gibt die Leitadresse vor dem Streifen selbst ein: 2 1 2 0 0 0 .
;
; Start der Initialisierung
;#POSTCOMMAND=11"fill_anschl"025.
;
; #DOK-0001 BIS-Anschlusstest: BIS-Objektcode-Hauptprogramm (geladen mit 2 1 2000 . auf 02000); jede Anschlusszelle 0203 bis 0211, 0220, 0222, 0224 enthält nach dem Laden einen unbedingten Sprung `000 <Einsprung>`
; #DOK-0001         auf eine eigene Einsprungstelle (das BIS-Minimalprogramm ruft die Anschlusszelle mit 025 auf, im AC steht das Rückkehrwort; vor dem Laden steht dort ein Stopp `.STOP <eigene Adresse>`),
; #DOK-0001         die das Rückkehrwort sichert, Kanal 2 (SW1) anwählt, das Kennzeichen K1 druckt, eine Zeilenschaltung gibt und über das gesicherte Rückkehrwort zum BIS-Minimalprogramm (PA1 bzw. PB1, nächstes Kennzeichen) zurückkehrt.
; #PROT STUFE=2
; #TROMMEL=LEER
;
; Nach dem Laden schreibt fill_anschl auf SW1 den Hinweis "Kennzeichen 3 .. 9 oder + B D eintippen" mit Zeilenschaltung.
; Soll-Ausgabe auf SW1 bei der Eingabe 3 4 5 6 7 8 9 B D (jede Zeile mit Zeilenschaltung):
;     K1 = 3 ... K1 = 9, K1 = B, K1 = D
;
; Nach dem Einschalten wird mit H G K0 SW R und der Eingabe 2 1 2 0 0 0 . (Leitadresse) und dann K1 der Lochstreifen eingelesen. Er agiert als Baustein-Test.
; Es erfolgt beim Initialisieren des Test-Bausteins die Ausschrift:  Kennzeichen 3 .. 9 oder + B D eintippen
; Danach hält der Automat im Stopp des BIS-Minimalprogramms (sx, Normalverhalten nach einem Sofortbefehl 025); das / am Streifenende wird dabei nicht gelesen.
; Mit H G K0 SW R wird die Eingabe über das eingestellte SW ermöglicht.
; Die Eingabe einer Vier:
; 4K1 = 4
; zeigt das obige Druckbild.
; Danach wartet das Programm auf die nächste Eingabe eines 1.KZ.  Statt einer 4 können die anderen oben angegebenen Kennzeichen eingegeben werden.
; Die Eingabe von / beendet das Programm.
;
; Achtung:  wegen der explizit programmierten Kanalanwahl funktioniert das Programm nur mit Eingabe von Kanal 0, angerenfalls müßte die Anwahl vor dem Rücksprung geändert werden
; Achtung:  wegen der explizit programmierten Kanalanwahl funktioniert das Lochbandeende `/` nach dem Laden des Programmes nicht, 
;           wenn man nicht nach der Eingabe von / im K0 mit Taste K1 auf den Lade-Lochband-Kanal rurückschaltet  !
; 
e_kanal:        abs     04700   ; Eingabekanal für die Kennzeichen K1, die zu testen sind
a_kanal:        abs     04500   ; Ausgabekanal für die Quittungsausschriften der eingegebenen Kennzeichen K1
lb_kanal:       abs     04600   ; Der Kanal des einzulesenden Baustein-Test-Objektcode-Lochbandes
;
                start
; ---- Einsprungstellen: je Kennzeichen K1 (Rückkehrwort sichern, Kanal 2 anwählen, Text, Zeilenschaltung, Rückkehr über rs) ----
einsprung3:     240     rs
                030     a_kanal         ; Kanal 2 (Ausgabe SW1) anwählen
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 3          ; Text mit Umschaltzeichen für Kleinbuchstaben/Großbuchstaben
                dz      $wrzl           ; Zeilenschaltung
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung4:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 4
                dz      $wrzl           ; Zeilenschaltung
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung5:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 5
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung6:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 6
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung7:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 7
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung8:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 8
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung9:     240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = 9
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung_plus: 240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = +
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7750 -> PA1, pa_ret): AC speichern, nächstes Kennzeichen
einsprung_B:    240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = B
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7705 -> PB1, rs0): nichts speichern, nächstes Kennzeichen
einsprung_D:    240     rs
                030     a_kanal
                dz      $wrzl           ; Zeilenschaltung
                dtm     K1 = D
                dz      $wrzl
                000     rs-1            ; Rückkehr über das gesicherte Rückkehrwort (000 7705 -> PB1, rs0): nichts speichern, nächstes Kennzeichen

; ---- Anschlusszellen des BIS-Minimalprogramms (0200 + Zeichencode von K1), absolut (abs): im Streifen ohne Hauptleitadresse ----
anschl3:        abs     0203
anschl4:        abs     0204
anschl5:        abs     0205
anschl6:        abs     0206
anschl7:        abs     0207
anschl8:        abs     0210
anschl9:        abs     0211
anschlp:        abs     0220
anschlb:        abs     0222
anschld:        abs     0224
                030     e_kanal         ; Kanal 0 (Eingabe SW1) anwählen
rs:             db      1               ; Rücksprungbefehl aus den Unterrpogrammen
;
fill_anschl:    240     rs            ; Start per Sofortbefehl 025 (Festlegung 02.12.2026): Rücksprung sichern
                060     muell         ; damit wegen der disjunktiven Verknüpfung nach Taste ST (mit 240 --> 260) mit dem nächsten
;                                       Befehl weitergearbeitet wird, wird die Operation auf eine unschädliche Adresse ausgeführt.
                211     bef3
                240     anschl3
                211     bef4
                240     anschl4
                211     bef5
                240     anschl5
                211     bef6
                240     anschl6
                211     bef7
                240     anschl7
                211     bef8
                240     anschl8
                211     bef9
                240     anschl9
                211     befp
                240     anschlp
                211     befb
                240     anschlb
                211     befd
                240     anschld
                030     a_kanal         ; Kanal 2 (Ausgabe SW1) anwählen
                dz      $wrzl           ; Zeilenschaltung
                dtm     Kennzeichen 3 .. 9 oder + B D eintippen   ; Hinweis vor dem Stopp sx
                dz      $wrzl           ; Zeilenschaltung
                030     lb_kanal        ; Kanal, von dem das Lochbandende gelesen werden kann
                000     rs              ; Rückkehr in die Folgezelle des Sofortbefehls (PX1): dort hält das BIS-Minimalprogramm (Stopp sx), Normalverhalten
muell:          db      1
;
bef3:           000     einsprung3      ; K1 = 3
bef4:           000     einsprung4
bef5:           000     einsprung5
bef6:           000     einsprung6
bef7:           000     einsprung7
bef8:           000     einsprung8
bef9:           000     einsprung9
befp:           000     einsprung_plus
befb:           000     einsprung_B
befd:           000     einsprung_D
                end
