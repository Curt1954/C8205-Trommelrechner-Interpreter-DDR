; fk_math_op.asm  --  Projekt_Festkomma: Festkomma-Grundrechenarten (ganze FIPS-Festkommazahl, Format dwf) fk_add, fk_sub, fk_mul, fk_div
; ERZEUGT von Assembler/Projekt_Festkomma/gen/fk_math_op_gen.py (Aenderungen nur dort; .py und .asm zusammen liefern).
; Stand 17.11.2026 (auf die ganze FIPS-Festkommazahl umgestellt). Siehe Datei aufgabe.
; Analog zu Projekt_Gleitkomma/gk_math_op.asm: die vier UP kommen aus dem Makro FK_MATH (Assembler/Sourcecode/c82ass.makros), hier stehen nur die Aufrufe und das Testhauptprogramm.
;
; Format dwf (Assemblerdokumentation 3.3.6; Aufbau: Datenstruktur-Datei, Abschnitt FIPS-Festkommazahl, BIS 1.2 Abb. Z3): ganze Zahl Z, Komma hinter z31, z32 frei, Wort = 2 * Z + z32, negativ im Zweierkomplement (33 Bit), |Z| <= 2^31 - 1.
; z32 (in der Abbildung Stern) ist die Kommastelle (Wert 1/2): sie wird beim Rechnen einfach mitgenommen und erst bei der Ausgabe zum Runden benutzt (Angabe des Inhabers 14.11.2026). Wert = Wort / 2.
; Aufruf:  R1 (Zelle 7773) und R2 (Zelle 7776) laden, dann  025 fk_add | fk_sub | fk_mul | fk_div ;  Ergebnis im AC (dwf-Wort), R1 und R2 bleiben unveraendert.
;   fk_add: R1 + R2   fk_sub: R1 - R2   fk_mul: R1 * R2   fk_div: R1 / R2.  Die Rueckkehr laeuft ueber die gemeinsame Zelle fkm_rueck (Festlegung 010).
;   Die UP rufen kein weiteres UP auf (unterste Ebene, Festlegung 031). Zerstoert: AC und eigene Arbeitszellen. Die Arbeitsspur 7640 bis 7677 und R3 bleiben unberuehrt.
; ANNAHMEN (offen, bitte bestaetigen):
;   D1 Ueberlauf (Ergebnis als Wort ausserhalb -2^32 bis 2^32 - 1): bei fk_add und fk_sub sowie bei fk_mul und fk_div, wenn der Betrag des Ergebnisses 2^32 erreicht, erzeugt die Maschine selbst den Ueberlauf (FUE, Halt beim naechsten Befehl).
;   D2 Division durch 0 (auch 0/0): kuenstlicher Ueberlauf (AC := 2^32-1, + 1, Halt beim naechsten Befehl) wie bei gk_div (A4).
;   D3 Ergebnis bis z32: fk_mul Wort = Betrag a * Betrag b / 2, fk_div Wort = Betrag a * 2 / Betrag b, jeweils auf ein ganzes Wort abgeschnitten (Betrag, dann Vorzeichen); bei z32 = 0 der Eingaben ist fk_mul exakt,
;      bei fk_div ist z32 die erste Kommastelle des Quotienten (abgeschnitten), die Ausgabe rundet damit einmal richtig. Die Ergebnisse stimmen bitgenau mit der exakten Ganzzahlrechnung ueberein (Sollwerte der Tests).
;   D4 0 * b, a * 0 und 0 / b ergeben 0 (auch mit dem Operanden Z = -2^31). D5 Der Operand Z = -2^31 (Wort 040000000000) ist bei fk_mul und fk_div (ausser mit 0) ein Ueberlauf (Datenstruktur-Datei); mit fk_add und fk_sub ist er rechenbar.
; VERFAHREN: Addition und Subtraktion: ein Befehl (210, 220).  Multiplikation und Division: Betraege und Vorzeichenmerker sg; die Faelle 0 vorab;
;   Multiplikation: Wort = a * (b / 2) + (unterstes Bit von b) * (a / 2) (Betraege, ganzzahlig): Schieben (Befehl 213) und Addieren ueber die Bits von b / 2; a wird nur verdoppelt, solange noch Bits folgen;
;   Division: 33 Schritte bitweise ueber die 32 Bits von a und ein angehaengtes Bit 0 (Betrag von 2 a / b; t = b - r - d; r >= t: Bit 1, r := r - t; sonst Bit 0, r := 2r + d; so bleibt jeder Wert unter 2^32); Ergebnis dann mit Vorzeichen.
; Testhauptprogramm ab relativ 02000: Aufgabenliste jobs (je Aufgabe 3 Zellen: Aufrufbefehl 025 fk_xxx, a, b; ab 02400, 109 Aufgaben, nach Operationen add, sub, mul, div),
;   Ergebnisse in derselben Reihenfolge ab 03200 (eine Zelle je Aufgabe). Die letzte Aufgabe a / 0 (a = 2^30, Z = 2^29) beendet den Lauf mit dem kuenstlichen Ueberlauf in fk_div (Halt).
;#TROMMEL=LEER
;#PROT STUFE=2
;#BZ=1777
;#TASTENFOLGE H M+ E M- R
; Test: Tastenfolge H M+ E M- R (E zaehlt 1 dazu: Start bei 02000).

