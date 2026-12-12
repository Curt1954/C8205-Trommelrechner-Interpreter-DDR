; direkt.asm - direkter Testrahmen fuer B 4.4 (Baustein bei Hauptleitadresse 0, Aufruf 025 einspr44 mit V und N im Aufrufwort) - erzeugt von gen/direkt_gen.py, nicht von Hand aendern
; 76 Faelle (23 von Hand, Rest Grenzfaelle und Wiederholung), Schreibwerk-Ausgabe gegen direkt_sw_soll.txt
;#PROT STUFE=1
; --sw-ausgabe Test-virtuelleGeraete/SW-Ausgabe/direkt
                start                    ; Zaehlung beginnt bei 0000
                000     anf_d            ; Zelle 0000: Sprung zum Testrahmen
X:              abs     07700            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
X1:             abs     07701            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw3:            abs     07703            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw0:            abs     07706            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw2:            abs     07707            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw4:            abs     07711            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw5:            abs     07712            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw7:            abs     07713            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw1:            abs     07714            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw6:            abs     07716            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw8:            abs     07731            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
jw9:            abs     07732            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
aw:             abs     07733            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
nsp:            abs     07734            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
it:             abs     07735            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
dfv:            abs     07736            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
ptr:            abs     07737            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
nz:             abs     07743            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
iv:             abs     07744            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
rs:             abs     07746            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
nv:             abs     07753            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
dum:            abs     07754            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
r:              abs     07760            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
lzc:            abs     07767            ; Arbeitszelle im Arbeitsbereich (nie verschoben, nicht in den Bausteinspuren)
                equ     01             ; Code ab Zelle 0001 (Platzierung nach Sektoren)
c_e9:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 9
                equ     04             ; Code ab Zelle 0004 (Platzierung nach Sektoren)
einspr44:       240     rs               ; +44VN: Rückkehrwort 000 <Folgeadresse> sichern
                220     c_e1             ; AC := Adresse der Aufrufzelle (Folgeadresse - 1) im Adreßfeld
                251     0                ; R-Lesebefehl: AC := Aufrufwort 0 V N 7557 025
                240     aw               ; Aufrufwort merken
                200     m_v              ; V * 2^25 ausblenden
                616     z17              ; 17 mal links drehen (Nullspur): V * 2^9, V als Index im Adreßfeld
                240     iv               ; Index V
                211     aw               ; Aufrufwort
                200     m_n              ; N * 2^21 ausblenden
                616     z21              ; 21 mal links drehen (Nullspur): N * 2^9
                210     iv               ; V + N (N steht im AC)
                240     it               ; Index T = V + N (Stellen insgesamt)
p2:             211     iv               ; Index V
                220     c_e2             ; V - 1
                040     v0               ; V = 0: Komma zuerst, keine Leerschritte
                240     nsp              ; V - 1 merken
                211     r1               ; Zahl (Wort = 2 * Z)
                040     negat            ; negativ
                240     r                ; Betrag (bleibt im AC)
                000     thrb             ; Stellenzahl bestimmen (520 über die Schwellenspur; das Blatt lädt 10 - n)
                equ     033             ; Code ab Zelle 0033 (Platzierung nach Sektoren)
cont:           240     lzc              ; führende Nullen (Index)
                211     nsp              ; V - 1
                220     lzc              ; (V - 1) - führende Nullen
                050     sok              ; V - 1 >= führende Nullen: s = führende Nullen
                211     nsp              ; sonst s = V - 1
                240     lzc              ; 
sok:            211     lzc              ; s = Zahl der Leerschritte (bleibt in lzc fuer den Nachlauf)
                210     tb1              ; Tabellenbasis tti addieren
                251     040              ; AC := 000 b(s): Einsprung in die Stufe s (Tabelle JT)
                240     dfv              ; Einsprung 000 b(s) merken (dfv: wird erst am Komma wieder gebraucht)
                211     lzc              ; s
                220     c_e3             ; s - 1
                040     go0              ; s = 0: kein Leerschritt, Sprungzellen patchen
                dw      0320030          ; ERSTES ZEICHEN: Leerschritt (AC bleibt s - 1); das Patchen läuft während der Ausgabe
                240     nz               ; verbleibende Leerschritte (der Zähler muss das Patchen überstehen)
pat:            211     it               ; T
                220     iv               ; N = T - V
                220     c_e4             ; N - 1
                040     p1               ; N = 0: kein Komma, J(V-1) ist J(T-1): nur das Ende patchen
patk:           211     iv               ; Index
                210     tb2              ; Tabellenbasis tti addieren (251 wird beim Laden nicht verschoben)
                251     0                ; AC := 240 jw(i-1) (Tabelle INS; i = 0 und i > 10: dum)
                240     X                ; Speicherbefehl in die Arbeitszelle X (Ausführung dort; Folgezelle X1 enthält das Rückkehrwort)
                211     c_p1             ; Rückkehrziel
                240     X1               ; Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)
                211     wk               ; Patchwort 000 komma_rtn
                000     X                ; ausführen: 240 jw: Sprungzelle patchen
                equ     067             ; Code ab Zelle 0067 (Platzierung nach Sektoren)
negv:           221     r1               ; AC := -Wort
                240     r                ; Betrag
                000     p1               ; V = 0: nur das Ende patchen
                equ     074             ; Code ab Zelle 0074 (Platzierung nach Sektoren)
