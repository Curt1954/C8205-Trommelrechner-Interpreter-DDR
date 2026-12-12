#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_platz.py - Platzierer fuer den Code und die Arbeitszellen von B 4.4 (Version 0.01-002, 06.12.2026)

Zweck: Befehle und Arbeitszellen so auf Sektoren legen, dass moeglichst jeder Befehl des Anlaufs ideale 5 Wortzeiten kostet (statt 37 mit einer verlorenen Umdrehung).
Verfahren: Der Code wird in Abschnitte zerlegt (Ende nach jedem unbedingten Sprung 000), jeder Abschnitt, jede Konstante und jede Arbeitszelle (ausser X, X1) ist frei
           verschiebbar. Bewertet wird die Wortzeit der aufgezeichneten Anlaufpfade (Taktprotokoll der Zeitmessung) nach dem Zeitmodell der Trommel
           (testscripte/trommel_zeitmodell.py: Sektor n liegt bei Takt 5n mod 32; Sprung: naechstes Holen 4 Takte nach dem Holen; Einzelbefehl: Operandzugriff ab +2,
           naechstes Holen 2 Takte danach). Suche: Simulated Annealing, Ergebnis gen/bst4_4_platz.json (wird vom Generator gelesen, wenn der Hash des Codes stimmt).

Aufruf:  python3 gen/bst4_4_platz.py [--takt .../takt.tsv] [--iter N] [--seed S] [--lambda L] [--pruefen]
         --pruefen: nur das Modell gegen die Messung vergleichen (Grundlage = Platzierung ohne Plan)
