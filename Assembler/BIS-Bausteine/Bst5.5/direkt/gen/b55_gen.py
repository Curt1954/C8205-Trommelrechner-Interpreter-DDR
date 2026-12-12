#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""b55_gen.py - direkte Testrahmen fuer B 5.5 (Festkommadivision c = a : b * 10^(p1)); Baustein bei Hauptleitadresse 0, ohne BIS.
Aufruf: Assembler/asm_und_test.sh BIS-Bausteine/Bst5.5/direkt direkt (bzw. ueber1 ... ueber4). Aufbau wie ../../../Bst5.4/direkt/gen/b55_gen.py.
Soll: exakte Ganzzahlrechnung mit Python (Betraege, Abschneiden gegen Null); die HAND-Faelle sind von Hand hergeleitet.
"""
import os, sys, random
HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '..')
BST = os.path.join(HIER, '..', '..', 'bst5_5.asm')
M33 = (1 << 33) - 1
MAXZ = (1 << 31) - 1
EO, EM = 0o1, 0o4        # Lage von einspr_o und einspr_m im Baustein (bei Hauptleitadresse 0; fest, vom Lagegenerator testscripte/b55_lage.py so gelegt)


def adressen(zeilen):
    """Zelladressen der Befehlszeilen im Fenster des Bausteins (equ100 * und spa): Liste (Adresse, Zeile)."""
    blk, spa, res = 0, None, []
    for z in zeilen:
        w = z.split(';')[0].split()
        if w[:2] == ['equ100', '*']: blk += 1; continue
        if len(w) == 2 and w[0] == 'spa': spa = int(w[1], 8); continue
        if spa is not None and w:
            res.append((blk * 0o100 + spa, z)); spa = None
    return res


def bz_ueber(zeilen):
    """Halteadresse beim kuenstlichen Ueberlauf: Zelle der Addition 210 c_eins hinter der Marke ueber (211 c_max, 210 c_eins) + 2."""
    ad = adressen(zeilen)
    i = next(k for k, (a, z) in enumerate(ad) if z.lstrip().startswith('ueber:'))
    for a, z in ad[i:i + 6]:
        w = z.split(';')[0].split()
        if w[-2:-1] == ['210'] and w[-1].startswith('c_eins'):
            return a + 2
        if w[:1] == ['210'] and w[1].startswith('c_eins'):
            return a + 2
    raise SystemExit('b55_gen: Addition in ueber nicht gefunden')


# (mod, a, b, p1, Soll Z) mod 0 = 7540 ohne Rueckspeicherung, 1 = 7541 mit; von Hand hergeleitet
HAND = [
    (0, 12, 4, 0, 3), (0, -12, 4, 0, -3), (0, -12, -4, 0, 3), (0, 12, -4, 0, -3),
    (0, 0, 5, 0, 0), (0, 0, -1, 7, 0), (0, 7, 2, 0, 3), (0, -7, 2, 0, -3), (0, 1, 3, 7, 3333333), (0, 2, 3, 1, 6),
    (0, 1, 1, 7, 10000000), (0, 5, 7, 0, 0), (0, 100, 7, 2, 1428), (0, -1, 3, 3, -333),
    (0, MAXZ, 1, 0, MAXZ), (0, -MAXZ, 1, 0, -MAXZ), (0, MAXZ, -MAXZ, 0, -1), (0, MAXZ, MAXZ, 7, 10000000),
    (0, MAXZ, 10, 1, MAXZ), (0, MAXZ, 10000000, 7, MAXZ), (0, 214, 1, 7, 2140000000), (0, MAXZ - 1, MAXZ, 7, 9999999),
    (1, 12, 4, 0, 3), (1, -7, 2, 0, -3), (1, 1, 3, 7, 3333333), (1, 0, 5, 2, 0), (1, MAXZ, 10, 1, MAXZ), (1, -100, 7, 2, -1428),
]
# Ueberlauf: (mod, a, b, p1); b = 0 oder |Ergebnis| > 2^31 - 1
UEBER = [(0, 5, 0, 0), (1, 0, 0, 3), (0, 215, 1, 7), (1, -MAXZ, 9, 1)]


def soll(a, b, p1):
    """Referenz: exakte Rechnung, Ergebnis Z oder None bei Ueberlauf."""
    if b == 0: return None
    q = (abs(a) * 10 ** p1) // abs(b)
    if q > MAXZ: return None
    return q if (a < 0) == (b < 0) else -q


for m, a, b, p1, s in HAND:
    assert soll(a, b, p1) == s, ('Referenz weicht von Handwert ab', m, a, b, p1, soll(a, b, p1), s)
for m, a, b, p1 in UEBER:
    assert soll(a, b, p1) is None, ('kein Ueberlauf', m, a, b, p1)
# Streufaelle (nur ohne Ueberlauf)
faelle = [(m, a, b, p1) for m, a, b, p1, _ in HAND]
random.seed(8205)
while len(faelle) < 90:
    p1 = random.randrange(8)
    a = random.choice([1, -1]) * random.randrange(1, 1 << random.randrange(2, 32))
    b = random.choice([1, -1]) * random.randrange(1, 1 << random.randrange(2, 32))
    if abs(a) > MAXZ or abs(b) > MAXZ or soll(a, b, p1) is None: continue
    faelle.append((random.randrange(2), a, b, p1))

# Rumpf des Bausteins
quelle = open(BST, encoding='utf-8').read().split('\n')
i0 = next(i for i, z in enumerate(quelle) if z.strip() == 'start' or z.split(';')[0].strip() == 'start') + 1
i1 = next(i for i, z in enumerate(quelle) if z.startswith('; Hilfscode'))
rumpf = quelle[i0:i1]
try:
    BZ_UEBER = bz_ueber(rumpf)
except (StopIteration, SystemExit):     # Baustein ohne Fenster (alter Stand): nur fuer die Zeitmessung
    BZ_UEBER = 0


def wort(z): return (2 * z) & M33


def rahmen(name, liste, ueber):
    L = []; a = L.append
    a('; %s.asm - direkter Testrahmen fuer B 5.5 (Baustein bei Hauptleitadresse 0, Aufruf 025 einspr_o / einspr_m mit p1 im Aufrufwort) - erzeugt von gen/%s_gen.py, nicht von Hand aendern' % (name, name))
    a('; %d Faelle; Ergebniszellen ab 03000 (je Fall: AC nach dem Aufruf, R1, R3)%s' % (len(liste), '; Halt am kuenstlichen Ueberlauf' if ueber else ''))
    a('                start                    ; Zaehlung beginnt bei 0000')
    a('                000     anf_d            ; Zelle 0000: Sprung zum Testrahmen')
    L.extend(rumpf)
    a('anf_d:')
    daten = []; pruef = []
    for k, (m, x, y, p1) in enumerate(liste):
        base = 0o3000 + 3 * k
        a('                211     za%d             ; AC := a (Wort = 2 * Z)' % k)
        a('                240     r1               ; R1 := a')
        a('                211     zb%d             ; AC := b' % k)
        a('                240     r3               ; R3 := b')
        a('                dw      0%o   ; Aufrufwort p1=%d, %s' % ((p1 << 30) | ((EM if m else EO) << 9) | 0o25, p1, '7541 (einspr_m)' if m else '7540 (einspr_o)'))
        a('                240     e%d              ; Ergebnis (AC) ablegen' % k)
        a('                211     r1               ; R1')
        a('                240     ef%d' % k)
        a('                211     r3               ; R3')
        a('                240     eg%d' % k)
        daten.append('za%d:            dw      0%o   ; a = %d' % (k, wort(x), x))
        daten.append('zb%d:            dw      0%o   ; b = %d' % (k, wort(y), y))
        daten.append('e%d:             abs     0%o' % (k, base)); daten.append('ef%d:            abs     0%o' % (k, base + 1)); daten.append('eg%d:            abs     0%o' % (k, base + 2))
        s = soll(x, y, p1)
        if s is not None:
            res = wort(s)
            pruef.append('; %04o: %011o   # Fall %d AC: %d : %d * 10^%d = %d' % (base, res, k, x, y, p1, s))
            pruef.append('; %04o: %011o   # Fall %d R1' % (base + 1, res if m else wort(x), k))
            pruef.append('; %04o: %011o   # Fall %d R3' % (base + 2, wort(y), k))
    return L, daten, pruef


def main(name):
    if name == 'direkt':
        liste, ueber = faelle, False
    else:
        liste, ueber = [UEBER[int(name[-1]) - 1]], True
    L, daten, pruef = rahmen(name, liste, ueber)
    L.append('                020     0                ; Stopp')
    L.extend(daten)
    L.append('ende:           end')
    L.append('')
    L.append(';#PRUEFE-START')
    L.append('; BZ=%04o AC=40000000000 FUE=1 US=0   # Halt wegen Ueberlauf (kuenstlicher Ueberlauf: 2^32 - 1 + 1), Addition in Zelle %04o' % (BZ_UEBER, BZ_UEBER - 2) if ueber else '; US=1')
    if ueber:
        m, x, y, p1 = liste[0]
        L.append('; 7773: %011o   # R1 unveraendert' % wort(x))
        L.append('; 7774: %011o   # R3 unveraendert' % wort(y))
    L.extend(pruef)
    L.append(';#PRUEFE-ENDE')
    open(os.path.join(OUT, name + '.asm'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    print('%s.asm: %d Faelle' % (name, len(liste)))


