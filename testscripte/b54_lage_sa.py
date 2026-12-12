#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""b54_lage_sa.py - Testzweck: sucht fuer den BIS-Baustein B 5.4 eine schnellere Lage als die Kettensuche in b54_lage.py.

Verfahren: Der Aufbau (KETTEN, Konstanten, freie Arbeitszellen) kommt aus b54_lage.py. Aus vielen Zufallsfaellen wird gezaehlt,
wie oft jeder Befehl auf jeden Nachfolger folgt; weil die Trommelstellung nach jedem Befehl allein von den Sektoren abhaengt, ist die
Summe (Anzahl * Dauer des Uebergangs) die Modellzeit der Lage, unabhaengig von der Reihenfolge, in der gelegt wurde.
Danach oertliche Suche (simuliertes Abkuehlen) ueber die ganze Lage: Kettenstuecke verschieben, trennen (Fuellsprung), vereinigen,
Konstantenkopien verschieben/anlegen/entfernen, Arbeitszellen tauschen. Fest bleiben einspr_o (0001), einspr_m (0004), Tabelle oben.
Mit gleicher Zugzahl und gleichem Keim kommt dieselbe Lage heraus.

Aufruf (aus dem Projektstamm):
  python3 testscripte/b54_lage_sa.py bewerten [<asm>]                 Modellzeit einer erzeugten bst5_4.asm
  python3 testscripte/b54_lage_sa.py suchen <zuege> <keim> [<von.asm> [<ziel.asm>]]
        <von.asm>: Ausgangslage (Vorgabe: die Ablage), <ziel.asm>: Ausgabe (Vorgabe: die Ablage; nur geschrieben, wenn besser)
