#!/usr/bin/env python3
"""gk_div_diff_gen.py -- erzeugt Assembler/Claude/gk_div_diff/gk_div_diff.asm und gk_div_fue_lo.asm, gk_div_fue_hi.asm (reiner Python-Generator, kein c82gen).
Zweck: die Division gk_div (Makro GK_MATH div, eigener Pfad mit Vorlauf, Schleife und Nachlauf) an den Exponentengrenzen gegen die exakte Bruchrechnung pruefen.
Sollwerte nur aus enc_exact (gk_modell/gk_modell.py), nicht aus dem Verfahren. gk_div_diff: alle Faelle ohne Ueberlauf (auch Unterlauf ergibt 0, Ergebnisexponent 0 und 63).
gk_div_fue_lo / gk_div_fue_hi: je ein Fall mit Exponentenueberlauf (Y < 2^27 bzw. Y >= 2^27), der im kuenstlichen Ueberlauf von gkm_fue anhalten muss.
Aufruf (Projektstamm): python3 -I Assembler/Claude/gk_div_diff/gen/gk_div_diff_gen.py   (asm_und_test.sh ruft ihn selbst auf)
"""
import os, random, sys
from fractions import Fraction as F
hier = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(hier, '..', '..', '..', 'Projekt_Gleitkomma', 'gk_modell'))
from gk_modell import enc_exact, dec

EXP = [0, 1, 2, 3, 29, 30, 31, 32, 33, 34, 60, 61, 62, 63]
MANT = [1 << 25, (1 << 25) + 1, (1 << 25) + 2, 3 << 24, 0o252525252, 0o325252525, (1 << 26) - 3, (1 << 26) - 2, (1 << 26) - 1, 0o277777777, 0o300000001]

def wort(sg, e, m): return (sg << 32) | (e << 26) | m
def quot(a, b): return enc_exact(dec(a) / dec(b))

def faelle(n_ziel=560):
    rnd = random.Random(8205)
    ok, ue = [], []
    for ea in EXP:
        for eb in EXP:
            for _ in range(4):
                a = wort(rnd.randint(0, 1), ea, rnd.choice(MANT) if rnd.random() < .7 else rnd.randint(1 << 25, (1 << 26) - 1))
                b = wort(rnd.randint(0, 1), eb, rnd.choice(MANT) if rnd.random() < .7 else rnd.randint(1 << 25, (1 << 26) - 1))
                r = quot(a, b)
                (ue if r is None else ok).append((a, b, r))
    rnd.shuffle(ok)
    sel = ok[:n_ziel]
    # Grenzfaelle sicher dabei: Ergebnisexponent 0 und 63 in beiden Zweigen, a = 0
    for ea, eb in ((0, 32), (1, 33), (0, 33), (63, 32), (62, 32), (62, 31), (63, 33), (31, 0), (30, 0), (32, 0)):
        for ma, mb in ((1 << 25, (1 << 26) - 1), ((1 << 26) - 1, 1 << 25), (3 << 24, 3 << 24), (0o252525252, 0o300000001)):
            a, b = wort(0, ea, ma), wort(1, eb, mb)
            r = quot(a, b)
            if r is not None: sel.append((a, b, r))
    sel.append((0, wort(0, 32, 1 << 25), 0))          # 0 / b = 0
    sel.append((wort(1, 40, 0o300000001), wort(1, 20, 1 << 25), quot(wort(1, 40, 0o300000001), wort(1, 20, 1 << 25))))
    sel = [s for s in sel if s[2] is not None]
    return sel, ue

HAUPT = '''
                equ     02000        ; relative Adresse 02000 (Testhauptprogramm)
haupt:          211     @res         ; Zeiger auf die Ergebniszellen
                240     rz           ; merken
                211     @fall        ; Zeiger auf die Falltabelle
                240     fz           ; merken
fa_l:           211     fz           ; Zeiger auf a
                251     0            ; AC := a
                240     r1           ; nach R1
                211     fz           ; Zeiger
                210     #01000       ; auf b
                251     0            ; AC := b
                240     r2           ; nach R2
                025     gk_div       ; AC := a / b
                240     tm           ; Ergebnis merken
                211     rz           ; Zeiger auf die Ergebniszelle
                210     #0240        ; + Speicherbefehl
                240     sp           ; auf die naechste Zelle legen
                211     tm           ; Ergebnis
sp:             db      1            ; Laufzeit: 240 res_i
                ZEIGER_NAECHST rz    ; naechste Ergebniszelle
                ZEIGER_NAECHST fz    ; a weiter
                ZEIGER_NAECHST fz    ; b weiter
                211     fz           ; Zeiger
                220     @fallend     ; Zeiger - Ende der Falltabelle
                040     fa_l         ; kleiner (negativ): naechster Fall
                020     0            ; Halt: alle Faelle gerechnet
rz:             db      1            ; Zeiger Ergebniszelle
fz:             db      1            ; Zeiger Falltabelle
tm:             db      1            ; Ergebnis (Zwischenspeicher)
'''

