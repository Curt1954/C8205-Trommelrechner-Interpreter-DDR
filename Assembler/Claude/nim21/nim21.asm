; nim21.asm  --  Spiel "Nim mit 21 Hoelzern" gegen den Rechner ueber das Schreibwerk (SW)
;
; Spielregel: 21 Hoelzer liegen da (Striche, in Buendeln zu vier). Abwechselnd nimmt jeder 1, 2 oder 3 Hoelzer,
;             der Spieler beginnt. Wer das letzte Holz nehmen muss, hat verloren.
; Strategie:  Wer nach seinem Zug 1, 5, 9, 13, 17 oder 21 Hoelzer (Viererbuendel plus ein Holz) liegen laesst, gewinnt.
;             Der Rechner zieht nach einer Tabelle (ctab) richtig, patzt aber nach einer festen Liste (flags) gelegentlich
;             und nimmt dann nur 1 Holz; wer das merkt, kann gewinnen.
; Bedienung:  Taste 1, 2 oder 3 = so viele Hoelzer nehmen, Eingabe am SW (Schalter SW gedrueckt); ein Punkt beendet das Programm.
;             Nach jedem Spiel beginnt das naechste von selbst.
; Rechnen:    n1 = Hoelzer minus 1, in Adressstellen (1 = 01000); n1 < 0 heisst: kein Holz mehr uebrig.
;             Nimmt jemand das letzte (oder mehr als das letzte) Holz, wird n1 negativ (Sprung 040).
; Rechnerzug: Befehl 211 ctab + n1 laedt aus ctab den Sprungbefehl nach cm1, cm2 oder cm3 (n1 mod 4, bei 0 nimmt er 1);
;             er wird in die Zelle sp gespeichert und dort ausgefuehrt (Muster namen_raten).
; Zeichen:    nur Buchstaben ohne Umlaute, Ziffern, Leerzeichen, Komma, Punkt und Doppelpunkt.
; Hinweis:    Keine Zeile mit einem Label ohne Befehl verwenden (Zaehlung in Pass 2).
;#DOK-0001 Nim 21 Hoelzer: zwei Spiele (Spieler verliert, Spieler gewinnt), dann Punkt
;#PROT STUFE=2
; --k0 datei=Test-virtuelleGeraete/T-SW-Eingabe/nim21.txt
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/nim21
;#TASTENFOLGE H SW=1 G R
; --pruefe-sw-ausgabe Test-Ergebnisvergleiche/nim21-sw-ausgabe.txt
;
; ==========================================================
;   RELATIVE START-ADRESSE DES HAUPTPROGRAMMS:  0000
;   BIS: Leitadresse 21 2000 .   Start: 10 2000 000 .
; ==========================================================
         start
         000    neu                ; Zelle 0000: Sprung zum Spielanfang

; ---------------------------------------------------------------------- Konstanten und Merkzellen
eins:    dw     01000              ; 1 in den Adressstellen
zwei:    dw     02000              ; 2
drei:    dw     03000              ; 3
vier:    dw     04000              ; 4 (Buendelgroesse)
null:    dw     0
n0:      dw     20*01000           ; Anfangswert n1: 21 Hoelzer minus 1
n1:      dw     0                  ; Hoelzer minus 1
cn:      dw     0                  ; Zaehler beim Zeigen der Striche
gr:      dw     0                  ; Zaehler fuer das Viererbuendel
fl:      dw     0                  ; Flag des Rechnerzugs: negativ = patzt
sw:      dw     0                  ; Siege des Spielers (in Adressstellen)
rw:      dw     0                  ; Siege des Rechners (in Adressstellen)
abef:    211    ctab               ; Vorlage: Befehl auf den Anfang der Zugtabelle ctab
fanf:    211    flags              ; Vorlage: Anfangswert des Zeigers cz

