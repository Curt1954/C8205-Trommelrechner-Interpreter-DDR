#!/usr/bin/env python3
"""trommel_zeitmodell.py - Zeitmodell der C8205-Trommel und Suche der besten Sektorlage (11.11.2026)

Modell (am Taktprotokoll des GRAFIK-Interpreters geeicht, Holzeiten stimmen auf den Takt):
  - Sektor n liegt bei Takt 5*n mod 32 unter dem Kopf; ein Zugriff wartet, bis sein Sektor da ist.
  - Sprung (000, genommenes 140/170): naechstes Holen beginnt 4 Takte nach dem Holen des Sprungs.
  - 211 (Einzelbefehl): Operandzugriff ab Takt +2, naechstes Holen beginnt 2 Takte nach dem Operandzugriff.
  - 330 (Vergleich):    Operandzugriff ab Takt +1, naechstes Holen beginnt 3 Takte nach dem Operandzugriff.
Gemessen wird vom Holen des Sprungs 3006 (Sektor 6) bis zum Ende von 211 wort_erg.

Aufruf (aus dem Projektverzeichnis):
  python3 testscripte/trommel_zeitmodell.py            # Pruefung gegen die Messung, dann Suche (alle Varianten)
  python3 testscripte/trommel_zeitmodell.py --frei     # zusaetzlich: optimale Lagen in freien Zellen 3000-3077
Andere Programme: lauf() und pfad() nach dem Muster anpassen (Befehlsfolge als Liste (typ, Sektor, Operandsektor)).
Ablauf der Eichung/Messung: testscripte/grafik_pfad_takte.py und testscripte/grafik_messen_pfad.sh.
"""
import itertools, sys

def warte(tb, sektor):
    """Erster Zeitpunkt >= tb, an dem der Sektor unter dem Kopf liegt."""
    return tb + ((5 * sektor - tb) % 32)

# feste Operandsektoren in eingabeprogramm_wort2z: z1 7603, z2 7605, wort_erg 7636, k_zwei 3102, k_neun 3111
SZ1, SZ2, SWE, SKZ, SKN = 0o03, 0o05, 0o36, 0o02, 0o11
TF0 = 1086        # Holzeit des Sprungs 3006 im Protokoll (Sektor 6: 5*6 = 30 = 1086 mod 32)

def lauf(folge, tb):
    """folge: Liste (typ, befehlssektor, operandsektor), typ J=Sprung, E=211, V=330; tb = Beginn des ersten Holens.
    Rueckgabe: (Beginn des Holens nach dem letzten Befehl, Liste der Holzeiten)"""
    zeiten = []
    for typ, sb, so in folge:
        tf = warte(tb, sb); zeiten.append(tf)
        if typ == 'J':   tb = tf + 4
        elif typ == 'E': tb = warte(tf + 2, so) + 2
        elif typ == 'V': tb = warte(tf + 1, so) + 3
    return tb, zeiten

def pfad(sA, sB, sC, fA=None, fB=None):
    """Hauptpfad der Pruefung. Block A: 211 z1, [Fuellsprung], 330 k_zwei, 140 ok1; Block B: 211 z2, [Fuellsprung],
    330 k_neun, 140 ok2; Block C: 211 wort_erg. fA = Sektor des Blocks hinter dem Fuellsprung A (330 k_zwei), fB entsprechend fuer B."""
    f = [('J', 6, None)]
    if fA is None: f += [('E', sA, SZ1), ('V', (sA + 1) % 32, SKZ), ('J', (sA + 2) % 32, None)]
    else:          f += [('E', sA, SZ1), ('J', (sA + 1) % 32, None), ('V', fA, SKZ), ('J', (fA + 1) % 32, None)]
    if fB is None: f += [('E', sB, SZ2), ('V', (sB + 1) % 32, SKN), ('J', (sB + 2) % 32, None)]
    else:          f += [('E', sB, SZ2), ('J', (sB + 1) % 32, None), ('V', fB, SKN), ('J', (fB + 1) % 32, None)]
    return f + [('E', sC, SWE)]

def takte(*a, **k):
    return lauf(pfad(*a, **k), TF0)[0] - TF0

def suche(fn, args):
    return min(((fn(*x), x) for x in args), key=lambda t: t[0])

def oktal(t): return tuple(f'{v:o}' for v in t)

if __name__ == '__main__':
    R = range(32)
    t = takte(0o32, 0o13, 0o27)
    print('Pruefung gegen Messung (pruef 3032, ok1 3053, ok2 3027): Modell', t, 'Takte, gemessen 154', 'OK' if t == 154 else 'ABWEICHUNG')
    print('Suche (Takte, Sektoren oktal):')
    print('  ohne Fuellsprung (A,B,C)          :', suche(lambda a, b, c: takte(a, b, c), itertools.product(R, R, R)))
    print('  Fuellsprung z1/k_zwei (A,A2,B,C)   :', suche(lambda a, a2, b, c: takte(a, b, c, fA=a2), itertools.product(R, R, R, R)))
    print('  Fuellsprung z2/k_neun (A,B,B2,C)   :', suche(lambda a, b, b2, c: takte(a, b, c, fB=b2), itertools.product(R, R, R, R)))
    print('  beide Fuellsprung (A,A2,B,B2,C)    :', suche(lambda a, a2, b, b2, c: takte(a, b, c, fA=a2, fB=b2), itertools.product(R, R, R, R, R)))
    print('  (Sektoren in der Ausgabe dezimal; gewaehlt: A 024=20, B 013=11, B2 017=15, C 04=4 -> 90 Takte)')
    if '--frei' in sys.argv:
        fest = set()
        for lo, hi in [(0o3000, 0o3006), (0o3010, 0o3014), (0o3020, 0o3020), (0o3023, 0o3026), (0o3040, 0o3047), (0o3052, 0o3052), (0o3073, 0o3073)]:
            fest.update(range(lo, hi + 1))
        frei = [a for a in range(0o3000, 0o3100) if a not in fest]
        def starts(L):
            d = {}
            for a in frei:
                if all((a + i) in frei for i in range(L)): d.setdefault(a % 32, []).append(a)
            return d
        SA, SB, SB2, SC = starts(6), starts(2), starts(5), starts(2)
        opt = [x for x in itertools.product(R, R, R, R) if takte(x[0], x[1], x[3], fB=x[2]) == 90]
        print('optimale Lagen (A,B,B2,C, dezimal):', opt)
        for a, b, b2, c in opt:
            print('  A', [f'{x:o}' for x in SA.get(a, [])] or '-', 'B', [f'{x:o}' for x in SB.get(b, [])] or '-',
                  'B2', [f'{x:o}' for x in SB2.get(b2, [])] or '-', 'C', [f'{x:o}' for x in SC.get(c, [])] or '- (andere Spur, z. B. 3304)')