; ===== UP fk_add, fk_sub, fk_mul, fk_div (ganze FIPS-Festkommazahl, dwf) als ein gemeinsames Makro FK_MATH (Assembler/Sourcecode/c82ass.makros, Beschreibung dort); Eingabe R1 (7773) und R2 (7776), Ergebnis im AC.
; Das Makro erzeugt jeden Teil des Codes nur einmal, auch bei mehreren Aufrufen und gleich mit welchem Parameter: jeder Aufruf legt nur an, was noch fehlt (Einsprung, Kern, gemeinsamer Teil).
                start                ; Zaehlung beginnt bei 0000 (relativ): die UP ab 0000, das Testhauptprogramm ab 02000
                FK_MATH add          ; fk_add: R1 + R2 (erzeugt den Einsprung und den gemeinsamen Teil)
                FK_MATH sub          ; fk_sub: R1 - R2 (nur der Einsprung)
                FK_MATH mul          ; fk_mul: R1 * R2 (Kern von Multiplikation und Division)
                FK_MATH div          ; fk_div: R1 / R2 (nur der Einsprung)
                FK_MATH alle         ; Wiederholung: erzeugt nichts, denn alle vier UP sind schon da (ein doppelter Code wuerde als doppelte Marke scheitern)
                FK_MATH mul          ; Wiederholung: erzeugt nichts

; ===== TESTHAUPTPROGRAMM, relativ ab 02000. Fuer den Routinebetrieb den Abschnitt bis 'ENDE TESTHAUPTPROGRAMM' entfernen.
                equ     02000        ; relative Adresse 02000
haupt:          211     @jobs        ; Zeiger auf die Aufgabenliste
                240     jz           ; merken
                211     @res         ; Zeiger auf die Ergebniszellen
                240     rz           ; merken
job_l:          211     jz           ; Zeiger auf den Aufrufbefehl
                251     0            ; AC := Aufrufbefehl (025 fk_xxx)
                240     cl           ; in die Aufrufzelle
                ZEIGER_NAECHST jz    ; Zeiger auf a
                211     jz           ; Zeiger
                251     0            ; AC := a
                240     r1           ; nach R1
                ZEIGER_NAECHST jz    ; Zeiger auf b
                211     jz           ; Zeiger
                251     0            ; AC := b
                240     r2           ; nach R2
cl:             db      1            ; Laufzeit: 025 fk_xxx, AC := Ergebnis
                240     tm           ; Ergebnis merken
                211     rz           ; Zeiger auf die Ergebniszelle
                210     #0240        ; + Speicherbefehl
                240     sp           ; auf die naechste Zelle legen
                211     tm           ; Ergebnis
sp:             db      1            ; Laufzeit: 240 res_i
                ZEIGER_NAECHST rz    ; naechste Ergebniszelle
                ZEIGER_NAECHST jz    ; naechste Aufgabe
                211     jz           ; Zeiger
                220     @jobsend     ; Zeiger - Ende der Aufgabenliste
                040     job_l        ; kleiner (negativ): naechste Aufgabe
                020     0            ; Halt (nicht erreicht: die letzte Aufgabe a / 0 endet im FUE-Halt)
jz:             db      1            ; Zeiger Aufgabenliste
rz:             db      1            ; Zeiger Ergebniszelle
tm:             db      1            ; Ergebnis (Zwischenspeicher)

                equ     02400        ; Aufgabenliste: je Aufgabe Aufrufbefehl, a, b (dwf-Worte)