; ---------------------------------------------------------------------- Spielanfang
neu:     ANWAHL 4500               ; K2 = Schreibwerk-Ausgabe
         dtm    \Nim mit 21 Hoelzern. Wer das letzte Holz nimmt, hat verloren.\
         dz     $wrzl
         dtm    \Du beginnst. Taste 1, 2 oder 3 nimmt so viele Hoelzer. Punkt beendet.\
         dz     $wrzl
         211    n0
         240    n1                 ; n1 := 20 (21 Hoelzer)

; ---------------------------------------------------------------------- Striche zeigen
zeige:   ANWAHL 4500
         dtm    \Hoelzer: \
         211    n1
         240    cn                 ; Zaehler := Hoelzer - 1
         211    vier
         240    gr                 ; Buendelzaehler := 4
sloop:   dtm    \I\                ; ein Holz
         211    cn
         220    eins
         240    cn                 ; Zaehler weiter
         040    sende              ; negativ: alle Striche gezeigt
         211    gr
         220    eins
         240    gr
         330    null
         170    sgrp               ; Buendel voll: Luecke
         000    sloop
sgrp:    dtm    \ \
         211    vier
         240    gr
         000    sloop
sende:   dz     $wrzl
         dtm    \Dein Zug, 1 bis 3: \
         WRZL                      ; Zeilenschaltung, danach K0 (Eingabe)

; ---------------------------------------------------------------------- Zug des Spielers lesen
lesen:   011    ztab               ; Eingabe-Halt mit Loeschen: AC := ztab + Eingabeadresse
         040    t1                 ; z0: Ziffer 1
         004    *+1
         040    t2                 ; z1: Ziffer 2
         004    *+1
         040    t3                 ; z2: Ziffer 3
         000    lesen              ; alles andere: weiter warten
t1:      211    n1
         220    eins
         000    pcom
t2:      211    n1
         220    zwei
         000    pcom
t3:      211    n1
         220    drei
pcom:    240    n1                 ; Hoelzer nach dem Zug des Spielers
         040    pverl              ; negativ: Spieler hat das letzte Holz genommen

; ---------------------------------------------------------------------- Zug des Rechners
cz:      211    flags              ; AC := Flag (Befehl wird weitergeschaltet)
         240    fl
         211    cz
         210    eins
         240    cz                 ; Zeiger auf das naechste Flag
         211    fl
         040    dumm               ; negativ: Rechner patzt
         330    null
         170    perf               ; Flag 0: Rechner zieht richtig
         211    fanf               ; Endmarke: Zeiger wieder an den Anfang
         240    cz
         000    cz
dumm:    000    cm1                ; Patzer: nur 1 Holz
perf:    211    n1
         210    abef               ; Befehl 211 ctab + n1
         240    ba
ba:      dw     0                  ; wird ausgefuehrt: AC := Sprungbefehl aus ctab
         240    sp
sp:      dw     0                  ; wird ausgefuehrt: Sprung nach cm1, cm2 oder cm3
cm1:     ANWAHL 4500
         dtm    \Ich nehme 1.\
         dz     $wrzl
         211    n1
         220    eins
         000    ccom
cm2:     ANWAHL 4500
         dtm    \Ich nehme 2.\
         dz     $wrzl
         211    n1
         220    zwei
         000    ccom
cm3:     ANWAHL 4500
         dtm    \Ich nehme 3.\
         dz     $wrzl
         211    n1
         220    drei
ccom:    240    n1
         040    rverl              ; negativ: Rechner musste das letzte Holz nehmen
         000    zeige

; ---------------------------------------------------------------------- Spielende
pverl:   211    rw
         210    eins
         240    rw                 ; Rechner hat gewonnen
         ANWAHL 4500
         dtm    \Du hast das letzte Holz genommen. Ich habe gewonnen.\
         dz     $wrzl
         dz     $wrzl
         000    neu
rverl:   211    sw
         210    eins
         240    sw                 ; Spieler hat gewonnen
         ANWAHL 4500
         dtm    \Ich muss das letzte Holz nehmen. Du hast gewonnen.\
         dz     $wrzl
         dz     $wrzl
         000    neu