def asm(titel, zweck, sel, fue):
    n = len(sel)
    fall0 = 0o2400
    res = (fall0 + 2 * n + 2 + 0o17) & ~0o17
    t = '; %s.asm -- ERZEUGT von Assembler/Claude/gk_div_diff/gen/gk_div_diff_gen.py (Aenderungen nur dort; .py und .asm zusammen liefern).\n' % titel
    t += '; Zweck: %s\n' % zweck
    t += ';   Sollwerte aus exakter Bruchrechnung (gk_modell.enc_exact), nicht aus dem Verfahren.\n'
    t += ';#TROMMEL=LEER\n;#BZ=1777\n;#TASTENFOLGE H M+ E M- R\n; Test: Tastenfolge H M+ E M- R (E zaehlt 1 dazu: Start bei 02000).\n'
    t += '                start                ; Zaehlung beginnt bei 0000 (relativ): gk_div ab 0000, Testhauptprogramm ab 02000\n'
    t += '                GK_MATH div          ; gk_div: R1 / R2 (eigener Pfad, mit gemeinsamem Teil)\n'
    t += HAUPT
    t += '\n                equ     0%o        ; Falltabelle: Paare a, b (dwg)\nfall:\n' % fall0
    for i, (a, b, r) in enumerate(sel):
        t += '                dw      0%011o     ; Fall %d a\n                dw      0%011o     ; Fall %d b\n' % (a, i + 1, b, i + 1)
    t += 'fallend:       dw      0            ; Ende\n'
    t += '\n                equ     0%o        ; Ergebniszellen, je Fall eine\nres:            db      %d\n' % (res, n)
    t += '\nende:           end                  ; Ende\nr1:             abs     07773        ; Register R1 (nur Bezug)\nr2:             abs     07776        ; Register R2 (nur Bezug)\n'
    t += '\n;#PRUEFE-START\n'
    if fue:
        t += '; AC=40000000000 FUE=1 US=0   # Halt im kuenstlichen Ueberlauf von gkm_fue (Exponentenueberlauf)\n'
    else:
        t += '; US=1   # Halt 020 nach dem letzten Fall\n'
        for i, (a, b, r) in enumerate(sel):
            t += '; %04o: %011o   # Fall %d\n' % (res + i, r, i + 1)
    t += ';#PRUEFE-ENDE\n'
    return t

def fue_fall(lo):
    # Ergebnisexponent 64: LO (Y < 2^27, Zuwachs 0): ea - eb = 32; HI (Y >= 2^27, Zuwachs 1): ea - eb = 31
    if lo: a, b = wort(0, 63, 3 << 24), wort(0, 31, (1 << 26) - 1)
    else: a, b = wort(0, 62, (1 << 26) - 1), wort(0, 31, 1 << 25)
    assert quot(a, b) is None
    return [(a, b, None)]

if __name__ == '__main__':
    sel, ue = faelle()
    out = os.path.join(hier, '..')
    for name, txt in (('gk_div_diff', asm('gk_div_diff', 'Division an den Exponentengrenzen gegen die exakte Bruchrechnung pruefen (%d Faelle ohne Ueberlauf).' % len(sel), sel, False)),
                      ('gk_div_fue_lo', asm('gk_div_fue_lo', 'Exponentenueberlauf der Division im Zweig Y < 2^27 muss in gkm_fue anhalten.', fue_fall(True), True)),
                      ('gk_div_fue_hi', asm('gk_div_fue_hi', 'Exponentenueberlauf der Division im Zweig Y >= 2^27 muss in gkm_fue anhalten.', fue_fall(False), True))):
        open(os.path.join(out, name + '.asm'), 'w', encoding='utf-8', newline='\n').write(txt)
        print('geschrieben', name + '.asm')
    print(len(sel), 'Faelle ohne Ueberlauf,', len(ue), 'Kandidaten mit Ueberlauf')