tb4:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 4
                equ     0100             ; Code ab Zelle 0100 (Platzierung nach Sektoren)
c_e3:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 3
tb8:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 8
                equ     0103             ; Code ab Zelle 0103 (Platzierung nach Sektoren)
we:             000     ende_rtn         ; Patchwort: Sprung zum Ende
c_e5:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 5
                equ     0107             ; Code ab Zelle 0107 (Platzierung nach Sektoren)
c_e7:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 7
                equ     0111             ; Code ab Zelle 0111 (Platzierung nach Sektoren)
tb2:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 2
                equ     0114             ; Code ab Zelle 0114 (Platzierung nach Sektoren)
c_p1:           000     p1               ; Rückkehrziel
                equ     0116             ; Code ab Zelle 0116 (Platzierung nach Sektoren)
wk:             000     komma_rtn        ; Patchwort: Sprung zum Komma
                equ     0121             ; Code ab Zelle 0121 (Platzierung nach Sektoren)
tb3:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 3
                equ     0124             ; Code ab Zelle 0124 (Platzierung nach Sektoren)
vzeich:         211     r1               ; Vorzeichen der Zahl
                040     minus            ; negativ
                dw      0320030          ; Ausgabebefehl Leerschritt (030 $zr)
                000     rs               ; Rücksprung
                equ     0137             ; Code ab Zelle 0137 (Platzierung nach Sektoren)
p4:             000     rs               ; Rücksprung
c_e11:          dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 11
                equ     0143             ; Code ab Zelle 0143 (Platzierung nach Sektoren)
minus:          dw      01000030         ; Ausgabebefehl Minus (030 "-")
                000     rs               ; Rücksprung
tb6:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 6
m_n:            dw      0170000000       ; Maske der Bits 2^21 bis 2^24 (N)
                equ     0150             ; Code ab Zelle 0150 (Platzierung nach Sektoren)
go0:            241     nz               ; s = 0: AC := 0, keine weiteren Leerschritte
                000     pat              ; Sprungzellen patchen
negat:          221     r1               ; AC := -Wort
                240     r                ; Betrag (bleibt im AC)
                000     thrb             ; Stellenzahl bestimmen
                equ     0157             ; Code ab Zelle 0157 (Platzierung nach Sektoren)
tb7:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 7
                equ     0163             ; Code ab Zelle 0163 (Platzierung nach Sektoren)
ende_rtn:       211     r1               ; Vorzeichen der Zahl
                040     minus2           ; negativ
                dw      0320030          ; Ausgabebefehl Leerschritt (030 $zr)
                000     rst              ; Sprungzellen zurücksetzen
np2:            211     it               ; T
                220     iv               ; N = T - V
                210     c_e8             ; N + 1 Stellen bleiben (die letzte vor dem Komma, N hinter dem Komma)
                240     nz               ; 
                211     c_e9             ; Komma hinter einer Null
                240     nv               ; 
                000     nl               ; 
                equ     0202             ; Code ab Zelle 0202 (Platzierung nach Sektoren)
m_v:            dw      03600000000      ; Maske der Bits 2^25 bis 2^28 (V)
                equ     0207             ; Code ab Zelle 0207 (Platzierung nach Sektoren)
nach:           211     lzc              ; s
                220     c_10i            ; s - 10
                040     nn1              ; s < 10: keine Leerschritte hinter d0
                211     iv               ; Z = 0 und V >= 11: hinter d0 noch V - 11 Leerschritte
                220     c_11i            ; V - 11
                240     nsp              ; 
np:             211     nsp              ; 
                220     c_e7             ; einer weniger
                040     np2              ; keiner mehr
                240     nsp              ; 
                dw      0320030          ; Ausgabebefehl Leerschritt
                000     np               ; 
                equ     0224             ; Code ab Zelle 0224 (Platzierung nach Sektoren)
c_11i:          dw      013000           ; 11 im Adreßfeld
nn1:            211     it               ; T
                220     c_10i            ; T - 10 Nullen
                240     nz               ; 
                211     iv               ; V
                220     c_10i            ; V - 10: Nullen bis zum Komma (<= 0: Komma schon gedruckt)
                240     nv               ; 
nl:             dw      0200030          ; Ausgabebefehl Ziffer 0
                211     nz               ; Zähler der Nullen
                220     c_e10            ; eine weniger
                240     nz               ; 
                220     c_e11            ; noch eine übrig?
                040     ende_rtn         ; nein: Ende
                211     nv               ; Zähler bis zum Komma
                220     c_e12            ; einer weniger
                240     nv               ; 
                040     nl               ; schon vorbei
                220     c_e13            ; genau jetzt?
                050     nl               ; noch nicht
                dw      01530030         ; Ausgabebefehl Komma
                000     nl               ; 
go:             211     r                ; Betrag in den AC: Rest für die Kette
                000     dfv              ; Einsprung in die Kette: dfv = 000 b(s)
c_e2:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 2
                equ     0255             ; Code ab Zelle 0255 (Platzierung nach Sektoren)
c_b0:           000     b0               ; Einsprung in die Kette ab Stufe 0
                equ     0262             ; Code ab Zelle 0262 (Platzierung nach Sektoren)