"""
import math, os, random, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import b54_lage as B

ABLAGE = os.path.join(HIER, '..', 'Assembler', 'BIS-Bausteine', 'Bst5.4', 'bst5_4.asm')
W = B.W
TABA = W - 8
PH = [(5 * s) % 32 for s in range(32)]
MAXZ = (1 << 31) - 1
KETTEN = [(m, b) for m, _, b in B.FIXKETTEN] + [(m, b) for m, _, b in B.KETTEN]

# ---- Knoten: je Befehl des Aufbaus einer ----
NOP, NOD, NKETTE, NIDX = [], [], [], []
KOPFKN = {}
for marke, bef in KETTEN:
    KOPFKN[marke] = len(NOP)
    for i, (op, od, _) in enumerate(bef):
        NOP.append(op); NOD.append(od); NKETTE.append(marke); NIDX.append(i)
N = len(NOP)
RS = N                                          # gedachter Knoten: Rueckkehrwort in rs
NX = [n + 1 if n + 1 < N and NKETTE[n + 1] == NKETTE[n] else -1 for n in range(N)]
FEST_KN = [n for n in range(N) if NKETTE[n] in ('einspr_o', 'einspr_m')]


# ---- Ablauf eines Aufrufs (Entscheidungen wie im Baustein), Ergebnis: Liste der Knoten ----
def spur(a, b, p1, mod, weg):
    def lauf(kette, von, bis):
        k = KOPFKN[kette]
        weg.extend(range(k + von, k + bis + 1))

    def ganz(kette, ab=0):
        k = KOPFKN[kette]
        n = k + ab
        while n >= 0:
            weg.append(n); n = NX[n]

    def idx(kette, ziel, ab=0):
        """Index des (ersten) Befehls ab <ab>, dessen Operand @ziel ist."""
        k = KOPFKN[kette]
        n = k + ab
        while NOD[n] != '@' + ziel:
            n = NX[n]
        return n - k

    def schluss():
        if mod:
            ganz('esp')
        else:
            lauf('esp', 0, idx('esp', 'eend'))
        ganz('eend')
        weg.append(RS)

    ganz('einspr_m' if mod else 'einspr_o')
    if a == 0:
        lauf('beginn', 0, idx('beginn', 'esp')); schluss(); return
    if a > 0:
        lauf('beginn', 0, idx('beginn', 'aw'))
    else:
        ganz('beginn')
    if b == 0:
        lauf('aw', 0, idx('aw', 'esp')); schluss(); return
    if b > 0:
        lauf('aw', 0, idx('aw', 'bw'))
    else:
        ganz('aw')
    if abs(b) >= abs(a):
        lauf('bw', 0, idx('bw', 'ma')); ganz('ma'); zm, zc = abs(a), abs(b)
    else:
        ganz('bw'); zm, zc = abs(b), abs(a)
    x = 2 * zm + 1                               # |m| + 1 (Wort)
    for _ in range(32 - x.bit_length()):         # Schleife 214 c_null, 050 @fl bis Bit 32
        lauf('fl', 0, 1)
    ganz('fl')                                   # letzter Durchlauf, endet wie HEADM (040 @m1, 000 @m0)
    bits = [(zm >> i) & 1 for i in range(zm.bit_length() - 2, -1, -1)] + [None]   # None = Endmarke
    lo, hi = zc, 0
    za = zc

    def kopfwahl(bit):
        # der zuletzt angehaengte Kopf endet mit 000 @m0; bei Bit 1 (oder Endmarke) faellt dieser Befehl weg
        if bit != 0:
            weg.pop()

    for bit in bits:
        kopfwahl(bit)
        if bit == 0:
            v = 2 * lo
            if v - (1 << 31) < 0:
                lauf('m0', 0, idx('m0', 'm0n')); ganz('m0n'); lo = v; hi = 2 * hi
            else:
                ganz('m0'); lo = v - (1 << 31); hi = 2 * hi + 1
        elif bit is None:
            lauf('m1', 0, idx('m1', 'mfert'))
        else:
            v = 2 * lo + za
            if 2 * lo - (1 << 31) < 0:
                lauf('m1', 0, idx('m1', 'm1n'))
                if v - (1 << 31) < 0:
                    lauf('m1n', 0, idx('m1n', 'm1o')); ganz('m1o'); lo = v; hi = 2 * hi
                else:
                    ganz('m1n'); lo = v - (1 << 31); hi = 2 * hi + 1
            elif v - (1 << 32) < 0:
                lauf('m1', 0, idx('m1', 'm1c')); ganz('m1c'); lo = v - (1 << 31); hi = 2 * hi + 1
            else:
                ganz('m1'); lo = v - (1 << 32); hi = 2 * hi + 2
    d = 10 ** p1
    assert hi * (1 << 31) + lo == zc * zm and hi < d
    if p1 == 0:
        lauf('mfert', 0, idx('mfert', 'dx')); q = lo
    else:
        dbit = [(lo >> (30 - j)) & 1 for j in range(31)]
        if dbit[0]:
            lauf('mfert', 0, idx('mfert', 'd1'))
        else:
            ganz('mfert')
        r, q = hi, 0
        for j in range(31):
            c = dbit[j]
            v = 2 * r + c
            dk, nk = ('d1', 'n1') if c else ('d0', 'n0')
            if v - d >= 0:
                r = v - d; q = 2 * q + 1
                xk = 2 if c else 0
                kette, ab = dk, idx(dk, 'n1' if c else 'n0') + 1
                lauf(dk, 0, ab - 1)
            else:
                r = v; q = 2 * q
                xk = 3 if c else 1
                lauf(dk, 0, idx(dk, 'n1' if c else 'n0')); kette, ab = nk, 0
            naechst = dbit[j + 1] if j < 30 else 0
            x = 'x%d' % xk
            if naechst:
                lauf(kette, ab, idx(kette, x, ab))
                lauf(x, 0, idx(x, 'd1'))              # 215 cn, 240 cn, 040 @d1
            elif j < 30:
                lauf(kette, ab, idx(kette, 'd0', ab))
            else:
                ganz(kette, ab)
    assert q == (zc * zm) // d
    neg = (a < 0) != (b < 0)
    if a >= 0:
        lauf('dx', 0, idx('dx', 'sp'))
        if b >= 0:
            lauf('sp', 0, idx('sp', 'pos'))
        else:
            ganz('sp')
    else:
        if b >= 0:
            lauf('dx', 0, idx('dx', 'neg'))
        else:
            ganz('dx')
    ganz('neg' if neg else 'pos')
    schluss()


def zaehlen(anzahl=4000, keim=8205):
    """Uebergangszaehlung je Aufruf: {(u, v): Haeufigkeit}; Faelle wie die Streufaelle des Testrahmens (b54_gen.py)."""
    rnd = random.Random(keim)
    zahl = {}
    k = 0
    while k < anzahl:
        p1 = rnd.randrange(8)
        a = rnd.choice([1, -1]) * rnd.randrange(1, 1 << rnd.randrange(2, 32))
        b = rnd.choice([1, -1]) * rnd.randrange(1, 1 << rnd.randrange(2, 32))
        if abs(a) > MAXZ or abs(b) > MAXZ or (abs(a) * abs(b)) // 10 ** p1 > MAXZ:
            continue
        weg = []
        spur(a, b, p1, rnd.randrange(2), weg)
        for u, v in zip(weg, weg[1:]):
            zahl[(u, v)] = zahl.get((u, v), 0) + 1
        k += 1
    return {kk: n / anzahl for kk, n in zahl.items()}


# ---- Lage ----
class Zustand:
    def __init__(self, zahl):
        self.pos = [0] * N
        self.occ = [None] * W                   # None frei, ('n', n), ('f', n), ('k', name), ('x',)
        self.kop = {c: [] for c in B.KONST}     # Konstante -> Adressen der Kopien
        self.arb = {}
        self.aus = [[] for _ in range(N)]
        self.ein = [[] for _ in range(N)]
        for (u, v), h in sorted(zahl.items()):
            self.aus[u].append((v, h))
            if v < N:
                self.ein[v].append(u)
        for n in range(N):                      # nie durchlaufene Uebergaenge mit kleinem Gewicht (Kettenfolge bleibt vernuenftig)
            if NX[n] >= 0 and all(v != NX[n] for v, _ in self.aus[n]):
                self.aus[n].append((NX[n], 0.001)); self.ein[NX[n]].append(n)
        self.nutzer = {}                        # Operandname -> Knoten
        for n in range(N):
            if NOP[n] not in B.SPR and NOP[n] != '251':
                self.nutzer.setdefault(NOD[n], []).append(n)
        self.cu = [0.0] * N

    # Kosten aller Uebergaenge, die beim Befehl u beginnen
    def kosten_u(self, u):
        pos = self.pos
        op = NOP[u]
        a = pos[u]
        pu = PH[a & 31]
        arb = self.arb
        nx = NX[u]
        summe = 0.0
        if op in B.SPR or op == '251':
            ds = (4,) if op != '251' else (20,)
        else:
            od = NOD[u]
            vor = 1 if op == '330' else 2
            nach = 3 if op == '330' else (14 if op == '616' else 2)
            if od in arb:
                ds = (vor + ((PH[arb[od] & 31] - pu - vor) % 32) + nach,)
            elif od in B.FEST:
                ds = (vor + ((PH[B.FEST[od] & 31] - pu - vor) % 32) + nach,)
            else:
                ds = [vor + ((PH[x & 31] - pu - vor) % 32) + nach for x in self.kop[od]]
        best = None
        for d in ds:
            summe = 0.0
            for v, h in self.aus[u]:
                av = pos[v] if v < N else arb['rs']
                pv = PH[av & 31]
                if v == nx and av != a + 1:
                    pf = PH[(a + 1) & 31]
                    t = d + ((pf - pu - d) % 32)
                    t += 4 + ((pv - pf - 4) % 32)
                else:
                    t = d + ((pv - pu - d) % 32)
                summe += h * t
            if best is None or summe < best:
                best = summe
        return best

    def alles(self):
        for u in range(N):
            self.cu[u] = self.kosten_u(u)
        return sum(self.cu)

    def delta(self, quellen):
        """Neue Kosten der Quellen; liefert (Aenderung, Liste)."""
        neu = []
        d = 0.0
        for u in quellen:
            k = self.kosten_u(u)
            neu.append((u, k))
            d += k - self.cu[u]
        return d, neu

    def quellen(self, knoten):
        q = dict.fromkeys(knoten)
        for n in knoten:
            for u in self.ein[n]:
                q[u] = None
        return list(q)

    # Kettenstueck, das den Knoten n enthaelt
    def stueck(self, n):
        pos = self.pos
        i = n
        while NIDX[i] > 0 and pos[i - 1] + 1 == pos[i]:
            i -= 1
        s = [i]
        while NX[s[-1]] >= 0 and pos[NX[s[-1]]] == pos[s[-1]] + 1:
            s.append(NX[s[-1]])
        return s

    def frei(self, a, laenge):
        if a < 1 or a + laenge > TABA:
            return False
        occ = self.occ
        for x in range(a, a + laenge):
            if occ[x] is not None:
                return False
        return True

    def raeumen(self, s):
        a = self.pos[s[0]]
        L = len(s) + (1 if NX[s[-1]] >= 0 else 0)
        for x in range(a, a + L):
            self.occ[x] = None
        return a, L

    def setzen(self, s, a):
        for k, n in enumerate(s):
            self.pos[n] = a + k
            self.occ[a + k] = ('n', n)
        if NX[s[-1]] >= 0:
            self.occ[a + len(s)] = ('f', s[-1])


def aus_asm(pfad, zahl):
    """Liest eine erzeugte bst5_4.asm (Fenster mit equ100 * / spa) in den Zustand."""
    z = Zustand(zahl)
    zeilen = open(pfad, encoding='utf-8').read().split('\n')
    sym, blk, spa, zellen = {}, 0, None, {}
    for zl in zeilen:
        w = zl.split(';')[0].split()
        if len(w) >= 3 and w[1] == 'abs' and w[0][:-1] in B.ARBEIT:
            z.arb[w[0][:-1]] = int(w[2], 8)
        if w[:2] == ['equ100', '*']:
            blk += 1; continue
        if len(w) == 2 and w[0] == 'spa':
            spa = int(w[1], 8); continue
        if spa is not None and w:
            a = blk * 0o100 + spa
            marke = w[0][:-1] if w[0].endswith(':') else None
            rest = w[1:] if marke else w
            zellen[a] = (rest[0], rest[1])
            if marke:
                sym[marke] = a
            spa = None
    for c in B.KONST:
        for name, a in sym.items():
            if name.startswith(c + '_') and name[len(c) + 1:].isdigit():
                z.kop[c].append(a); z.occ[a] = ('k', c)
        z.kop[c].sort()
    for a in range(TABA, W):
        z.occ[a] = ('x',)
    for marke, bef in KETTEN:
        a = sym[marke]
        n = KOPFKN[marke]
        for i, (op, od, _) in enumerate(bef):
            if i:
                a += 1
                o, p = zellen[a]
                if o == '000' and p[0] == 'f' and p[1:].isdigit():      # Fuellsprung: Ziel f<oktal>
                    z.occ[a] = ('f', n + i - 1)
                    a = sym[p]
            if zellen[a][0] != op:
                raise SystemExit('b54_lage_sa: %s weicht vom Aufbau ab (Kette %s, Befehl %d)' % (pfad, marke, i))
            z.pos[n + i] = a
            z.occ[a] = ('n', n + i)
    return z


def arbwechsel(z, rnd):
    k = rnd.choice(B.ARBEIT)
    ziel = rnd.choice(B.FREI)
    alt = z.arb[k]
    if ziel == alt:
        return None
    k2 = next((n for n in B.ARBEIT if z.arb[n] == ziel), None)
    z.arb[k] = ziel
    nutz = list(z.nutzer.get(k, []))
    if k2:
        z.arb[k2] = alt
        nutz += z.nutzer.get(k2, [])
    if 'rs' in (k, k2):
        nutz += [u for u in range(N) if any(v == RS for v, _ in z.aus[u])]

    def zurueck():
        z.arb[k] = alt
        if k2:
            z.arb[k2] = ziel
    return list(dict.fromkeys(nutz)), zurueck


def freie_stelle(z, L, rnd):
    """Zufaellige freie Strecke der Laenge L."""
    for _ in range(40):
        a = rnd.randrange(1, TABA - L + 1)
        if z.frei(a, L):
            return a
    return None


def zug_verschieben(z, rnd, T):
    """Kettenstueck verschieben, dabei alle Sektoren probieren (bester Platz)."""
    n = rnd.randrange(len(FEST_KN), N)
    s = z.stueck(n)
    q = z.quellen(s)
    alt, L = z.raeumen(s)
    start = rnd.randrange(32)
    best = None
    for sek in range(32):
        orte = [x for x in range(sek, TABA, 32) if z.frei(x, L)]
        if not orte:
            continue
        x = orte[(start + sek) % len(orte)]
        if x == alt:
            continue
        z.setzen(s, x)
        d, neu = z.delta(q)
        z.raeumen(s)
        d += rnd.random() * 0.5 * T            # kleine Zufallsstoerung gegen immer gleiche Wahl
        if best is None or d < best[0]:
            best = (d, x, neu)
    if best is not None:
        d = sum(k - z.cu[u] for u, k in best[2])
        if d <= 0 or rnd.random() < math.exp(-d / T):
            z.setzen(s, best[1])
            for u, k in best[2]:
                z.cu[u] = k
            return d
    z.setzen(s, alt)
    return 0.0


def zug_zufall(z, rnd, T):
    """Kettenstueck an eine zufaellige Stelle."""
    n = rnd.randrange(len(FEST_KN), N)
    s = z.stueck(n)
    q = z.quellen(s)
    alt, L = z.raeumen(s)
    x = freie_stelle(z, L, rnd)
    if x is not None:
        z.setzen(s, x)
        d, neu = z.delta(q)
        if d <= 0 or rnd.random() < math.exp(-d / T):
            for u, k in neu:
                z.cu[u] = k
            return d
        z.raeumen(s)
    z.setzen(s, alt)
    return 0.0


def zug_trennen(z, rnd, T):
    """Stueck an einer Stelle trennen (Fuellsprung), Rest oder Anfang verlegen."""
    n = rnd.randrange(len(FEST_KN), N)
    s = z.stueck(n)
    if len(s) < 2 or NKETTE[n] == 'ueber':       # ueber bleibt am Stueck (Halteadresse im Testrahmen)
        return 0.0
    k = rnd.randrange(1, len(s))
    kopf, rest = s[:k], s[k:]
    q = z.quellen(s)
    alt, L = z.raeumen(s)
    hinten = rnd.random() < 0.6
    if hinten:                                  # Anfang bleibt, Rest wandert
        z.setzen(kopf, alt)
        teil = rest
    else:                                       # Rest bleibt, Anfang wandert
        z.setzen(rest, alt + k)
        teil = kopf
    LT = len(teil) + (1 if NX[teil[-1]] >= 0 else 0)
    start = rnd.randrange(32)
    best = None
    for sek in range(32):
        orte = [x for x in range(sek, TABA, 32) if z.frei(x, LT)]
        if not orte:
            continue
        x = orte[(start + sek) % len(orte)]
        if (hinten and x == alt + k) or (not hinten and x + len(teil) == alt + k):
            continue
        z.setzen(teil, x)
        d, neu = z.delta(q)
        z.raeumen(teil)
        if best is None or d < best[0]:
            best = (d, x, neu)
    if best is not None and (best[0] <= 0 or rnd.random() < math.exp(-best[0] / T)):
        z.setzen(teil, best[1])
        for u, w in best[2]:
            z.cu[u] = w
        return best[0]
    z.raeumen(kopf if hinten else rest)
    z.setzen(s, alt)
    return 0.0


def zug_vereinen(z, rnd, T):
    """Zwei durch Fuellsprung getrennte Stuecke wieder aneinanderhaengen."""
    n = rnd.randrange(len(FEST_KN), N)
    s1 = z.stueck(n)
    if NX[s1[-1]] < 0:
        return 0.0
    s2 = z.stueck(NX[s1[-1]])
    ganz = s1 + s2
    q = z.quellen(ganz)
    a1, _ = z.raeumen(s1)
    a2, _ = z.raeumen(s2)
    LG = len(ganz) + (1 if NX[ganz[-1]] >= 0 else 0)
    start = rnd.randrange(32)
    orte = [a1, a2 - len(s1)]
    for sek in range(32):
        o = [x for x in range(sek, TABA, 32) if z.frei(x, LG)]
        if o:
            orte.append(o[(start + sek) % len(o)])
    best = None
    for x in orte:
        if not z.frei(x, LG):
            continue
        z.setzen(ganz, x)
        d, neu = z.delta(q)
        z.raeumen(ganz)
        if best is None or d < best[0]:
            best = (d, x, neu)
    if best is not None and (best[0] <= 0 or rnd.random() < math.exp(-best[0] / T)):
        z.setzen(ganz, best[1])
        for u, w in best[2]:
            z.cu[u] = w
        return best[0]
    z.setzen(s1, a1)
    z.setzen(s2, a2)
    return 0.0


def zug_konstante(z, rnd, T):
    c = rnd.choice(list(B.KONST))
    nutz = z.nutzer.get(c, [])
    if not nutz:
        return 0.0
    art = rnd.random()
    k = z.kop[c]
    alt = list(k)
    weg = neu_a = None
    if art < 0.6:                                # Kopie verlegen
        weg = rnd.choice(k)
        neu_a = freie_stelle(z, 1, rnd)
    elif art < 0.8:                              # Kopie anlegen
        neu_a = freie_stelle(z, 1, rnd)
    elif len(k) > 1:                             # Kopie entfernen
        weg = rnd.choice(k)
    if weg is None and neu_a is None:
        return 0.0
    if art < 0.6 and neu_a is None:
        return 0.0
    if weg is not None:
        k.remove(weg); z.occ[weg] = None
    if neu_a is not None:
        k.append(neu_a); z.occ[neu_a] = ('k', c)
    d, neu = z.delta(nutz)
    straf = 0.02 * (len(k) - len(alt))           # Speicher nur bei Nutzen
    if d + straf <= 0 or rnd.random() < math.exp(-(d + straf) / T):
        for u, w in neu:
            z.cu[u] = w
        return d
    if neu_a is not None:
        k.remove(neu_a); z.occ[neu_a] = None
    if weg is not None:
        k.append(weg); z.occ[weg] = ('k', c)
    z.kop[c] = alt
    return 0.0


def zug_arbeit(z, rnd, T):
    r = arbwechsel(z, rnd)
    if r is None:
        return 0.0
    nutz, zurueck = r
    d, neu = z.delta(nutz)
    if d <= 0 or rnd.random() < math.exp(-d / T):
        for u, w in neu:
            z.cu[u] = w
        return d
    zurueck()
    return 0.0


def bild(z):
    return (list(z.pos), list(z.occ), {c: list(v) for c, v in z.kop.items()}, dict(z.arb))


def herstellen(z, b):
    z.pos, z.occ, z.kop, z.arb = list(b[0]), list(b[1]), {c: list(v) for c, v in b[2].items()}, dict(b[3])
    return z.alles()


def suchen(z, zuege, keim, t0=40.0, t1=0.3, melden=True):
    rnd = random.Random(keim)
    akt = z.alles()
    best, bb = akt, bild(z)
    for i in range(zuege):
        T = t0 * (t1 / t0) ** (i / zuege)
        r = rnd.random()
        if r < 0.18:
            akt += zug_verschieben(z, rnd, T)
        elif r < 0.40:
            akt += zug_zufall(z, rnd, T)
        elif r < 0.52:
            akt += zug_trennen(z, rnd, T)
        elif r < 0.62:
            akt += zug_vereinen(z, rnd, T)
        elif r < 0.90:
            akt += zug_konstante(z, rnd, T)
        else:
            akt += zug_arbeit(z, rnd, T)
        if akt < best - 0.5:
            best, bb = akt, bild(z)
        if melden and i % (max(zuege // 20, 1)) == 0:
            print('Zug %d: T %.1f, aktuell %.0f, beste %.0f' % (i, T, akt, best), flush=True)
    return herstellen(z, bb)


# ---- Ausgabe ueber b54_lage.gesamt ----
def als_lage(z):
    lage = B.Lage(dict(z.arb))
    benutzt = {}
    for marke, bef in KETTEN:
        k = KOPFKN[marke]
        for i, (op, od, c) in enumerate(bef):
            n = k + i
            a = z.pos[n]
            lage.zell[a] = (op, od, c, marke if i == 0 else None)
            if i == 0:
                lage.marke[marke] = a
            if NX[n] >= 0 and z.pos[NX[n]] != a + 1:
                lage.zell[a + 1] = ('000', '@%d' % z.pos[NX[n]], 'Fuellsprung', None)
            if od in B.KONST:
                z.cu[n] = z.kosten_u(n)
                orig = list(z.kop[od])
                werte = []
                for x in orig:
                    z.kop[od] = [x]
                    werte.append((z.kosten_u(n), x))
                z.kop[od] = orig
                x = min(werte)[1]
                lage.zop[a] = x
                benutzt[x] = od
    for x, c in benutzt.items():                 # nur benutzte Kopien
        lage.konst[x] = c
    for k in range(8):
        lage.konst[TABA + k] = 'tab%d' % k
    lage.marke['tab'] = TABA
    return lage


def kettenzeiten(z):
    zeiten = {}
    for marke, bef in KETTEN[2:]:
        k = KOPFKN[marke]
        s = 0
        for n in range(k, k + len(bef) - 1):
            alt = z.aus[n]
            z.aus[n] = [(NX[n], 1.0)]
            s += z.kosten_u(n)
            z.aus[n] = alt
        zeiten[marke] = round(s)
    return zeiten


def schreiben(z, ziel, vermerk):
    lage = als_lage(z)
    text = B.gesamt(lage, kettenzeiten(z))
    alt = ';             ERZEUGT von testscripte/b54_lage.py (Aufbau und Lage); nicht von Hand aendern, sondern dort aendern und neu erzeugen.'
    neu = (';             ERZEUGT von testscripte/b54_lage_sa.py (Lage) aus dem Aufbau in testscripte/b54_lage.py; nicht von Hand aendern.\n'
           ';             ' + vermerk)
    assert alt in text
    open(ziel, 'w', encoding='utf-8', newline='\n').write(text.replace(alt, neu))
    print('geschrieben:', os.path.normpath(ziel), '(%d Zellen)' % (len(lage.zell) + len(lage.konst)))


def main(argv):
    zahl = zaehlen()
    if len(argv) > 1 and argv[1] == 'bewerten':
        pfad = argv[2] if len(argv) > 2 else ABLAGE
        z = aus_asm(pfad, zahl)
        print('b54_lage_sa: Modellzeit %.0f Takte je Aufruf (ohne Rueckkehr), %.1f Befehle ohne Fuellspruenge' % (z.alles(), sum(zahl.values())))
        return
    if len(argv) < 4 or argv[1] != 'suchen':
        raise SystemExit(__doc__)
    zuege, keim = int(argv[2]), int(argv[3])
    von = argv[4] if len(argv) > 4 else ABLAGE
    ziel = argv[5] if len(argv) > 5 else ABLAGE
    z = aus_asm(von, zahl)
    vorher = z.alles()
    nachher = suchen(z, zuege, keim)
    print('b54_lage_sa: Modellzeit %.0f -> %.0f Takte je Aufruf' % (vorher, nachher))
    if nachher < vorher - 1:
        schreiben(z, ziel, 'Aufruf: suchen %d %d, Ausgangslage %s.' % (zuege, keim, os.path.basename(von)))


if __name__ == '__main__':
    main(sys.argv)