jobs:
                025     fk_add       ; Aufgabe 1: add
                dw      000000000000     ; Aufgabe 1 a  (Z = 0)
                dw      000000000000     ; Aufgabe 1 b  (Z = 0)
                025     fk_add       ; Aufgabe 2: add
                dw      060000000000     ; Aufgabe 2 a  (Z = -1073741824)
                dw      020000000000     ; Aufgabe 2 b  (Z = 1073741824)
                025     fk_add       ; Aufgabe 3: add
                dw      020000000000     ; Aufgabe 3 a  (Z = 1073741824)
                dw      017777777777     ; Aufgabe 3 b  (Z = 1073741823,5)
                025     fk_add       ; Aufgabe 4: add
                dw      000000000000     ; Aufgabe 4 a  (Z = 0)
                dw      040000000000     ; Aufgabe 4 b  (Z = -2147483648)
                025     fk_add       ; Aufgabe 5: add
                dw      000000000003     ; Aufgabe 5 a  (Z = 1,5)
                dw      077777777775     ; Aufgabe 5 b  (Z = -1,5)
                025     fk_add       ; Aufgabe 6: add
                dw      037777777777     ; Aufgabe 6 a  (Z = 2147483647,5)
                dw      040000000001     ; Aufgabe 6 b  (Z = -2147483647,5)
                025     fk_add       ; Aufgabe 7: add
                dw      037777777777     ; Aufgabe 7 a  (Z = 2147483647,5)
                dw      000000000000     ; Aufgabe 7 b  (Z = 0)
                025     fk_add       ; Aufgabe 8: add
                dw      040000000000     ; Aufgabe 8 a  (Z = -2147483648)
                dw      000000000000     ; Aufgabe 8 b  (Z = 0)
                025     fk_add       ; Aufgabe 9: add
                dw      040000000000     ; Aufgabe 9 a  (Z = -2147483648)
                dw      037777777777     ; Aufgabe 9 b  (Z = 2147483647,5)
                025     fk_add       ; Aufgabe 10: add
                dw      000000000001     ; Aufgabe 10 a  (Z = 0,5)
                dw      000000000001     ; Aufgabe 10 b  (Z = 0,5)
                025     fk_add       ; Aufgabe 11: add
                dw      060000000000     ; Aufgabe 11 a  (Z = -1073741824)
                dw      060000000000     ; Aufgabe 11 b  (Z = -1073741824)
                025     fk_add       ; Aufgabe 12: add
                dw      020000000000     ; Aufgabe 12 a  (Z = 1073741824)
                dw      060000000001     ; Aufgabe 12 b  (Z = -1073741823,5)
                025     fk_add       ; Aufgabe 13: add
                dw      015452302553     ; Aufgabe 13 a  (Z = 911524533,5)
                dw      061630160141     ; Aufgabe 13 b  (Z = -953126863,5)
                025     fk_add       ; Aufgabe 14: add
                dw      073336771145     ; Aufgabe 14 a  (Z = -306317005,5)
                dw      066050625725     ; Aufgabe 14 b  (Z = -665741845,5)
                025     fk_add       ; Aufgabe 15: add
                dw      016655224077     ; Aufgabe 15 a  (Z = 995791903,5)
                dw      001257261547     ; Aufgabe 15 b  (Z = 90091955,5)
                025     fk_add       ; Aufgabe 16: add
                dw      015035161423     ; Aufgabe 16 a  (Z = 876245385,5)
                dw      065035354400     ; Aufgabe 16 b  (Z = -734335872)
                025     fk_add       ; Aufgabe 17: add
                dw      067074437560     ; Aufgabe 17 a  (Z = -596041800)
                dw      000344155240     ; Aufgabe 17 b  (Z = 29912400)
                025     fk_add       ; Aufgabe 18: add
                dw      074542566672     ; Aufgabe 18 a  (Z = -221940003)
                dw      010700354105     ; Aufgabe 18 b  (Z = 595651618,5)
                025     fk_add       ; Aufgabe 19: add
                dw      013661250667     ; Aufgabe 19 a  (Z = 794994907,5)
                dw      060324652105     ; Aufgabe 19 b  (Z = -1045845469,5)
                025     fk_add       ; Aufgabe 20: add
                dw      070601250130     ; Aufgabe 20 a  (Z = -486365140)
                dw      063174250353     ; Aufgabe 20 b  (Z = -856119178,5)
                025     fk_sub       ; Aufgabe 21: sub
                dw      000000000000     ; Aufgabe 21 a  (Z = 0)
                dw      000000000000     ; Aufgabe 21 b  (Z = 0)
                025     fk_sub       ; Aufgabe 22: sub
                dw      037777777777     ; Aufgabe 22 a  (Z = 2147483647,5)
                dw      037777777777     ; Aufgabe 22 b  (Z = 2147483647,5)
                025     fk_sub       ; Aufgabe 23: sub
                dw      040000000000     ; Aufgabe 23 a  (Z = -2147483648)
                dw      040000000000     ; Aufgabe 23 b  (Z = -2147483648)
                025     fk_sub       ; Aufgabe 24: sub
                dw      060000000000     ; Aufgabe 24 a  (Z = -1073741824)
                dw      020000000000     ; Aufgabe 24 b  (Z = 1073741824)
                025     fk_sub       ; Aufgabe 25: sub
                dw      020000000000     ; Aufgabe 25 a  (Z = 1073741824)
                dw      060000000001     ; Aufgabe 25 b  (Z = -1073741823,5)
                025     fk_sub       ; Aufgabe 26: sub
                dw      000000000000     ; Aufgabe 26 a  (Z = 0)
                dw      037777777777     ; Aufgabe 26 b  (Z = 2147483647,5)
                025     fk_sub       ; Aufgabe 27: sub
                dw      037777777777     ; Aufgabe 27 a  (Z = 2147483647,5)
                dw      000000000001     ; Aufgabe 27 b  (Z = 0,5)
                025     fk_sub       ; Aufgabe 28: sub
                dw      040000000000     ; Aufgabe 28 a  (Z = -2147483648)
                dw      040000000001     ; Aufgabe 28 b  (Z = -2147483647,5)
                025     fk_sub       ; Aufgabe 29: sub
                dw      000000000007     ; Aufgabe 29 a  (Z = 3,5)
                dw      077777777767     ; Aufgabe 29 b  (Z = -4,5)
                025     fk_sub       ; Aufgabe 30: sub
                dw      015452302553     ; Aufgabe 30 a  (Z = 911524533,5)
                dw      061630160141     ; Aufgabe 30 b  (Z = -953126863,5)
                025     fk_sub       ; Aufgabe 31: sub
                dw      073336771145     ; Aufgabe 31 a  (Z = -306317005,5)
                dw      066050625725     ; Aufgabe 31 b  (Z = -665741845,5)
                025     fk_sub       ; Aufgabe 32: sub
                dw      016655224077     ; Aufgabe 32 a  (Z = 995791903,5)
                dw      001257261547     ; Aufgabe 32 b  (Z = 90091955,5)
                025     fk_sub       ; Aufgabe 33: sub
                dw      015035161423     ; Aufgabe 33 a  (Z = 876245385,5)
                dw      065035354400     ; Aufgabe 33 b  (Z = -734335872)
                025     fk_sub       ; Aufgabe 34: sub
                dw      067074437560     ; Aufgabe 34 a  (Z = -596041800)
                dw      000344155240     ; Aufgabe 34 b  (Z = 29912400)
                025     fk_sub       ; Aufgabe 35: sub
                dw      074542566672     ; Aufgabe 35 a  (Z = -221940003)
                dw      010700354105     ; Aufgabe 35 b  (Z = 595651618,5)
                025     fk_sub       ; Aufgabe 36: sub
                dw      013661250667     ; Aufgabe 36 a  (Z = 794994907,5)
                dw      060324652105     ; Aufgabe 36 b  (Z = -1045845469,5)
                025     fk_sub       ; Aufgabe 37: sub
                dw      070601250130     ; Aufgabe 37 a  (Z = -486365140)
                dw      063174250353     ; Aufgabe 37 b  (Z = -856119178,5)
                025     fk_mul       ; Aufgabe 38: mul
                dw      000000000000     ; Aufgabe 38 a  (Z = 0)
                dw      000000000005     ; Aufgabe 38 b  (Z = 2,5)
                025     fk_mul       ; Aufgabe 39: mul
                dw      000000000005     ; Aufgabe 39 a  (Z = 2,5)
                dw      000000000000     ; Aufgabe 39 b  (Z = 0)
                025     fk_mul       ; Aufgabe 40: mul
                dw      040000000000     ; Aufgabe 40 a  (Z = -2147483648)
                dw      000000000000     ; Aufgabe 40 b  (Z = 0)
                025     fk_mul       ; Aufgabe 41: mul
                dw      000000000000     ; Aufgabe 41 a  (Z = 0)
                dw      040000000000     ; Aufgabe 41 b  (Z = -2147483648)
                025     fk_mul       ; Aufgabe 42: mul
                dw      000000001134     ; Aufgabe 42 a  (Z = 302)
                dw      077777777744     ; Aufgabe 42 b  (Z = -14)
                025     fk_mul       ; Aufgabe 43: mul
                dw      000000000001     ; Aufgabe 43 a  (Z = 0,5)
                dw      000000000001     ; Aufgabe 43 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 44: mul
                dw      000000000003     ; Aufgabe 44 a  (Z = 1,5)
                dw      000000000003     ; Aufgabe 44 b  (Z = 1,5)
                025     fk_mul       ; Aufgabe 45: mul
                dw      000000000003     ; Aufgabe 45 a  (Z = 1,5)
                dw      077777777775     ; Aufgabe 45 b  (Z = -1,5)
                025     fk_mul       ; Aufgabe 46: mul
                dw      000000000007     ; Aufgabe 46 a  (Z = 3,5)
                dw      000000000002     ; Aufgabe 46 b  (Z = 1)
                025     fk_mul       ; Aufgabe 47: mul
                dw      000000000002     ; Aufgabe 47 a  (Z = 1)
                dw      000000000002     ; Aufgabe 47 b  (Z = 1)
                025     fk_mul       ; Aufgabe 48: mul
                dw      000000265010     ; Aufgabe 48 a  (Z = 46340)
                dw      000000265010     ; Aufgabe 48 b  (Z = 46340)
                025     fk_mul       ; Aufgabe 49: mul
                dw      077777512770     ; Aufgabe 49 a  (Z = -46340)
                dw      000000265010     ; Aufgabe 49 b  (Z = 46340)
                025     fk_mul       ; Aufgabe 50: mul
                dw      037777777777     ; Aufgabe 50 a  (Z = 2147483647,5)
                dw      000000000002     ; Aufgabe 50 b  (Z = 1)
                025     fk_mul       ; Aufgabe 51: mul
                dw      000000000002     ; Aufgabe 51 a  (Z = 1)
                dw      037777777777     ; Aufgabe 51 b  (Z = 2147483647,5)
                025     fk_mul       ; Aufgabe 52: mul
                dw      040000000001     ; Aufgabe 52 a  (Z = -2147483647,5)
                dw      000000000002     ; Aufgabe 52 b  (Z = 1)
                025     fk_mul       ; Aufgabe 53: mul
                dw      037777777777     ; Aufgabe 53 a  (Z = 2147483647,5)
                dw      077777777776     ; Aufgabe 53 b  (Z = -1)
                025     fk_mul       ; Aufgabe 54: mul
                dw      037777777777     ; Aufgabe 54 a  (Z = 2147483647,5)
                dw      000000000001     ; Aufgabe 54 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 55: mul
                dw      040000000001     ; Aufgabe 55 a  (Z = -2147483647,5)
                dw      000000000001     ; Aufgabe 55 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 56: mul
                dw      000000200000     ; Aufgabe 56 a  (Z = 32768)
                dw      000000377776     ; Aufgabe 56 b  (Z = 65535)
                025     fk_mul       ; Aufgabe 57: mul
                dw      030000000000     ; Aufgabe 57 a  (Z = 1610612736)
                dw      000000000002     ; Aufgabe 57 b  (Z = 1)
                025     fk_mul       ; Aufgabe 58: mul
                dw      030000000000     ; Aufgabe 58 a  (Z = 1610612736)
                dw      000000000001     ; Aufgabe 58 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 59: mul
                dw      077777777775     ; Aufgabe 59 a  (Z = -1,5)
                dw      000000000005     ; Aufgabe 59 b  (Z = 2,5)
                025     fk_mul       ; Aufgabe 60: mul
                dw      000000003244     ; Aufgabe 60 a  (Z = 850)
                dw      077777777777     ; Aufgabe 60 b  (Z = -0,5)
                025     fk_mul       ; Aufgabe 61: mul
                dw      000000000133     ; Aufgabe 61 a  (Z = 45,5)
                dw      077777766230     ; Aufgabe 61 b  (Z = -2484)
                025     fk_mul       ; Aufgabe 62: mul
                dw      077777777546     ; Aufgabe 62 a  (Z = -77)
                dw      000000000001     ; Aufgabe 62 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 63: mul
                dw      000033333167     ; Aufgabe 63 a  (Z = 3595067,5)
                dw      077777777477     ; Aufgabe 63 b  (Z = -96,5)
                025     fk_mul       ; Aufgabe 64: mul
                dw      000000004611     ; Aufgabe 64 a  (Z = 1220,5)
                dw      000000346162     ; Aufgabe 64 b  (Z = 58937)
                025     fk_mul       ; Aufgabe 65: mul
                dw      077777777707     ; Aufgabe 65 a  (Z = -28,5)
                dw      000000004354     ; Aufgabe 65 b  (Z = 1142)
                025     fk_mul       ; Aufgabe 66: mul
                dw      000027665700     ; Aufgabe 66 a  (Z = 3126752)
                dw      077777777427     ; Aufgabe 66 b  (Z = -116,5)
                025     fk_mul       ; Aufgabe 67: mul
                dw      000000000624     ; Aufgabe 67 a  (Z = 202)
                dw      000000123443     ; Aufgabe 67 b  (Z = 21393,5)
                025     fk_mul       ; Aufgabe 68: mul
                dw      000012764711     ; Aufgabe 68 a  (Z = 1438948,5)
                dw      000000000001     ; Aufgabe 68 b  (Z = 0,5)
                025     fk_mul       ; Aufgabe 69: mul
                dw      077777556727     ; Aufgabe 69 a  (Z = -37140,5)
                dw      077777777773     ; Aufgabe 69 b  (Z = -2,5)
                025     fk_mul       ; Aufgabe 70: mul
                dw      077777112637     ; Aufgabe 70 a  (Z = -111920,5)
                dw      000000000123     ; Aufgabe 70 b  (Z = 41,5)
                025     fk_mul       ; Aufgabe 71: mul
                dw      077777777771     ; Aufgabe 71 a  (Z = -3,5)
                dw      077625506155     ; Aufgabe 71 b  (Z = -13941193,5)
                025     fk_mul       ; Aufgabe 72: mul
                dw      000000005423     ; Aufgabe 72 a  (Z = 1417,5)
                dw      077777777573     ; Aufgabe 72 b  (Z = -66,5)
                025     fk_mul       ; Aufgabe 73: mul
                dw      000000071235     ; Aufgabe 73 a  (Z = 14670,5)
                dw      000000000615     ; Aufgabe 73 b  (Z = 198,5)
                025     fk_div       ; Aufgabe 74: div
                dw      000000000000     ; Aufgabe 74 a  (Z = 0)
                dw      000000000007     ; Aufgabe 74 b  (Z = 3,5)
                025     fk_div       ; Aufgabe 75: div
                dw      000000000000     ; Aufgabe 75 a  (Z = 0)
                dw      040000000000     ; Aufgabe 75 b  (Z = -2147483648)
                025     fk_div       ; Aufgabe 76: div
                dw      000000000016     ; Aufgabe 76 a  (Z = 7)
                dw      000000000004     ; Aufgabe 76 b  (Z = 2)
                025     fk_div       ; Aufgabe 77: div
                dw      000000000002     ; Aufgabe 77 a  (Z = 1)
                dw      000000000006     ; Aufgabe 77 b  (Z = 3)
                025     fk_div       ; Aufgabe 78: div
                dw      000000000004     ; Aufgabe 78 a  (Z = 2)
                dw      000000000006     ; Aufgabe 78 b  (Z = 3)
                025     fk_div       ; Aufgabe 79: div
                dw      000000000002     ; Aufgabe 79 a  (Z = 1)
                dw      000000000003     ; Aufgabe 79 b  (Z = 1,5)
                025     fk_div       ; Aufgabe 80: div
                dw      077777777762     ; Aufgabe 80 a  (Z = -7)
                dw      000000000004     ; Aufgabe 80 b  (Z = 2)
                025     fk_div       ; Aufgabe 81: div
                dw      000000000016     ; Aufgabe 81 a  (Z = 7)
                dw      077777777774     ; Aufgabe 81 b  (Z = -2)
                025     fk_div       ; Aufgabe 82: div
                dw      077777777762     ; Aufgabe 82 a  (Z = -7)
                dw      077777777774     ; Aufgabe 82 b  (Z = -2)
                025     fk_div       ; Aufgabe 83: div
                dw      037777777776     ; Aufgabe 83 a  (Z = 2147483647)
                dw      000000000002     ; Aufgabe 83 b  (Z = 1)
                025     fk_div       ; Aufgabe 84: div
                dw      017777777777     ; Aufgabe 84 a  (Z = 1073741823,5)
                dw      000000000001     ; Aufgabe 84 b  (Z = 0,5)
                025     fk_div       ; Aufgabe 85: div
                dw      010000000000     ; Aufgabe 85 a  (Z = 536870912)
                dw      030000000000     ; Aufgabe 85 b  (Z = 1610612736)
                025     fk_div       ; Aufgabe 86: div
                dw      030000000000     ; Aufgabe 86 a  (Z = 1610612736)
                dw      010000000000     ; Aufgabe 86 b  (Z = 536870912)
                025     fk_div       ; Aufgabe 87: div
                dw      037777777777     ; Aufgabe 87 a  (Z = 2147483647,5)
                dw      037777777777     ; Aufgabe 87 b  (Z = 2147483647,5)
                025     fk_div       ; Aufgabe 88: div
                dw      037777777777     ; Aufgabe 88 a  (Z = 2147483647,5)
                dw      040000000001     ; Aufgabe 88 b  (Z = -2147483647,5)
                025     fk_div       ; Aufgabe 89: div
                dw      037777777776     ; Aufgabe 89 a  (Z = 2147483647)
                dw      037777777777     ; Aufgabe 89 b  (Z = 2147483647,5)
                025     fk_div       ; Aufgabe 90: div
                dw      000000000001     ; Aufgabe 90 a  (Z = 0,5)
                dw      037777777777     ; Aufgabe 90 b  (Z = 2147483647,5)
                025     fk_div       ; Aufgabe 91: div
                dw      077777777777     ; Aufgabe 91 a  (Z = -0,5)
                dw      037777777777     ; Aufgabe 91 b  (Z = 2147483647,5)
                025     fk_div       ; Aufgabe 92: div
                dw      000000000005     ; Aufgabe 92 a  (Z = 2,5)
                dw      077777777771     ; Aufgabe 92 b  (Z = -3,5)
                025     fk_div       ; Aufgabe 93: div
                dw      030000000000     ; Aufgabe 93 a  (Z = 1610612736)
                dw      000000000003     ; Aufgabe 93 b  (Z = 1,5)
                025     fk_div       ; Aufgabe 94: div
                dw      000000000007     ; Aufgabe 94 a  (Z = 3,5)
                dw      000000000001     ; Aufgabe 94 b  (Z = 0,5)
                025     fk_div       ; Aufgabe 95: div
                dw      000013647112     ; Aufgabe 95 a  (Z = 1550117)
                dw      000005705204     ; Aufgabe 95 b  (Z = 771394)
                025     fk_div       ; Aufgabe 96: div
                dw      000000000063     ; Aufgabe 96 a  (Z = 25,5)
                dw      000261173154     ; Aufgabe 96 b  (Z = 23231286)
                025     fk_div       ; Aufgabe 97: div
                dw      002277251350     ; Aufgabe 97 a  (Z = 159295860)
                dw      002367104745     ; Aufgabe 97 b  (Z = 166610162,5)
                025     fk_div       ; Aufgabe 98: div
                dw      000752514105     ; Aufgabe 98 a  (Z = 64310306,5)
                dw      000036671332     ; Aufgabe 98 b  (Z = 4045165)
                025     fk_div       ; Aufgabe 99: div
                dw      000000000007     ; Aufgabe 99 a  (Z = 3,5)
                dw      077777744155     ; Aufgabe 99 b  (Z = -7113,5)
                025     fk_div       ; Aufgabe 100: div
                dw      077773601300     ; Aufgabe 100 a  (Z = -556704)
                dw      077777406256     ; Aufgabe 100 b  (Z = -63913)
                025     fk_div       ; Aufgabe 101: div
                dw      000000013341     ; Aufgabe 101 a  (Z = 2928,5)
                dw      000000003265     ; Aufgabe 101 b  (Z = 858,5)
                025     fk_div       ; Aufgabe 102: div
                dw      077663323306     ; Aufgabe 102 a  (Z = -10038429)
                dw      000000617760     ; Aufgabe 102 b  (Z = 102392)
                025     fk_div       ; Aufgabe 103: div
                dw      000000001763     ; Aufgabe 103 a  (Z = 505,5)
                dw      000000510062     ; Aufgabe 103 b  (Z = 83993)
                025     fk_div       ; Aufgabe 104: div
                dw      071014200364     ; Aufgabe 104 a  (Z = -468156294)
                dw      077777777776     ; Aufgabe 104 b  (Z = -1)
                025     fk_div       ; Aufgabe 105: div
                dw      077777777767     ; Aufgabe 105 a  (Z = -4,5)
                dw      077777010713     ; Aufgabe 105 b  (Z = -128794,5)
                025     fk_div       ; Aufgabe 106: div
                dw      000000000011     ; Aufgabe 106 a  (Z = 4,5)
                dw      000321224153     ; Aufgabe 106 b  (Z = 27431989,5)
                025     fk_div       ; Aufgabe 107: div
                dw      002545234762     ; Aufgabe 107 a  (Z = 181050617)
                dw      001753660202     ; Aufgabe 107 b  (Z = 131575873)
                025     fk_div       ; Aufgabe 108: div
                dw      000000000011     ; Aufgabe 108 a  (Z = 4,5)
                dw      000000051453     ; Aufgabe 108 b  (Z = 10645,5)
                025     fk_div       ; Aufgabe 109: div
                dw      010000000000     ; Aufgabe 109 a  (Z = 536870912)
                dw      000000000000     ; Aufgabe 109 b  (Z = 0)