c_p3:           000     p3               ; Rückkehrziel
                equ     0264             ; Code ab Zelle 0264 (Platzierung nach Sektoren)
c_p2b:          000     p2b              ; Rückkehrziel
c_e6:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 6
                equ     0272             ; Code ab Zelle 0272 (Platzierung nach Sektoren)
tb5:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 5
minus2:         dw      01000030         ; Ausgabebefehl Minus (030 "-")
rst:            211     c_p3             ; Rückkehrziel
                240     X1               ; Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)
                211     iv               ; Index
                210     tb5              ; Tabellenbasis tti addieren
                251     0                ; AC := 240 jw(i-1) (Tabelle INS)
                240     X                ; in die Arbeitszelle X
                211     iv               ; Index
                210     tb6              ; Tabellenbasis tti addieren
                251     040              ; AC := Anfangswert der Sprungzelle (Tabelle JT)
                000     X                ; ausführen: Sprungzelle zurücksetzen
                equ     0310             ; Code ab Zelle 0310 (Platzierung nach Sektoren)
c_10i:          dw      012000           ; 10 im Adreßfeld
                equ     0314             ; Code ab Zelle 0314 (Platzierung nach Sektoren)
p3:             211     c_p4             ; Rückkehrziel
                240     X1               ; Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)
                211     it               ; Index
                210     tb7              ; Tabellenbasis tti addieren
                251     0                ; AC := 240 jw(i-1) (Tabelle INS)
                240     X                ; in die Arbeitszelle X
                211     it               ; Index
                210     tb8              ; Tabellenbasis tti addieren
                251     040              ; AC := Anfangswert der Sprungzelle (Tabelle JT)
                000     X                ; ausführen: Sprungzelle zurücksetzen
p1:             211     it               ; Index
                210     tb3              ; Tabellenbasis tti addieren (251 wird beim Laden nicht verschoben)
                251     0                ; AC := 240 jw(i-1) (Tabelle INS; i = 0 und i > 10: dum)
                240     X                ; Speicherbefehl in die Arbeitszelle X (Ausführung dort; Folgezelle X1 enthält das Rückkehrwort)
                211     c_p2b            ; Rückkehrziel
                240     X1               ; Rückkehrwort direkt in X1 (Ausführung: 240 jw in X, dann 000 Rückkehr in X1)
                211     we               ; Patchwort 000 ende_rtn
                000     X                ; ausführen: 240 jw: Sprungzelle patchen
                equ     0340             ; Code ab Zelle 0340 (Platzierung nach Sektoren)
c_e8:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 8
                equ     0346             ; Code ab Zelle 0346 (Platzierung nach Sektoren)
c_e4:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 4
                equ     0354             ; Code ab Zelle 0354 (Platzierung nach Sektoren)
c_e1:           dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 1
v0:             211     it               ; V = 0: T = N
                220     c_e6             ; T - 1
                040     vzeich           ; T = 0: nur das Vorzeichen
                241     lzc              ; s = 0, AC := 0
                dw      01530030         ; ERSTES ZEICHEN: Ausgabebefehl Komma (T > 0, also N > 0)
                240     nz               ; keine Leerschritte
                211     c_b0             ; Einsprung 000 b0
                240     dfv              ; merken
                211     r1               ; Zahl (Wort = 2 * Z)
                040     negv             ; negativ
                240     r                ; Betrag
                000     p1               ; V = 0: kein Komma-Patch, nur das Ende patchen, danach über p2b und go in die Kette ab Stufe 0
                equ     0372             ; Code ab Zelle 0372 (Platzierung nach Sektoren)
c_e12:          dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 12
                equ     0374             ; Code ab Zelle 0374 (Platzierung nach Sektoren)
tb1:            000     tti              ; Tabellenbasis tti (K2 = 1), Kopie 1
                equ     0376             ; Code ab Zelle 0376 (Platzierung nach Sektoren)
c_e13:          dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 13
                equ     0400             ; Code ab Zelle 0400 (Platzierung nach Sektoren)
komma_rtn:      dw      01530030         ; Ausgabebefehl Komma (AC bleibt der Rest)
                240     r                ; Rest retten (r wird nach dem Anlauf nicht mehr gebraucht)
                211     iv               ; Index V
                210     tb4              ; Tabellenbasis tti addieren
                251     040              ; AC := Anfangswert von J(V-1) = 000 b(V) (Tabelle JT)
                240     dfv              ; merken
                211     r                ; Rest
                000     dfv              ; weiter mit der nächsten Stufe
                equ     0411             ; Code ab Zelle 0411 (Platzierung nach Sektoren)
p2b:            211     nz               ; verbleibende Leerschritte (Zähler in der Schleife im AC: 4 statt 6 Befehle je Leerschritt)
sl:             220     c_e5             ; einer weniger
                040     go               ; keiner mehr
                dw      0320030          ; Ausgabebefehl Leerschritt (AC bleibt der Zähler)
                000     sl               ; 
                equ     0420             ; Code ab Zelle 0420 (Platzierung nach Sektoren)
c_e10:          dw      01000            ; Adresseneinheit (1 im Adreßfeld), Kopie 10
                equ     0424             ; Code ab Zelle 0424 (Platzierung nach Sektoren)
