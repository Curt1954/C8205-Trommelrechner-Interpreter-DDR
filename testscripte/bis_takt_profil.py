#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_takt_profil.py - Profil eines Taktprotokolls (takt.tsv, Messung mit bis_lesegeschwindigkeit.py --behalten) je Befehlsadresse.
Version: BP-001 (29.11.2026)
Aufruf: python3 testscripte/bis_takt_profil.py <takt.tsv> top [N]      die N groessten Posten (Summe der Takte von Phase III bis Phase III des Folgebefehls)
        python3 testscripte/bis_takt_profil.py <takt.tsv> adr          alle Adressen
        python3 testscripte/bis_takt_profil.py <takt.tsv> trace <von> <anzahl>   Befehlsfolge ab lfd. Nr.
Der Ordner mit takt.tsv steht nach  bis_lesegeschwindigkeit.py ... --behalten  auf stderr.
"""
# Profil des Taktprotokolls: je Befehlsadresse Anzahl, Summe der Takte (Phase III bis Phase III des Folgebefehls), Anteil
import sys, collections
f = sys.argv[1]
rows = []   # (vt_III, adr, op, br)
cur_adr = None
pend = None
with open(f) as fh:
    for line in fh:
        if line.startswith('#'): continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 11: continue
        lfd, vt, art, kn, ph = p[0], int(p[1]), p[2], p[3], p[4]
        if art == 'L' and kn == '9':
            cur_adr = p[10]
        elif art == 'T' and kn == '15':
            rows.append((vt, cur_adr, p[7], p[6]))
tot = collections.Counter(); cnt = collections.Counter(); opx = {}
for i in range(len(rows)-1):
    vt, a, op, br = rows[i]
    d = rows[i+1][0] - vt
    tot[a] += d; cnt[a] += 1; opx[a] = (op, br)
sumt = sum(tot.values())
print('Befehle', len(rows), 'Summe Takte', sumt)
mode = sys.argv[2] if len(sys.argv) > 2 else 'top'
if mode == 'top':
    for a, t in tot.most_common(int(sys.argv[3]) if len(sys.argv) > 3 else 40):
        print('%s  op=%s br=%s  n=%6d  mittel=%6.1f  summe=%8d  %5.1f%%' % (a, opx[a][0], opx[a][1], cnt[a], t/cnt[a], t, 100*t/sumt))
elif mode == 'adr':
    for a in sorted(tot):
        print('%s  op=%s br=%s  n=%6d  mittel=%6.1f  summe=%8d  %5.1f%%' % (a, opx[a][0], opx[a][1], cnt[a], t:=tot[a]/cnt[a], tot[a], 100*tot[a]/sumt))
elif mode == 'trace':
    start = int(sys.argv[3]); n = int(sys.argv[4])
    for i in range(start, start+n):
        vt, a, op, br = rows[i]
        print('%5d vt=%8d  %s %s %s  dt=%3d' % (i, vt, a, op, br, rows[i+1][0]-vt))
