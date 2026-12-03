#!/usr/bin/env python3
"""grafik_pfad_takte.py - Takte je Befehl aus einem GRAFIK-Taktprotokoll (--taktprotokoll DATEI)

Aufruf: python3 testscripte/grafik_pfad_takte.py PROTOKOLL.tsv START_ADRESSE_OKTAL
Wertet ab der LETZTEN Ausfuehrung des Befehls auf START_ADRESSE aus: je Befehl die Takte von Phase III bis zur Phase III
des naechsten Befehls (enthaelt die Wartezeit auf den naechsten Befehl) und die Summe bis Phase III des letzten Befehls.
Beispiel: python3 testscripte/grafik_pfad_takte.py takt.tsv 3006
"""
import sys
rows = []
for l in open(sys.argv[1], encoding='utf-8'):
    if l.startswith('#'): continue
    c = l.rstrip('\n').split('\t')
    rows.append(dict(vt=int(c[1]), art=c[2], kn=int(c[3]), op=c[7], br=c[6], adr=c[10]))
bef, cur = [], None
for r in rows:
    if r['art'] == 'L' and r['kn'] == 9:           # Befehl holen
        cur = {'adr': r['adr'], 'vt3': None, 'op': None, 'br': None}; bef.append(cur)
    elif r['art'] == 'T' and r['kn'] == 15 and cur is not None and cur['vt3'] is None:   # Phase III
        cur.update(vt3=r['vt'], op=r['op'], br=r['br'])
start = sys.argv[2].lstrip('0') or '0'
idx = [i for i, b in enumerate(bef) if b['adr'].lstrip('0') == start][-1]
tot = 0
for i in range(idx, len(bef)):
    t = bef[i + 1]['vt3'] - bef[i]['vt3'] if i + 1 < len(bef) else 0
    tot += t
    print(f"{bef[i]['adr']}  {bef[i]['op']} {bef[i]['br']}  {t:3d}")
print('Summe bis Phase III des letzten Befehls:', tot)