c_p4:           000     p4               ; Rückkehrziel
                equ     0440             ; Stufenkette (7 Spuren)
                equ     0440             ; Adresse 0440
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 6 von 11)
t0:             dwf     2000000000                     ; Konstante 2p der Stufe 0 (Wort = 4 * 10^9)
                equ     0443             ; Adresse 0443
a0:             dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 0 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 5 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 10 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 4 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 9 von 11)
                equ     0452             ; Adresse 0452
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 3 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 8 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 2 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 7 von 11)
t1:             dwf     200000000                      ; Konstante 2p der Stufe 1 (Wort = 4 * 10^8)
                equ     0460             ; Adresse 0460
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 1 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 6 von 11)
a1:             dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 0 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 5 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 10 von 11)
                equ     0467             ; Adresse 0467
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 4 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 9 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 3 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 8 von 11)
                equ     0475             ; Adresse 0475
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 2 von 11)
                dwf     1000000000                     ; Potenz 2 * 10^9 (Stufe 0, Fenster A, Zelle 7 von 11)
                dwf     100000000                      ; Potenz 2 * 10^8 (Stufe 1, Fenster B, Zelle 1 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 6 von 11)
t2:             dwf     20000000                       ; Konstante 2p der Stufe 2 (Wort = 4 * 10^7)
                equ     0503             ; Adresse 0503
a2:             dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 0 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 5 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 10 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 4 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 9 von 11)
                equ     0512             ; Adresse 0512
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 3 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 8 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 2 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 7 von 11)
t3:             dwf     2000000                        ; Konstante 2p der Stufe 3 (Wort = 4 * 10^6)
                equ     0520             ; Adresse 0520
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 1 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 6 von 11)
a3:             dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 0 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 5 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 10 von 11)
                equ     0527             ; Adresse 0527
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 4 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 9 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 3 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 8 von 11)
                equ     0535             ; Adresse 0535
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 2 von 11)
                dwf     10000000                       ; Potenz 2 * 10^7 (Stufe 2, Fenster A, Zelle 7 von 11)
                dwf     1000000                        ; Potenz 2 * 10^6 (Stufe 3, Fenster B, Zelle 1 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 6 von 11)
t4:             dwf     200000                         ; Konstante 2p der Stufe 4 (Wort = 4 * 10^5)
                equ     0543             ; Adresse 0543
a4:             dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 0 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 5 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 10 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 4 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 9 von 11)
                equ     0552             ; Adresse 0552
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 3 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 8 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 2 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 7 von 11)
t5:             dwf     20000                          ; Konstante 2p der Stufe 5 (Wort = 4 * 10^4)
                equ     0560             ; Adresse 0560
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 1 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 6 von 11)
a5:             dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 0 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 5 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 10 von 11)
                equ     0567             ; Adresse 0567
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 4 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 9 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 3 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 8 von 11)
                equ     0575             ; Adresse 0575
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 2 von 11)
                dwf     100000                         ; Potenz 2 * 10^5 (Stufe 4, Fenster A, Zelle 7 von 11)
                dwf     10000                          ; Potenz 2 * 10^4 (Stufe 5, Fenster B, Zelle 1 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 6 von 11)
t6:             dwf     2000                           ; Konstante 2p der Stufe 6 (Wort = 4 * 10^3)
                equ     0603             ; Adresse 0603
a6:             dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 0 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 5 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 10 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 4 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 9 von 11)
                equ     0612             ; Adresse 0612
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 3 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 8 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 2 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 7 von 11)
t7:             dwf     200                            ; Konstante 2p der Stufe 7 (Wort = 4 * 10^2)
                equ     0620             ; Adresse 0620
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 1 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 6 von 11)
a7:             dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 0 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 5 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 10 von 11)
                equ     0627             ; Adresse 0627
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 4 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 9 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 3 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 8 von 11)
                equ     0635             ; Adresse 0635
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 2 von 11)
                dwf     1000                           ; Potenz 2 * 10^3 (Stufe 6, Fenster A, Zelle 7 von 11)
                dwf     100                            ; Potenz 2 * 10^2 (Stufe 7, Fenster B, Zelle 1 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 6 von 11)
t8:             dwf     20                             ; Konstante 2p der Stufe 8 (Wort = 4 * 10^1)
                equ     0643             ; Adresse 0643
a8:             dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 0 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 5 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 10 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 4 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 9 von 11)
                equ     0652             ; Adresse 0652
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 3 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 8 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 2 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 7 von 11)
t9:             dwf     2                              ; Konstante 2p der Stufe 9 (Wort = 4 * 10^0)
                equ     0660             ; Adresse 0660
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 1 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 6 von 11)
a9:             dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 0 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 5 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 10 von 11)
                equ     0667             ; Adresse 0667
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 4 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 9 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 3 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 8 von 11)
                equ     0675             ; Adresse 0675
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 2 von 11)
                dwf     10                             ; Potenz 2 * 10^1 (Stufe 8, Fenster A, Zelle 7 von 11)
                dwf     1                              ; Potenz 2 * 10^0 (Stufe 9, Fenster B, Zelle 1 von 11)
b8:             520     a8                             ; Stufe 8: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t8                             ; Rest herstellen: AC := AC + 2p
j8:             000     jw8                            ; J8: Sprung zur Stufe 9 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      020030                         ; Blatt Ziffer 2: 030 <Ziffer> (Sektor 4, Position 20)
                dw      070030                         ; Blatt Ziffer 7: 030 <Ziffer> (Sektor 5, Position 25)