ende:    ANWAHL 4500               ; Punkt eingegeben
         dtm    \Programm beendet.\
         dz     $wrzl
         020    0                  ; Stopp

; ---------------------------------------------------------------------- Zugtabelle: Sprung nach cm1, cm2 oder cm3 (Index n1, n1 mod 4)
ctab:    000    cm1              ; k=00: Rechner nimmt 1
         000    cm1              ; k=01: Rechner nimmt 1
         000    cm2              ; k=02: Rechner nimmt 2
         000    cm3              ; k=03: Rechner nimmt 3
         000    cm1              ; k=04: Rechner nimmt 1
         000    cm1              ; k=05: Rechner nimmt 1
         000    cm2              ; k=06: Rechner nimmt 2
         000    cm3              ; k=07: Rechner nimmt 3
         000    cm1              ; k=08: Rechner nimmt 1
         000    cm1              ; k=09: Rechner nimmt 1
         000    cm2              ; k=10: Rechner nimmt 2
         000    cm3              ; k=11: Rechner nimmt 3
         000    cm1              ; k=12: Rechner nimmt 1
         000    cm1              ; k=13: Rechner nimmt 1
         000    cm2              ; k=14: Rechner nimmt 2
         000    cm3              ; k=15: Rechner nimmt 3
         000    cm1              ; k=16: Rechner nimmt 1
         000    cm1              ; k=17: Rechner nimmt 1
         000    cm2              ; k=18: Rechner nimmt 2
         000    cm3              ; k=19: Rechner nimmt 3
         000    cm1              ; k=20: Rechner nimmt 1
         000    cm1              ; k=21: Rechner nimmt 1
         000    cm2              ; k=22: Rechner nimmt 2
         000    cm3              ; k=23: Rechner nimmt 3

; ---------------------------------------------------------------------- Patzerliste: 0 = richtig, -1 = Patzer, 1 = Endmarke
flags:   dw     0
         dw     0
         dw     0
         dw     -1
         dw     0
         dw     0
         dw     -1
         dw     0
         dw     0
         dw     0
         dw     -1
         dw     0
         dw     0
         dw     -1
         dw     0
         dw     0
         dw     0
         dw     -1
         dw     0
         dw     0
         dw     1                  ; Endmarke

; ---------------------------------------------------------------------- Eingabetabelle ztab (Index = Eingabeadresse), auf Vielfachem von 0100
         equ100 *