Vorher muss die Zeitmessung mit dem Stand OHNE Plan gelaufen sein (B44_OHNE_PLATZ=1 python3 gen/bst4_4_gen.py; bst4_4_zeitmessung.py --arbeit ORDNER --behalten).
"""
import argparse, json, math, os, random, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
os.environ['B44_OHNE_PLATZ'] = '1'
import bst4_4_gen as G

HLA = 0o2000
JUMPS = ('000', '040', '050', '140', '170')
BIS_ZELLEN = ('aw', 'nsp', 'nz', 'nv', 'dum')      # Arbeitszellen auf Zellen der Tabelle 11 (das BIS belegt sie selbst): bleiben an ihrer Stelle


def warte(tb, s):
    return tb + ((5 * s - tb) % 32)


def lade_pfade(takt):
    """Anlaufpfade: Liste je Aufruf von (Holadresse, Operationscode, Adressteil) von 025 7557 bis zum ersten 030, ohne den 030."""
    bef, cur = [], None
    for l in open(takt, encoding='utf-8'):
        if l.startswith('#'): continue
        c = l.rstrip('\n').split('\t')
        if c[2] == 'L' and c[3] == '9':
            cur = {'fa': int(c[10], 8) if c[10] != '-' else None, 'op': None, 'br': None, 'vt': None}; bef.append(cur)
        elif c[2] == 'T' and c[3] == '15' and cur is not None and cur['vt'] is None:
            cur.update(vt=int(c[1]), op=c[7], br=int(c[6], 8))
    bef = [b for b in bef if b['vt'] is not None]
    pfade, i = [], 0
    while i < len(bef):
        if bef[i]['op'] == '025' and bef[i]['br'] == 0o7557:
            j = i + 1
            while j < len(bef) and bef[j]['op'] != '030': j += 1
            if j < len(bef): pfade.append((bef[i:j + 1], bef[j]['vt'] - bef[i]['vt']))
            while j < len(bef) and not (bef[j]['op'] == '030' and bef[j]['br'] == 0o2720): j += 1
            i = j
        i += 1
    return pfade


def zellen_und_abschnitte(L):
    """Zerlegt den Codebereich der Zeilen L in Zellen (Index = Reihenfolge) und Abschnitte; liefert (zellen, abschnitte, basis_alt)."""
    zellen = G.codezellen(L)
    abschn, cur = [], []
    for i, z in enumerate(zellen):
        cur.append(i)
        if z['op'] == '000':
            abschn.append(cur); cur = []
    if cur: abschn.append(cur)
    return zellen, abschn


class Modell:
    def __init__(self, zellen, abschn, pfade):
        self.zellen, self.abschn = zellen, abschn
        self.alt = {z['adr']: i for i, z in enumerate(zellen)}          # relative Altadresse -> Zellenindex
        self.work0 = sorted(a for n, a in G.ABSZ.items() if n not in ('X', 'X1'))
        self.fest = {G.ABSZ['X'], G.ABSZ['X1']}
        self.work_dauer = sorted(a for n, a in G.PERSIST.items() if n not in ('X', 'X1'))   # jw0 bis jw9: von init_44 angelegt, vom BIS nie belegt
        # Nur die freien Zellen (nicht in Tabelle 11) tauschen: aw, nsp, nz, nv, dum liegen auf Zellen, die das BIS bei jedem Eintritt und im Druckunterprogramm selbst belegt
        # (mit einer freien Zelle getauscht, ueberschreibt das BIS beim Druck unsere Variable: Abbruch rc 8, BZ 0236)
        self.work_temp = sorted(a for n, a in G.TEMP.items() if n not in BIS_ZELLEN)
        # Pfade in Verweise uebersetzen
        self.pfade = []
        gew = {}
        for p, _ in pfade:
            schritte = tuple(self.ref(b) for b in p)
            gew[schritte] = gew.get(schritte, 0) + 1
        for schritte, w in gew.items(): self.pfade.append((schritte, w))

    def ref(self, b):
        def r(a):
            if a is None: return ('x', 0)
            if HLA <= a < HLA + 0o1000 and (a - HLA) in self.alt: return ('c', self.alt[a - HLA])
            if a in G.ABSZ.values(): return ('w', a)
            return ('x', a)
        return (r(b['fa']), b['op'], r(b['br']))

    def zeit(self, pos, wmap):
        """Gewichtete Summe der Anlaufzeiten (Wortzeiten) bei Lage pos (Zellenindex -> relative Adresse) und Arbeitszellenabbildung wmap."""
        def sek(rf):
            k, v = rf
            if k == 'c': return pos[v] & 31
            if k == 'w': return wmap.get(v, v) & 31
            return v & 31
        gesamt = 0
        for schritte, w in self.pfade:
            tb = None; t0 = None
            for fa, op, br in schritte:
                tf = warte(0 if tb is None else tb, sek(fa))
                if t0 is None: t0 = tf
                if op == '030': break
                if op in JUMPS: tb = tf + 4
                else: tb = warte(tf + 2, sek(br)) + 2
            gesamt += w * ((tf if op == '030' else tb) - t0)
        return gesamt


def suche(m, iters, seed, lam):
    rnd = random.Random(seed)
    n = len(m.zellen)
    pos = {i: z['adr'] for i, z in enumerate(m.zellen)}
    wmap = {a: a for a in m.work0}
    ende = max(pos.values()) + 1
    LIM = ende + 0o140                                  # Platz zum Verteilen
    belegt = {}
    for i, a in pos.items(): belegt[a] = i
    def kosten(p, wm):
        return m.zeit(p, wm) + lam * (max(p.values()) + 1)
    c = kosten(pos, wmap)
    best, bestpos, bestw = c, dict(pos), dict(wmap)
    # Abschnitte, deren Zellen im Pfad vorkommen, bevorzugt bewegen
    T0 = 400.0
    for it in range(iters):
        T = T0 * (1 - it / iters) + 1e-3
        if rnd.random() < 0.75:
            ab = m.abschn[rnd.randrange(len(m.abschn))]
            ziel = rnd.randrange(1, LIM - len(ab) + 1)
            altadr = [pos[i] for i in ab]
            neu = [ziel + k for k in range(len(ab))]
            ok = all((a not in belegt) or (belegt[a] in ab) for a in neu)
            if not ok: continue
            for i in ab: del belegt[pos[i]]
            for k, i in enumerate(ab): pos[i] = neu[k]; belegt[neu[k]] = i
            c2 = kosten(pos, wmap)
            if c2 <= c or rnd.random() < math.exp((c - c2) / T): c = c2
            else:
                for i in ab: del belegt[pos[i]]
                for k, i in enumerate(ab): pos[i] = altadr[k]; belegt[altadr[k]] = i
        else:
            klasse = m.work_dauer if rnd.random() < 0.4 else m.work_temp     # Dauerzellen nur untereinander tauschen (sie duerfen kein Eintrittszelle des BIS sein)
            a, b = rnd.sample(klasse, 2)
            wmap[a], wmap[b] = wmap[b], wmap[a]
            c2 = kosten(pos, wmap)
            if c2 <= c or rnd.random() < math.exp((c - c2) / T): c = c2
            else: wmap[a], wmap[b] = wmap[b], wmap[a]
        if c < best: best, bestpos, bestw = c, dict(pos), dict(wmap)
    return best, bestpos, bestw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--takt', default='/home/claude/zm/mess/takt.tsv')
    ap.add_argument('--iter', type=int, default=40000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--lambda', dest='lam', type=float, default=0.5)
    ap.add_argument('--pruefen', action='store_true')
    ap.add_argument('--aus', default=os.path.join(HIER, 'bst4_4_platz.json'))
    a = ap.parse_args()
    L, k = G.baustein()
    zellen, abschn = zellen_und_abschnitte(L)
    pfade = lade_pfade(a.takt)
    m = Modell(zellen, abschn, pfade)
    pos0 = {i: z['adr'] for i, z in enumerate(zellen)}
    w0 = {x: x for x in m.work0}
    gem = sum(w * 1 for _, w in m.pfade)
    mod0 = m.zeit(pos0, w0)
    mess = sum(t for _, t in pfade)
    print('Pfade: %d Aufrufe, %d verschiedene; Modell (Ausgangslage) %d WZ, gemessen %d WZ (Summe aller Aufrufe)' % (len(pfade), len(m.pfade), mod0, mess))
    if a.pruefen: return 0
    best, bpos, bw = suche(m, a.iter, a.seed, a.lam)
    print('Platzierung: Modell %d WZ (Summe aller Aufrufe; Mittel je Aufruf %.0f WZ = %.0f ms), hoechste Adresse %04o (vorher %04o)' % (
        m.zeit(bpos, bw), m.zeit(bpos, bw) / len(pfade), m.zeit(bpos, bw) / len(pfade) * 0.104, max(bpos.values()), max(pos0.values())))
    plan = {'hash': G.codehash(zellen), 'code': {str(i): v for i, v in bpos.items()},
            'work': {n: bw.get(ad, ad) for n, ad in G.ABSZ.items() if n not in ('X', 'X1')}}
    json.dump(plan, open(a.aus, 'w'), indent=0)
    return 0


if __name__ == '__main__':
    sys.exit(main())