b4:             520     a4                             ; Stufe 4: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t4                             ; Rest herstellen: AC := AC + 2p
j4:             000     jw4                            ; J4: Sprung zur Stufe 5 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      0200030                        ; Blatt Ziffer 0: 030 <Ziffer> (Sektor 10, Position 18)
                dw      0250030                        ; Blatt Ziffer 5: 030 <Ziffer> (Sektor 11, Position 23)
b0:             520     a0                             ; Stufe 0: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t0                             ; Rest herstellen: AC := AC + 2p
j0:             000     jw0                            ; J0: Sprung zur Stufe 1 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0721             ; Adresse 0721
                dw      0230030                        ; Blatt Ziffer 3: 030 <Ziffer> (Sektor 17, Position 21)
                dw      0100030                        ; Blatt Ziffer 8: 030 <Ziffer> (Sektor 18, Position 26)
b6:             520     a6                             ; Stufe 6: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t6                             ; Rest herstellen: AC := AC + 2p
j6:             000     jw6                            ; J6: Sprung zur Stufe 7 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      010030                         ; Blatt Ziffer 1: 030 <Ziffer> (Sektor 23, Position 19)
                dw      0260030                        ; Blatt Ziffer 6: 030 <Ziffer> (Sektor 24, Position 24)
b2:             520     a2                             ; Stufe 2: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t2                             ; Rest herstellen: AC := AC + 2p
j2:             000     jw2                            ; J2: Sprung zur Stufe 3 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0736             ; Adresse 0736
                dw      040030                         ; Blatt Ziffer 4: 030 <Ziffer> (Sektor 30, Position 22)
                dw      0310030                        ; Blatt Ziffer 9: 030 <Ziffer> (Sektor 31, Position 27)
                dw      0230030                        ; Blatt Ziffer 3: 030 <Ziffer> (Sektor 0, Position 0)
                dw      0100030                        ; Blatt Ziffer 8: 030 <Ziffer> (Sektor 1, Position 5)
b7:             520     a7                             ; Stufe 7: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t7                             ; Rest herstellen: AC := AC + 2p
j7:             000     jw7                            ; J7: Sprung zur Stufe 8 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      010030                         ; Blatt Ziffer 1: 030 <Ziffer> (Sektor 6, Position 30)
                dw      0260030                        ; Blatt Ziffer 6: 030 <Ziffer> (Sektor 7, Position 3)
b3:             520     a3                             ; Stufe 3: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t3                             ; Rest herstellen: AC := AC + 2p
j3:             000     jw3                            ; J3: Sprung zur Stufe 4 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     0755             ; Adresse 0755
                dw      040030                         ; Blatt Ziffer 4: 030 <Ziffer> (Sektor 13, Position 1)
                dw      0310030                        ; Blatt Ziffer 9: 030 <Ziffer> (Sektor 14, Position 6)
b9:             520     a9                             ; Stufe 9: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t9                             ; Rest herstellen: AC := AC + 2p
j9:             000     jw9                            ; J9: Sprung zum Ende (Anfangswert)
                dw      020030                         ; Blatt Ziffer 2: 030 <Ziffer> (Sektor 19, Position 31)
                dw      070030                         ; Blatt Ziffer 7: 030 <Ziffer> (Sektor 20, Position 4)
b5:             520     a5                             ; Stufe 5: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t5                             ; Rest herstellen: AC := AC + 2p
j5:             000     jw5                            ; J5: Sprung zur Stufe 6 (Anfangswert; wird fuer Komma und Ende gepatcht)
                dw      0200030                        ; Blatt Ziffer 0: 030 <Ziffer> (Sektor 25, Position 29)
                dw      0250030                        ; Blatt Ziffer 5: 030 <Ziffer> (Sektor 26, Position 2)
b1:             520     a1                             ; Stufe 1: AC := Rest - (d+2) * p, Blatt nach d+3 Zellen
                dw      0                              ; wird uebersprungen (frei)
                210     t1                             ; Rest herstellen: AC := AC + 2p
j1:             000     jw1                            ; J1: Sprung zur Stufe 2 (Anfangswert; wird fuer Komma und Ende gepatcht)
                equ     01000             ; Tabelle INS: Speicherbefehl 240 J(i-1), i = 0 bis 31 (i = 0 und i > 10: Ersatzzelle dum)
tti:            240     dum              ; INS(0)
                240     jw0              ; INS(1)
                240     jw1              ; INS(2)
                240     jw2              ; INS(3)
                240     jw3              ; INS(4)
                240     jw4              ; INS(5)
                240     jw5              ; INS(6)
                240     jw6              ; INS(7)
                240     jw7              ; INS(8)
                240     jw8              ; INS(9)
                240     jw9              ; INS(10)
                240     dum              ; INS(11)
                240     dum              ; INS(12)
                240     dum              ; INS(13)
                240     dum              ; INS(14)
                240     dum              ; INS(15)
                240     dum              ; INS(16)
                240     dum              ; INS(17)
                240     dum              ; INS(18)
                240     dum              ; INS(19)
                240     dum              ; INS(20)
                240     dum              ; INS(21)
                240     dum              ; INS(22)
                240     dum              ; INS(23)
                240     dum              ; INS(24)
                240     dum              ; INS(25)
                240     dum              ; INS(26)
                240     dum              ; INS(27)
                240     dum              ; INS(28)
                240     dum              ; INS(29)
                240     dum              ; INS(30)
                240     dum              ; INS(31)
                equ     01040             ; Tabelle JT: Anfangswerte der Sprungzellen 000 b(i), i = 0 bis 15 (i >= 10: Nachlauf)
