; sw_klick_echo.asm - Programm des Mini-Tests mt-0002 (SW1KLICK und MSW1KLICK am Schreibwerk 1)
;
; Zweck:    Liest 8 Zeichen ueber K0 (Schreibwerk 1 in Stellung SW, Zeichen a bis h) und gibt jedes gelesene Zeichen sofort auf K2 (Schreibwerk) wieder aus.
;           Danach Halt. Der Mini-Test tippt das erste Zeichen mit SW1KLICK und die restlichen sieben mit MSW1KLICK und prueft das Echo in der Papierdatei.
; Ablauf:   Eingabecode (Kodetabelle 1, wie in der Tabelle des Makros KAT4EINGABE): a = 021 bis h = 030. Der Befehl 010 ztab liest ein Zeichen und addiert die
;           Tabellenzelle (ztab ODER Eingabecode) zum AC. Die Tabellenzelle enthaelt hier gleich den Ausgabebefehl (030 mit der Ausgabeadresse des Zeichens
;           in KB, kat4-Zeichen mal 8). ; Befehl wird auf eine der Zellen o1 bis o8 gespeichert; nach dem Lesen aller 8 Zeichen wird K2 angewaehlt, die Zeichenlage KB gesetzt (Falle 6) und die
;           Zellen o1 bis o8 laufen nacheinander ab. Waehrend der Eingabe bleibt K0 angewaehlt (Befund 070: nach dem ersten Zeichen auf K2 umzuschalten liess GRAFIK
;           die folgenden Zeichen abweisen, weil der Rechner die Tastatur nur bei K0 und SW liest). Kein Pruefen der Eingabe (Festlegung 11.11.2026).
; Belegt:   0000 bis 0047 (Programm), 0100 (ztab, nur die Zellen 0121 bis 0130 sind belegt).
;#DOK-0001 Echo von 8 Zeichen a bis h ueber K0 auf K2
;#SPEI-0001 0000-0047
;#PROT STUFE=2
;#TROMMEL=LEER
;#TASTENFOLGE H SW=1 G R
; --k0 datei=Test-virtuelleGeraete/T-SW-Eingabe/kat4eingabe_8.txt

ztab:           abs     0100                 ; Anfang der Zeichentabelle (durch 0100 teilbar: ODER wirkt wie Addition)

                start                        ; Zaehlung beginnt bei 0000
                ANWAHL  K2                   ; Schreibwerk anwaehlen
                KB                           ; Zeichenlage Kleinbuchstaben (Falle 6)
                WRZL                         ; Zeilenschaltung (Wagen in definierter Stellung), danach wird K0 angewaehlt
                241     arb                  ; Zeichen 1: AC := 0
                010     ztab                 ; Zeichen 1 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o1                  ; Ausgabebefehl auf die Zelle o1 speichern
                241     arb                  ; Zeichen 2: AC := 0
                010     ztab                 ; Zeichen 2 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o2                  ; Ausgabebefehl auf die Zelle o2 speichern
                241     arb                  ; Zeichen 3: AC := 0
                010     ztab                 ; Zeichen 3 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o3                  ; Ausgabebefehl auf die Zelle o3 speichern
                241     arb                  ; Zeichen 4: AC := 0
                010     ztab                 ; Zeichen 4 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o4                  ; Ausgabebefehl auf die Zelle o4 speichern
                241     arb                  ; Zeichen 5: AC := 0
                010     ztab                 ; Zeichen 5 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o5                  ; Ausgabebefehl auf die Zelle o5 speichern
                241     arb                  ; Zeichen 6: AC := 0
                010     ztab                 ; Zeichen 6 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o6                  ; Ausgabebefehl auf die Zelle o6 speichern
                241     arb                  ; Zeichen 7: AC := 0
                010     ztab                 ; Zeichen 7 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o7                  ; Ausgabebefehl auf die Zelle o7 speichern
                241     arb                  ; Zeichen 8: AC := 0
                010     ztab                 ; Zeichen 8 lesen: AC := Ausgabebefehl aus der Tabelle (ztab ODER Eingabecode)
                240     o8                  ; Ausgabebefehl auf die Zelle o8 speichern
                ANWAHL  K2                   ; Schreibwerk anwaehlen
                KB                           ; Zeichenlage Kleinbuchstaben
o1:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 1 aus
o2:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 2 aus
o3:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 3 aus
o4:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 4 aus
o5:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 5 aus
o6:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 6 aus
o7:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 7 aus
o8:             db      1                    ; Laufzeit: 030 <Ausgabeadresse>, gibt Zeichen 8 aus
                020     0                    ; Halt
arb:            dw      0                    ; Arbeitszelle

                equ     0121                 ; Tabellenzellen der Eingabecodes 021 bis 030
                dw      00000610030          ; 0121: a  030 0610
                dw      00000620030          ; 0122: b  030 0620
                dw      00000430030          ; 0123: c  030 0430
                dw      00000640030          ; 0124: d  030 0640
                dw      00000450030          ; 0125: e  030 0450
                dw      00000460030          ; 0126: f  030 0460
                dw      00000670030          ; 0127: g  030 0670
                dw      00000700030          ; 0130: h  030 0700
ende:           end

; Sollwerte von Hand hergeleitet (Eingabe a b c d e f g h):
;   Zellen: 0000 = 030 04500 (K2), 0001 = dz $inkb, 0002 = dz $wrzl, 0003 = 030 04700 (K0); danach 8 Gruppen zu je 3 Zellen ab 0004 (Gruppe k beginnt auf 0004 + 3 * (k - 1)):
;   241 arb (0047), 010 ztab (0100), 240 ok. Gruppe 1: 0004 bis 0006, Gruppe 8: 0031 bis 0033 (7 * 3 = 25 dezimal = 031 oktal). 0034 = K2, 0035 = KB,
;   o1 bis o8 = 0036 bis 0045, Halt 0046, arb 0047. BZ nach dem Halt = 0047. o1 = a (030 0610), o4 = d (030 0640), o8 = h (030 0700).
;   Ausgabe auf K2: Zeilenschaltung, dann abcdefgh. arb bleibt 0 (241 loescht die Zelle).
;#PRUEFE-START
; BZ=0047
; 0004: 00000047241   # Zeichen 1: 241 arb
; 0005: 00000100010   # Zeichen 1: 010 ztab
; 0006: 00000036240   # Zeichen 1: 240 o1
; 0031: 00000047241   # Zeichen 8: 241 arb
; 0033: 00000045240   # Zeichen 8: 240 o8
; 0034: 00004500030   # K2
; 0035: 00001170030   # dz $inkb
; 0036: 00000610030   # o1: a
; 0041: 00000640030   # o4: d
; 0045: 00000700030   # o8: h
; 0046: 00000000020   # Halt
; 0047: 00000000000   # arb
;#PRUEFE-ENDE
