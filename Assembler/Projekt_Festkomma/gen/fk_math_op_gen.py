#!/usr/bin/env python3
"""fk_math_op_gen.py -- erzeugt Assembler/Projekt_Festkomma/fk_math_op.asm (reiner Python-Generator, kein c82gen).
Vier Festkomma-UP fk_add, fk_sub, fk_mul, fk_div (ganze FIPS-Festkommazahl, Format dwf) als Makro FK_MATH (c82ass.makros) analog zu gk_math_op (Projekt_Gleitkomma) plus Testhauptprogramm.
Wort = 2 * Z + z32 (Komma hinter z31, z32 frei), Wert = Wort / 2. Sollwerte nur aus der exakten Ganzzahlrechnung (Python-Ganzzahlen), nicht aus dem Verfahren.
Aufruf (Projektstamm): python3 -I Assembler/Projekt_Festkomma/gen/fk_math_op_gen.py
"""
import os, random
hier = os.path.dirname(os.path.abspath(__file__))
M33 = (1 << 33) - 1
LO, HI = -(1 << 32), (1 << 32) - 1          # Wortbereich (Zweierkomplement, 33 Bit); Wert = Wort / 2 (z32 = Halbe)

def soll(op, a, b):                           # a, b als Worte (ganze Zahlen); None = Ueberlauf
    if op == 'add': r = a + b
    elif op == 'sub': r = a - b
    else:
        if op == 'div' and b == 0: return None            # Division durch 0: kuenstlicher Ueberlauf
        if a == 0 or b == 0: return 0                      # 0 * b, a * 0, 0 / b
        if a == LO or b == LO: return None                 # Operand Z = -2^31: Ueberlauf bei mul und div (D5)
        q = abs(a) * abs(b) // 2 if op == 'mul' else 2 * abs(a) // abs(b)      # Betrag, auf z32 abgeschnitten
        r = -q if (a < 0) != (b < 0) else q
        return r if abs(r) <= HI else None                 # Betrag 2^32 und mehr: Ueberlauf
    return r if LO <= r <= HI else None

def zufall(R, bits_lo=1, bits_hi=32):         # Betrag mit gleichverteilter Bitlaenge, Vorzeichen zufaellig
    n = R.randrange(bits_lo, bits_hi + 1)
    return R.choice((-1, 1)) * R.randrange(1 << (n - 1), 1 << n)

def fall_listen():
    R = random.Random(8205)
    h = 1 << 31
    A = [(0, 0), (-h, h), (h, h - 1), (0, -1 << 32), (3, -3), (HI, -HI), (HI, 0), (-1 << 32, 0), (-1 << 32, HI),
         (1, 1), (-h, -h), (h, -h + 1)]
    S = [(0, 0), (HI, HI), (-1 << 32, -1 << 32), (-h, h), (h, -h + 1), (0, HI), (HI, 1), (-1 << 32, -HI), (7, -9)]
    # mul: Wort = |a| * |b| / 2 (abgeschnitten); Z-Werte sind die halben Worte (gerade Worte: z32 = 0, ungerade: z32 = 1)
    M = [(0, 5), (5, 0), (LO, 0), (0, LO), (604, -28), (1, 1), (3, 3), (3, -3), (7, 2), (2, 2), (92680, 92680), (-92680, 92680),
         (HI, 2), (2, HI), (-HI, 2), (HI, -2), (HI, 1), (-HI, 1), (1 << 16, (1 << 17) - 2), (3 << 30, 2), (3 << 30, 1), (-3, 5)]
    # div: Wort = 2 * |a| / |b| (abgeschnitten, z32 = erste Kommastelle)
    D = [(0, 7), (0, LO), (14, 4), (2, 6), (4, 6), (2, 3), (-14, 4), (14, -4), (-14, -4), (HI - 1, 2), (h - 1, 1), (1 << 30, 3 << 30),
         (3 << 30, 1 << 30), (HI, HI), (HI, -HI), (HI - 1, HI), (1, HI), (-1, HI), (5, -7), (3 << 30, 3), (7, 1)]
    for _ in range(8):
        a, b = R.randrange(-h + 1, h), R.randrange(-h + 1, h); A.append((a, b)); S.append((a, b))
    while len(M) < 22 + 14:
        a, b = zufall(R), zufall(R)
        if soll('mul', a, b) is not None: M.append((a, b))
    while len(D) < 21 + 14:
        a, b = zufall(R), zufall(R)
        if soll('div', a, b) is not None: D.append((a, b))
    return [('add', A), ('sub', S), ('mul', M), ('div', D)]