ttj:            000     b0               ; JT(0)
jt1:            000     b1               ; JT(1)
jt2:            000     b2               ; JT(2)
jt3:            000     b3               ; JT(3)
jt4:            000     b4               ; JT(4)
jt5:            000     b5               ; JT(5)
jt6:            000     b6               ; JT(6)
jt7:            000     b7               ; JT(7)
jt8:            000     b8               ; JT(8)
jt9:            000     b9               ; JT(9)
jt10:           000     nach             ; JT(10)
                000     nach             ; JT(11)
                000     nach             ; JT(12)
                000     nach             ; JT(13)
                000     nach             ; JT(14)
                000     nach             ; JT(15)
                equ     01100             ; Nullspur mit Schwellenspur (Positionen 0 bis 10) und Nullzellen (Positionen 11 bis 31)
thr:            dwf     1                ; Schwelle t(1): Summe bis hier 2 * 10^0
                dwf     90000            ; Schwelle t(6): Summe bis hier 2 * 10^5
                dwf     1200000000       ; Schwelle t(11): Summe bis hier 2 * 10^10
z17:            dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur), Position 15: 17 Drehungen
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dwf     900              ; Schwelle t(4): Summe bis hier 2 * 10^3
                dwf     90000000         ; Schwelle t(9): Summe bis hier 2 * 10^8
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dwf     9                ; Schwelle t(2): Summe bis hier 2 * 10^1
                dwf     900000           ; Schwelle t(7): Summe bis hier 2 * 10^6
z21:            dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur), Position 11: 21 Drehungen
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dwf     9000             ; Schwelle t(5): Summe bis hier 2 * 10^4
                dwf     900000000        ; Schwelle t(10): Summe bis hier 2 * 10^9
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dwf     90               ; Schwelle t(3): Summe bis hier 2 * 10^2
                dwf     9000000          ; Schwelle t(8): Summe bis hier 2 * 10^7
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                dw      0                ; Nullzelle (Drehbefehl 616 über die Nullspur)
                equ     01140             ; Blattspur der Schwellenspur
kz0:            dw      012000           ; Konstante: 10 führende Nullen im Adreßfeld
                211     kz2              ; Blatt n = 2 Stellen: AC := 8 führende Nullen
                211     kz7              ; Blatt n = 7 Stellen: AC := 3 führende Nullen
kz1:            dw      011000           ; Konstante: 9 führende Nullen im Adreßfeld
kz2:            dw      010000           ; Konstante: 8 führende Nullen im Adreßfeld
kz3:            dw      07000            ; Konstante: 7 führende Nullen im Adreßfeld
kz4:            dw      06000            ; Konstante: 6 führende Nullen im Adreßfeld
                211     kz0              ; Blatt n = 0 Stellen: AC := 10 führende Nullen
                211     kz5              ; Blatt n = 5 Stellen: AC := 5 führende Nullen
                211     kz10             ; Blatt n = 10 Stellen: AC := 0 führende Nullen
kz5:            dw      05000            ; Konstante: 5 führende Nullen im Adreßfeld
kz6:            dw      04000            ; Konstante: 4 führende Nullen im Adreßfeld
kz7:            dw      03000            ; Konstante: 3 führende Nullen im Adreßfeld
kz8:            dw      02000            ; Konstante: 2 führende Nullen im Adreßfeld
                211     kz3              ; Blatt n = 3 Stellen: AC := 7 führende Nullen
                211     kz8              ; Blatt n = 8 Stellen: AC := 2 führende Nullen
kz9:            dw      01000            ; Konstante: 1 führende Nullen im Adreßfeld
kz10:           dw      00               ; Konstante: 0 führende Nullen im Adreßfeld
                dw      0                ; frei
                dw      0                ; frei
                211     kz1              ; Blatt n = 1 Stellen: AC := 9 führende Nullen
                211     kz6              ; Blatt n = 6 Stellen: AC := 4 führende Nullen
                dw      0                ; frei
                dw      0                ; frei
                dw      0                ; frei
                dw      0                ; frei
                dw      0                ; frei
                211     kz4              ; Blatt n = 4 Stellen: AC := 6 führende Nullen
                211     kz9              ; Blatt n = 9 Stellen: AC := 1 führende Nullen
thrb:           520     thr              ; Stellenzahl: AC := Betrag - (n+2) Schwellen, Blatt auf Position 3 + n der Spur dieser Zelle + 1
                dw      0                ; wird von 520 übersprungen
                000     cont             ; hinter dem Blatt: weiter im Code
                equ     01200            ; Testrahmen hinter dem Baustein (mit der Platzierung reicht B 4.4 bis 01177)