jobsend:       dw      0            ; Ende

                equ     03200        ; Ergebniszellen: eine je Aufgabe, in der Reihenfolge der Liste
res:            db      109

; ===== ENDE TESTHAUPTPROGRAMM
ende:           end                  ; Ende
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)

; Sollwerte aus exakter Ganzzahlrechnung (fk_math_op_gen.py), nicht aus dem Verfahren. Aufgabe i: Zelle 03200 + (i-1).
;#PRUEFE-START
; BZ=0137 AC=40000000000 FUE=1 US=0   # Halt im kuenstlichen Ueberlauf von fk_div (Aufgabe 109, a / 0), BZ = fkm_fue + 3
; 3200: 00000000000   # add Aufgabe 1
; 3201: 00000000000   # add Aufgabe 2
; 3202: 37777777777   # add Aufgabe 3
; 3203: 40000000000   # add Aufgabe 4
; 3204: 00000000000   # add Aufgabe 5
; 3205: 00000000000   # add Aufgabe 6
; 3206: 37777777777   # add Aufgabe 7
; 3207: 40000000000   # add Aufgabe 8
; 3210: 77777777777   # add Aufgabe 9
; 3211: 00000000002   # add Aufgabe 10
; 3212: 40000000000   # add Aufgabe 11
; 3213: 00000000001   # add Aufgabe 12
; 3214: 77302462714   # add Aufgabe 13
; 3215: 61407617072   # add Aufgabe 14
; 3216: 20134505646   # add Aufgabe 15
; 3217: 02072536023   # add Aufgabe 16
; 3220: 67440615020   # add Aufgabe 17
; 3221: 05443142777   # add Aufgabe 18
; 3222: 74206122774   # add Aufgabe 19
; 3223: 53775520503   # add Aufgabe 20
; 3224: 00000000000   # sub Aufgabe 21
; 3225: 00000000000   # sub Aufgabe 22
; 3226: 00000000000   # sub Aufgabe 23
; 3227: 40000000000   # sub Aufgabe 24
; 3230: 37777777777   # sub Aufgabe 25
; 3231: 40000000001   # sub Aufgabe 26
; 3232: 37777777776   # sub Aufgabe 27
; 3233: 77777777777   # sub Aufgabe 28
; 3234: 00000000020   # sub Aufgabe 29
; 3235: 33622122412   # sub Aufgabe 30
; 3236: 05266143220   # sub Aufgabe 31
; 3237: 15375742330   # sub Aufgabe 32
; 3240: 27777605023   # sub Aufgabe 33
; 3241: 66530262320   # sub Aufgabe 34
; 3242: 63642212565   # sub Aufgabe 35
; 3243: 33334376562   # sub Aufgabe 36
; 3244: 05404777555   # sub Aufgabe 37
; 3245: 00000000000   # mul Aufgabe 38
; 3246: 00000000000   # mul Aufgabe 39
; 3247: 00000000000   # mul Aufgabe 40
; 3250: 00000000000   # mul Aufgabe 41
; 3251: 77777757370   # mul Aufgabe 42
; 3252: 00000000000   # mul Aufgabe 43
; 3253: 00000000004   # mul Aufgabe 44
; 3254: 77777777774   # mul Aufgabe 45
; 3255: 00000000007   # mul Aufgabe 46
; 3256: 00000000002   # mul Aufgabe 47
; 3257: 37777250040   # mul Aufgabe 48
; 3260: 40000527740   # mul Aufgabe 49
; 3261: 37777777777   # mul Aufgabe 50
; 3262: 37777777777   # mul Aufgabe 51
; 3263: 40000000001   # mul Aufgabe 52
; 3264: 40000000001   # mul Aufgabe 53
; 3265: 17777777777   # mul Aufgabe 54
; 3266: 60000000001   # mul Aufgabe 55
; 3267: 37777600000   # mul Aufgabe 56
; 3270: 30000000000   # mul Aufgabe 57
; 3271: 14000000000   # mul Aufgabe 58
; 3272: 77777777771   # mul Aufgabe 59
; 3273: 77777776256   # mul Aufgabe 60
; 3274: 77777106404   # mul Aufgabe 61
; 3275: 77777777663   # mul Aufgabe 62
; 3276: 72651134045   # mul Aufgabe 63
; 3277: 01044632601   # mul Aufgabe 64
; 3300: 77777600672   # mul Aufgabe 65
; 3301: 72444673440   # mul Aufgabe 66
; 3302: 00040760636   # mul Aufgabe 67
; 3303: 00005372344   # mul Aufgabe 68
; 3304: 00000552546   # mul Aufgabe 69
; 3305: 77734440507   # mul Aufgabe 70
; 3306: 00564212202   # mul Aufgabe 71
; 3307: 77777217621   # mul Aufgabe 72
; 3310: 00026157274   # mul Aufgabe 73
; 3311: 00000000000   # div Aufgabe 74
; 3312: 00000000000   # div Aufgabe 75
; 3313: 00000000007   # div Aufgabe 76
; 3314: 00000000000   # div Aufgabe 77
; 3315: 00000000001   # div Aufgabe 78
; 3316: 00000000001   # div Aufgabe 79
; 3317: 77777777771   # div Aufgabe 80
; 3320: 77777777771   # div Aufgabe 81
; 3321: 00000000007   # div Aufgabe 82
; 3322: 37777777776   # div Aufgabe 83
; 3323: 37777777776   # div Aufgabe 84
; 3324: 00000000000   # div Aufgabe 85
; 3325: 00000000006   # div Aufgabe 86
; 3326: 00000000002   # div Aufgabe 87
; 3327: 77777777776   # div Aufgabe 88
; 3330: 00000000001   # div Aufgabe 89
; 3331: 00000000000   # div Aufgabe 90
; 3332: 00000000000   # div Aufgabe 91
; 3333: 77777777777   # div Aufgabe 92
; 3334: 20000000000   # div Aufgabe 93
; 3335: 00000000016   # div Aufgabe 94
; 3336: 00000000004   # div Aufgabe 95
; 3337: 00000000000   # div Aufgabe 96
; 3340: 00000000001   # div Aufgabe 97
; 3341: 00000000037   # div Aufgabe 98
; 3342: 00000000000   # div Aufgabe 99
; 3343: 00000000021   # div Aufgabe 100
; 3344: 00000000006   # div Aufgabe 101
; 3345: 77777777474   # div Aufgabe 102
; 3346: 00000000000   # div Aufgabe 103
; 3347: 06763577414   # div Aufgabe 104
; 3350: 00000000000   # div Aufgabe 105
; 3351: 00000000000   # div Aufgabe 106
; 3352: 00000000002   # div Aufgabe 107
; 3353: 00000000000   # div Aufgabe 108
;#PRUEFE-ENDE