def ws(x): return '0%011o' % (x & M33)

KOPF = '''; fk_math_op.asm  --  Projekt_Festkomma: Festkomma-Grundrechenarten (ganze FIPS-Festkommazahl, Format dwf) fk_add, fk_sub, fk_mul, fk_div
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
; Testhauptprogramm ab relativ 02000: Aufgabenliste jobs (je Aufgabe 3 Zellen: Aufrufbefehl 025 fk_xxx, a, b; ab 02400, %d Aufgaben, nach Operationen add, sub, mul, div),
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
'''

HAUPT = '''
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
'''

def bauen(bz_fue):
    gruppen = fall_listen()
    jobs, erg = [], []
    for op, L in gruppen:
        for a, b in L:
            r = soll(op, a, b)
            if r is None: raise SystemExit('Ueberlauf in %s %d %d: Fall aendern' % (op, a, b))
            jobs.append((op, a, b)); erg.append(r)
    n = len(jobs)
    jobs.append(('div', 1 << 30, 0))        # letzte Aufgabe: Division durch 0, kuenstlicher FUE (Halt)
    txt = KOPF % (n + 1) + HAUPT
    txt += '\n                equ     02400        ; Aufgabenliste: je Aufgabe Aufrufbefehl, a, b (dwf-Worte)\njobs:\n'
    for i, (op, a, b) in enumerate(jobs):
        v = lambda x: 'Z = %s' % ('%d' % (x // 2) if x % 2 == 0 else '%d,5' % (x // 2) if x >= 0 else '-%d,5' % (-x // 2))
        txt += '                025     fk_%s       ; Aufgabe %d: %s\n' % (op, i + 1, op)
        txt += '                dw      %s     ; Aufgabe %d a  (%s)\n' % (ws(a), i + 1, v(a))
        txt += '                dw      %s     ; Aufgabe %d b  (%s)\n' % (ws(b), i + 1, v(b))
    txt += 'jobsend:       dw      0            ; Ende\n'
    txt += '\n                equ     03200        ; Ergebniszellen: eine je Aufgabe, in der Reihenfolge der Liste\nres:            db      %d\n' % (n + 1)
    txt += '''
; ===== ENDE TESTHAUPTPROGRAMM
ende:           end                  ; Ende
r1:             abs     07773        ; Register R1 (nur Bezug)
r2:             abs     07776        ; Register R2 (nur Bezug)

; Sollwerte aus exakter Ganzzahlrechnung (fk_math_op_gen.py), nicht aus dem Verfahren. Aufgabe i: Zelle 03200 + (i-1).
;#PRUEFE-START
'''
    txt += '; BZ=%04o AC=40000000000 FUE=1 US=0   # Halt im kuenstlichen Ueberlauf von fk_div (Aufgabe %d, a / 0), BZ = fkm_fue + 3\n' % (bz_fue, n + 1)
    for i, r in enumerate(erg):
        txt += '; %04o: %s   # %s Aufgabe %d\n' % (0o3200 + i, ws(r)[1:], jobs[i][0], i + 1)
    txt += ';#PRUEFE-ENDE\n'
    return txt

if __name__ == '__main__':
    BZ_FUE = 0o137   # fkm_fue (0134 laut fk_math_op.sym) + 3
    ziel = os.path.join(hier, '..', 'fk_math_op.asm')
    open(ziel, 'w', encoding='utf-8', newline='\n').write(bauen(BZ_FUE))
    print('geschrieben', os.path.normpath(ziel))