r1:             abs     07773            ; R1, Uebergabezelle der Zahl
anf_d:          030     04500            ; K2 (Schreibwerk) anwaehlen
                211     cx1_d            ; 000 ptr: Rueckkehr der Arbeitszelle X (wie init_44 beim Laden)
                240     X1               ; dauerhaft in X1
                211     jt1             ; Anfangswert 000 b(1) der Sprungzelle jw0
                240     jw0             ; dauerhaft in die Arbeitszelle jw0
                211     jt2             ; Anfangswert 000 b(2) der Sprungzelle jw1
                240     jw1             ; dauerhaft in die Arbeitszelle jw1
                211     jt3             ; Anfangswert 000 b(3) der Sprungzelle jw2
                240     jw2             ; dauerhaft in die Arbeitszelle jw2
                211     jt4             ; Anfangswert 000 b(4) der Sprungzelle jw3
                240     jw3             ; dauerhaft in die Arbeitszelle jw3
                211     jt5             ; Anfangswert 000 b(5) der Sprungzelle jw4
                240     jw4             ; dauerhaft in die Arbeitszelle jw4
                211     jt6             ; Anfangswert 000 b(6) der Sprungzelle jw5
                240     jw5             ; dauerhaft in die Arbeitszelle jw5
                211     jt7             ; Anfangswert 000 b(7) der Sprungzelle jw6
                240     jw6             ; dauerhaft in die Arbeitszelle jw6
                211     jt8             ; Anfangswert 000 b(8) der Sprungzelle jw7
                240     jw7             ; dauerhaft in die Arbeitszelle jw7
                211     jt9             ; Anfangswert 000 b(9) der Sprungzelle jw8
                240     jw8             ; dauerhaft in die Arbeitszelle jw8
                211     jt10             ; Anfangswert 000 b(10) der Sprungzelle jw9
                240     jw9             ; dauerhaft in die Arbeitszelle jw9
                211     zz0             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0620004025   ; Aufrufwort 0 V=3 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz1             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0410004025   ; Aufrufwort 0 V=2 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz2             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0640004025   ; Aufrufwort 0 V=3 N=4 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz3             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0200004025   ; Aufrufwort 0 V=1 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz4             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0600004025   ; Aufrufwort 0 V=3 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz5             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0620004025   ; Aufrufwort 0 V=3 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz6             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      04025   ; Aufrufwort 0 V=0 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz7             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      04025   ; Aufrufwort 0 V=0 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz8             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      030004025   ; Aufrufwort 0 V=0 N=3 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz9             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz10             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz11             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      01250004025   ; Aufrufwort 0 V=5 N=5 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz12             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz13             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      01460004025   ; Aufrufwort 0 V=6 N=6 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz14             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02200004025   ; Aufrufwort 0 V=9 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz15             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      01050004025   ; Aufrufwort 0 V=4 N=5 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz16             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      020004025   ; Aufrufwort 0 V=0 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz17             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz18             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0210004025   ; Aufrufwort 0 V=1 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz19             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz20             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz21             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0310004025   ; Aufrufwort 0 V=1 N=9 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz22             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0420004025   ; Aufrufwort 0 V=2 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz23             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03000004025   ; Aufrufwort 0 V=12 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz24             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03000004025   ; Aufrufwort 0 V=12 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz25             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02620004025   ; Aufrufwort 0 V=11 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz26             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02620004025   ; Aufrufwort 0 V=11 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz27             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03030004025   ; Aufrufwort 0 V=12 N=3 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz28             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02450004025   ; Aufrufwort 0 V=10 N=5 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz29             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03770004025   ; Aufrufwort 0 V=15 N=15 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz30             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0140004025   ; Aufrufwort 0 V=0 N=12 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz31             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0200004025   ; Aufrufwort 0 V=1 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz32             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz33             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0600004025   ; Aufrufwort 0 V=3 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz34             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0210004025   ; Aufrufwort 0 V=1 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz35             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz36             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz37             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz38             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz39             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0670004025   ; Aufrufwort 0 V=3 N=7 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz40             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0500004025   ; Aufrufwort 0 V=2 N=8 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz41             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0170004025   ; Aufrufwort 0 V=0 N=15 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz42             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03600004025   ; Aufrufwort 0 V=15 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz43             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0370004025   ; Aufrufwort 0 V=1 N=15 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz44             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      010004025   ; Aufrufwort 0 V=0 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz45             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0400004025   ; Aufrufwort 0 V=2 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz46             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      010004025   ; Aufrufwort 0 V=0 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz47             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0120004025   ; Aufrufwort 0 V=0 N=10 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz48             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02600004025   ; Aufrufwort 0 V=11 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz49             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03210004025   ; Aufrufwort 0 V=13 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz50             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03410004025   ; Aufrufwort 0 V=14 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz51             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0600004025   ; Aufrufwort 0 V=3 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz52             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0420004025   ; Aufrufwort 0 V=2 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz53             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0210004025   ; Aufrufwort 0 V=1 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz54             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0210004025   ; Aufrufwort 0 V=1 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz55             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02200004025   ; Aufrufwort 0 V=9 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz56             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0200004025   ; Aufrufwort 0 V=1 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz57             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0420004025   ; Aufrufwort 0 V=2 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz58             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz59             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0210004025   ; Aufrufwort 0 V=1 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz60             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz61             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02200004025   ; Aufrufwort 0 V=9 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz62             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz63             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02620004025   ; Aufrufwort 0 V=11 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz64             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0620004025   ; Aufrufwort 0 V=3 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz65             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz66             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      04025   ; Aufrufwort 0 V=0 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz67             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      02400004025   ; Aufrufwort 0 V=10 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz68             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03000004025   ; Aufrufwort 0 V=12 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz69             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0140004025   ; Aufrufwort 0 V=0 N=12 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz70             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03030004025   ; Aufrufwort 0 V=12 N=3 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz71             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      020004025   ; Aufrufwort 0 V=0 N=2 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz72             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03000004025   ; Aufrufwort 0 V=12 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz73             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03210004025   ; Aufrufwort 0 V=13 N=1 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz74             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      03770004025   ; Aufrufwort 0 V=15 N=15 einspr44 025
                030     02720            ; Zeilenschaltung
                211     zz75             ; AC := Zahl (Wort = 2 * Z)
                240     r1               ; R1 := Zahl
                dw      0600004025   ; Aufrufwort 0 V=3 N=0 einspr44 025
                030     02720            ; Zeilenschaltung
                020     0                ; Stopp