ztab:    dw     0                   ; 00: keine Auswertung
         dw     040000000000        ; 01: Ziffer 1 -> z0
         dw     020000000000        ; 02: Ziffer 2 -> z1
         dw     010000000000        ; 03: Ziffer 3 -> z2
         dw     0                   ; 04: keine Auswertung
         dw     0                   ; 05: keine Auswertung
         dw     0                   ; 06: keine Auswertung
         dw     0                   ; 07: keine Auswertung
         dw     0                   ; 10: keine Auswertung
         dw     0                   ; 11: keine Auswertung
         000    lesen               ; 12: Sprungzeichen, ueberlesen
         dw     0                   ; 13: keine Auswertung
         dw     0                   ; 14: keine Auswertung
         000    lesen               ; 15: Sprungzeichen, ueberlesen
         000    lesen               ; 16: Sprungzeichen, ueberlesen
         dw     0                   ; 17: keine Auswertung
         dw     0                   ; 20: keine Auswertung
         dw     0                   ; 21: keine Auswertung
         dw     0                   ; 22: keine Auswertung
         dw     0                   ; 23: keine Auswertung
         dw     0                   ; 24: keine Auswertung
         dw     0                   ; 25: keine Auswertung
         dw     0                   ; 26: keine Auswertung
         dw     0                   ; 27: keine Auswertung
         dw     0                   ; 30: keine Auswertung
         dw     0                   ; 31: keine Auswertung
         000    lesen               ; 32: Sprungzeichen, ueberlesen
         000    ende                ; 33: Punkt beendet das Spiel
         dw     0                   ; 34: keine Auswertung
         dw     0                   ; 35: keine Auswertung
         dw     0                   ; 36: keine Auswertung
         000    lesen               ; 37: Sprungzeichen, ueberlesen
         000    lesen               ; 40: Sprungzeichen, ueberlesen
         dw     0                   ; 41: keine Auswertung
         dw     0                   ; 42: keine Auswertung
         dw     0                   ; 43: keine Auswertung
         dw     0                   ; 44: keine Auswertung
         dw     0                   ; 45: keine Auswertung
         dw     0                   ; 46: keine Auswertung
         dw     0                   ; 47: keine Auswertung
         dw     0                   ; 50: keine Auswertung
         dw     0                   ; 51: keine Auswertung
         dw     0                   ; 52: keine Auswertung
         dw     0                   ; 53: keine Auswertung
         dw     0                   ; 54: keine Auswertung
         dw     0                   ; 55: keine Auswertung
         dw     0                   ; 56: keine Auswertung
         000    lesen               ; 57: Sprungzeichen, ueberlesen
         000    lesen               ; 60: Sprungzeichen, ueberlesen
         dw     0                   ; 61: keine Auswertung
         dw     0                   ; 62: keine Auswertung
         dw     0                   ; 63: keine Auswertung
         dw     0                   ; 64: keine Auswertung
         dw     0                   ; 65: keine Auswertung
         dw     0                   ; 66: keine Auswertung
         dw     0                   ; 67: keine Auswertung
         dw     0                   ; 70: keine Auswertung
         dw     0                   ; 71: keine Auswertung
         000    lesen               ; 72: Sprungzeichen, ueberlesen
         000    lesen               ; 73: Sprungzeichen, ueberlesen
         dw     0                   ; 74: keine Auswertung
         000    lesen               ; 75: Sprungzeichen, ueberlesen
         dw     0                   ; 76: keine Auswertung
         dw     0                   ; 77: keine Auswertung
         end

; Hand hergeleitet: Eingabe 1 3 2 3 1 1 (Spiel 1) und 1 1 2 3 3 3 (Spiel 2), dann Punkt.
; Spiel 1: Rechner zieht 3, 1, 2, 1 (4. Flag = Patzer, gleicher Zug), 3; n1: 20 19 16 13 12 10 8 5 4 3 0, Spieler nimmt das
;   letzte Holz, Rechner gewinnt (rw = 1).
; Spiel 2: Rechner zieht 3, dann Patzer (Flag 6) mit 1 statt 3, 1, 1, 1 und im letzten Zug (Flag 10, Patzer) 1: n1 20 19 16 15 14
;   12 11 8 7 4 3 0, Rechner nimmt das letzte Holz, Spieler gewinnt (sw = 1).
; Patzer-Zelle fl: der letzte Rechnerzug liest Flag 10 (Index 10 der Liste flags = -1, Patzer); negative Zahlen stehen im Zweierkomplement
;   (Handbuch Abschnitt 3: dw -5 = 77777777773), also -1 = 77777777777 (33 Bit, alle Einsen); das Ende-Spiel am Punkt aendert fl nicht mehr.
; Neues Spiel setzt n1 auf 20 (024000); der Punkt beendet. Zeiger cz: 5 + 6 = 11 Zuege = 211 flags (00000755211) + 11*01000 = 00000770211.
;#PRUEFE-START
; BZ=0725 US=1
; 0007: 00000024000   # n1 nach dem Neustart: 21 Hoelzer minus 1
; 0012: 77777777777   # fl: Flag des letzten Rechnerzugs (Patzer, -1 im Zweierkomplement)
; 0013: 00000001000   # sw: Siege des Spielers
; 0014: 00000001000   # rw: Siege des Rechners
; 0361: 00000770211   # cz: Zeiger nach 11 Rechnerzuegen
;#PRUEFE-ENDE
