#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_ziffernschleife.py - Ziffernschleife des BIS-Minimalprogramms: Ziffernhaeufigkeit, gemessene Schleifenzeit je Ziffer, Zeitmodell.
Version: ZS-001 (29.11.2026). Nur Rechnung, aendert kein Programm.
Aufruf:
  python3 testscripte/bis_ziffernschleife.py zaehlen BAND.obj [...]      Haeufigkeit der Schleifenziffern 0..7 (Ziffern nach K1 und K2)
  python3 testscripte/bis_ziffernschleife.py messen <takt.tsv> [ADR]     gemessene Takte je Durchlauf je Ziffer (ADR = Adresse von 016 tab, oktal, Vorgabe 0046)
  python3 testscripte/bis_ziffernschleife.py modell [A [B]]              Takte je Ziffer im Zeitmodell: 016 tab auf Sektor A (Vorgabe 6), Sprungzelle I3 auf Sektor B (Vorgabe 8)
  python3 testscripte/bis_ziffernschleife.py kette p0 .. p7              beste Kette aus k Dreierschleifen (k = 1 bis 6) fuer eine Ziffernverteilung
Zeitmodell (siehe C8205-Schleifenoptimierung_Eingabeschleife.md Abschnitt 2): Sektor s liegt bei Takt 5*s mod 32; Befehl mit Operand: Holen, III, IV, Zugriff, I, II;
Sprung 4 Takte; Operand der Ziffer d liegt auf Sektor d (tab = 0300, Sektor 0). Eine Dreierschleife (016 tab, 006, 006) hat immer die Periode 32 oder 64 Takte.
"""
import sys, collections, glob

pos = lambda s: (5 * s) % 32
def w(t, s): return (pos(s % 32) - t) % 32
INF = 10 ** 9

def zeichen(pfad):
    out = []
    for z in open(pfad, encoding='utf-8').read().split():
        if len(z) != 8 or set(z) - set('01'): continue
        _, v, u, _, b8, b4, b2, b1 = [int(c) for c in z]
        out.append(v * 0o40 + u * 0o20 + b8 * 8 + b4 * 4 + b2 * 2 + b1)
    return out

def schleifenziffern(codes):
    h = collections.Counter(); wort = []
    def ende():
        if len(wort) >= 2 and wort[0] <= 9:
            for c in wort[2:]:
                if c <= 7: h[c] += 1
    for c in codes:
        if c == 0o73: continue                      # Komma
        if c == 0o12 or c == 0o61: wort.clear(); continue   # ZR, /
        if c in (0o33, 0o15, 0o72, 0o75): ende(); wort.clear(); continue   # Wortende
        wort.append(c)
    return h

def periode(a, b, d, a2=None):
    """Zeit vom Holen von 016 tab (Sektor a) bis zum Holen der naechsten 016 tab (Sektor a2, Vorgabe a); I2 auf a+1 springt nach b, I3 auf b springt nach a2."""
    a2 = a if a2 is None else a2
    t = pos(a); t0 = t
    t += 2; t += w(t, d); t += 2        # 016 tab: III, IV, Operand (Sektor d), I, II
    t += w(t, a + 1); t += 4            # I2: 006, Sprung
    t += w(t, b); t += 4                # I3: 006, Sprung
    t += w(t, a2)
    return t - t0

def kante(a, a2, p):
    best = (INF, None)
    for b in range(32):
        if b in (a % 32, (a + 1) % 32): continue
        c = sum(p[d] * periode(a, b, d, a2) for d in range(8))
        if c < best[0]: best = (c, b)
    return best

def kette(p, K=6):
    E = [[kante(a, a2, p) for a2 in range(32)] for a in range(32)]
    D = [[[INF] * 32 for _ in range(32)] for _ in range(K + 1)]
    for a in range(32): D[0][a][a] = 0
    for k in range(1, K + 1):
        for a in range(32):
            for x in range(32):
                if D[k - 1][a][x] >= INF: continue
                for y in range(32):
                    c = D[k - 1][a][x] + E[x][y][0]
                    if c < D[k][a][y]: D[k][a][y] = c
    return [(k,) + min((D[k][a][a] / k, a) for a in range(32)) for k in range(1, K + 1)]

def main(arg):
    if not arg: print(__doc__); return 2
    cmd = arg[0]
    if cmd == 'zaehlen':
        gesamt = collections.Counter()
        for pat in arg[1:]:
            for f in sorted(glob.glob(pat)) or [pat]:
                h = schleifenziffern(zeichen(f)); gesamt += h; n = sum(h.values())
                if n: print('%-50s %6d  %s' % (f.split('/')[-1], n, ' '.join('%d:%.3f' % (d, h[d] / n) for d in range(8))))
        n = sum(gesamt.values())
        if n: print('%-50s %6d  %s' % ('GESAMT', n, ' '.join('%d:%.3f' % (d, gesamt[d] / n) for d in range(8))))
    elif cmd == 'messen':
        adr = int(arg[2], 8) if len(arg) > 2 else 0o46
        bz = '%04o' % (adr + 1)
        ev = []; last = None; pend = False
        for line in open(arg[1]):
            if line[0] == '#': continue
            p = line.rstrip('\n').split('\t')
            if len(p) < 11: continue
            if p[2] == 'T' and p[3] == '31' and p[5] == bz and p[7] == '216': last = int(p[1]); pend = True
            elif p[2] == 'L' and p[3] == '32' and pend and p[5] == bz: ev.append((last, int(p[10], 8) - 0o300)); pend = False
        per = collections.defaultdict(collections.Counter)
        for (v0, d0), (v1, _) in zip(ev, ev[1:]):
            if v1 - v0 <= 70: per[d0][v1 - v0] += 1
        print('Ausfuehrungen von 016 tab:', len(ev))
        for d in sorted(per): print(' Ziffer %d: Takte je Durchlauf %s' % (d, dict(per[d])))
    elif cmd == 'modell':
        a = int(arg[1]) if len(arg) > 1 else 6; b = int(arg[2]) if len(arg) > 2 else 8
        print('016 tab auf Sektor %d, I3 auf Sektor %d: Takte je Ziffer 0..7:' % (a, b), [periode(a, b, d) for d in range(8)])
    elif cmd == 'kette':
        p = [float(x) for x in arg[1:9]]; s = sum(p); p = [x / s for x in p]
        for k, m, a in kette(p): print('k=%d: Mittel %.2f Takte je Ziffer (Start Sektor %d)' % (k, m, a))
    else:
        print(__doc__); return 2
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