cx1_d:          000     ptr              ; Inhalt von X1
zz0:            dw      077367112420   ; Z = -34715000
zz1:            dw      077367112420   ; Z = -34715000
zz2:            dw      03456752700   ; Z = 241036000
zz3:            dw      00   ; Z = 0
zz4:            dw      00   ; Z = 0
zz5:            dw      00   ; Z = 0
zz6:            dw      00   ; Z = 0
zz7:            dw      016   ; Z = 7
zz8:            dw      022313002644   ; Z = 1234567890
zz9:            dw      037777777776   ; Z = 2147483647
zz10:            dw      040000000002   ; Z = -2147483647
zz11:            dw      037777777776   ; Z = 2147483647
zz12:            dw      077777777766   ; Z = -5
zz13:            dw      0366   ; Z = 123
zz14:            dw      01374357330   ; Z = 100200300
zz15:            dw      076403420450   ; Z = -100200300
zz16:            dw      012   ; Z = 5
zz17:            dw      016715312000   ; Z = 1000000000
zz18:            dw      077777777776   ; Z = -1
zz19:            dw      0306   ; Z = 99
zz20:            dw      07502202   ; Z = 1000001
zz21:            dw      035632624000   ; Z = 2000000000
zz22:            dw      01660336620   ; Z = 123789000
zz23:            dw      00   ; Z = 0
zz24:            dw      012   ; Z = 5
zz25:            dw      012   ; Z = 5
zz26:            dw      00   ; Z = 0
zz27:            dw      00   ; Z = 0
zz28:            dw      01655715052   ; Z = 123456789
zz29:            dw      077777777756   ; Z = -9
zz30:            dw      02   ; Z = 1
zz31:            dw      016   ; Z = 7
zz32:            dw      00   ; Z = 0
zz33:            dw      037777777776   ; Z = 2147483647
zz34:            dw      037777777776   ; Z = 2147483647
zz35:            dw      077777777776   ; Z = -1
zz36:            dw      016715311776   ; Z = 999999999
zz37:            dw      024   ; Z = 10
zz38:            dw      0310   ; Z = 100
zz39:            dw      06   ; Z = 3
zz40:            dw      077777777772   ; Z = -3
zz41:            dw      020   ; Z = 8
zz42:            dw      00   ; Z = 0
zz43:            dw      00   ; Z = 0
zz44:            dw      00   ; Z = 0
zz45:            dw      030   ; Z = 12
zz46:            dw      030   ; Z = 12
zz47:            dw      040000000002   ; Z = -2147483647
zz48:            dw      0202   ; Z = 65
zz49:            dw      0202   ; Z = 65
zz50:            dw      00   ; Z = 0
zz51:            dw      040000000002   ; Z = -2147483647
zz52:            dw      076117441160   ; Z = -123789000
zz53:            dw      035632623776   ; Z = 1999999999
zz54:            dw      042145154002   ; Z = -1999999999
zz55:            dw      016715311776   ; Z = 999999999
zz56:            dw      00   ; Z = 0
zz57:            dw      01660336620   ; Z = 123789000
zz58:            dw      077777777766   ; Z = -5
zz59:            dw      037777777776   ; Z = 2147483647
zz60:            dw      040000000002   ; Z = -2147483647
zz61:            dw      01374357330   ; Z = 100200300
zz62:            dw      00   ; Z = 0
zz63:            dw      012   ; Z = 5
zz64:            dw      077367112420   ; Z = -34715000
zz65:            dw      016715312000   ; Z = 1000000000
zz66:            dw      00   ; Z = 0
zz67:            dw      016715311776   ; Z = 999999999
zz68:            dw      00   ; Z = 0
zz69:            dw      02   ; Z = 1
zz70:            dw      00   ; Z = 0
zz71:            dw      012   ; Z = 5
zz72:            dw      012   ; Z = 5
zz73:            dw      0202   ; Z = 65
zz74:            dw      077777777756   ; Z = -9
zz75:            dw      040000000002   ; Z = -2147483647
ende:           end

;#PRUEFE-START
; US=1
; --pruefe-sw-ausgabe Assembler/BIS-Bausteine/Bst4.4/direkt/direkt_sw_soll.txt
;#PRUEFE-ENDE
