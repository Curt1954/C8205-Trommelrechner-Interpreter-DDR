#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_platzierung.py - Gesamtplatzierung des BIS-Minimalprogramms (Code, Konstanten, Arbeitszellen) nach dem Nachspielmodell der Trommelzeit.
Version: BG-014 (01.12.2026; Checkpoint 094: Einheiten fuer die Ziffernschleife mit 3 Befehlen (Lauf zsa eing,zs1,zs2 = 3, zs3 einzeln, inc 26, kodisp 5; we, zsb, zs5 entfallen); davor BG-013 (01.12.2026; Checkpoint 083: Lauf k2ok 5 statt 6 (331 k_null entfaellt seit Entwicklungsstand 3b, k2ok endet mit 000 eing; 0217 wird ein Loch, Loecher im Programmbereich jetzt 4); davor BG-012 (Checkpoint 079: Festlegung des Inhabers 01.12.2026: fuer das Minimalprogramm selbst sind ALLE Arbeitszellen frei belegbar (7777 und R1 bis R3 nur kurzzeitig), erst die Bausteine muessen eine Sperrliste beachten: die Sperrliste der Bausteine (SPERR_BAUSTEINE) gilt nur noch mit --sperr bausteine, Vorgabe --sperr keine; bei --raf frei ist 7745 nicht mehr gesperrt (die Quelle liegt dann gueltig auf 7745, vorher brach der Lauf mit der Behauptung 'Quelle belegt gesperrte Zelle' ab); neue Ausgabe: belegte und freie Arbeitszellen (Grundlage der Sperrliste der Bausteine); davor BG-011 (Checkpoint 078: SPERRLISTE SPERR (Ersatzzellen der Bausteine 7715, 7716, 7720, 7721, 7725; Funktionale Nachprogrammierung, Tabelle 027, BIS-Doku 1.5.2.5 'Freie Zellen') wird nie belegt, der Arbeitsbereich zerfaellt dort in Fenster; RAF (RA, LA1..LA9) bleibt mit --raf fest (Vorgabe) auf seiner Lage, damit LA9 auf 7745 (= R4 der Bausteine) bleibt, mit --raf frei darf RAF umziehen und 7745 ist dann zusaetzlich gesperrt; davor BG-010 (Checkpoint 076: Lauf inc 27 statt 29 (k1a und k2 mit 111, Loecher 0260 und 0261); davor BG-009 (30.11.2026; Checkpoint 060: Laeufe sx 4, adr_eingab 7, as_b 2, up2 4 (nach T1/T2 und 058 waren die Listen noch auf dem Stand vor 058; die Loecher 0275, 0371, 0344, 0066 gehoeren nicht mehr zu den Laeufen); Ziffernschleife mit Wort in der Zelle wort und Ueberlesen von + (Laeufe zsa = eing, zs1..zs4, zsb = zs6, zs7, we, Einzelzelle zs5; kodig, eing_b, eing2, eing_b2 entfallen, k1 mit 240 wort: inc-Lauf 29); davor BG-008 (30.11.2026; Checkpoint 050: 241 lak in k1 (inc-Lauf 28 Zellen), c_jb entfaellt (PB1 := letzte Zelle von init); davor BG-007 (29.11.2026; Umbau G: Speicherweg mit Leitbefehl PS und mitlaufendem RA (inc, rs0 mit Leitbefehl-Aufbau, h0 zwei Zellen, pa_ret 6, init 9, ew0 8), kzz statt wk0, LAC neu, Druckkern 27 Zellen mit c_x, c_m, c_y statt c030, c_z, c_jst0 entfaellt, c_jinc neu; davor BG-006: Umbau F: Schnellweg K1 = 0 / K2 = 0, Komma ueber den Vergleicher, ko_c, c_jko1, c_jko3 entfallen, kodisp und aeing neu, rs0-Lauf 26, k2ok 6, adr_eingab 8; davor BG-005: Korrektur: Arbeitszellen, die in der Quelle schon in den freien Spurzellen stehen (pw, pr, ex), gehen in die Anfangslage der Fenster 'S' ein, vorher fehlten sie in der Lage-JSON; davor BG-004: Entwurf E: st_ac baut den Leitbefehl in PS, LB/LB1/kz_gesp/c_jg entfallen, Anschluss-Rueckkehr pa_ret + st_ac als Lauf, rs0 als Lauf bis k2ign, c_jst0 neu; davor BG-003: verkuerzte Nullspur, Fenster 'S' fuer die Arbeitszellen aus SFAEHIG, Schalter --ohne-spur). Nur Rechnung, aendert kein Programm (das Anwenden macht bis_platzierung_anwenden.py).

Einheiten (Schritt 0 der aufgabe):
  fest      Zellen mit festem Platz (BIS-Anschluss, Tabelle tab = 0300 + Zeichencode, UP-LPR 0263, Druckeinstiege), Liste FEST
  Einzel    Konstanten und Sprungzellen (eine Zelle, frei), Liste EINZEL
  Lauf      Befehlsfolge mit Durchfall (Zellen bleiben hintereinander), Liste LAEUFE (hb0 = drei Sprungzellen hb0, hb0 + 1, hb0 + 2)
  Arbeit    Arbeitszellen 7700 bis 7772 (Gruppen bleiben hintereinander: RA + LA1..LA9, Paare LB/LB1, PA/PA1, ...), aus den abs-Zeilen der .asm
  Loch      freie Zellen (im Programmbereich 0040..0377 sechs, im Arbeitsbereich 7700..7772 der Rest)
  Spur      die Spur 7640..7677 hat 16 Nullzellen (Lagen 16..31, von 641/616 nz_16 gebraucht) und 16 freie Zellen (Lagen 0..15, fuenf Laeufe: 7640..7643, 7647..7651, 7655..7657, 7664..7666, 7672..7674);
            die freien Zellen sind Fenster der Art 'S'; dorthin duerfen nur Arbeitszellen aus SFAEHIG (pr, pw, pm, ex/ex1, adr_rs, k1h, lak, k2adr, zr_c, wort: je Wort oder je UP-Aufruf neu belegt, ein Baustein darf sie loeschen)
Der Programmbereich zerfaellt durch die festen Zellen in Fenster; in jedem Fenster steht eine Reihenfolge aus Einheiten und Loechern. Zielfunktion = Nachspielzeit
(bis_takt_nachspiel.kosten) des Taktprotokolls der Messung; Simulated Annealing mit Zuegen: Tausch zweier Einheiten im Fenster, Verschieben im Fenster, Tausch einer Einheit
mit einer gleich langen Gruppe aus einem anderen Fenster.

Sperrliste (BG-012): fuer das Minimalprogramm gibt es keine (Vorgabe --sperr keine); --sperr bausteine sperrt 7715, 7716, 7720, 7721, 7725 (Ersatzzellen der Bausteine, Stand BG-011) wie vorher. Die Sperrliste der Bausteine folgt aus der Lage (Ausgabe "belegte Arbeitszellen"). --raf fest (Vorgabe) haelt RA..LA9 auf der Lage der Quelle (LA9 = 7745 = R4); --raf frei laesst RAF umziehen (7745 ist dann eine gewoehnliche Arbeitszelle: Kollision mit +04 der Bausteine ist in der Ausgabe zu pruefen).
Aufruf:
  python3 testscripte/bis_platzierung.py <takt.tsv> --asm <MP.asm> --sym <MP.sym> [--schritte N] [--seed S] [--kern fest|frei] [--raf fest|frei] [--sperr keine|bausteine] [--aus layout.json]
  python3 testscripte/bis_platzierung.py <takt.tsv> --asm <MP.asm> --sym <MP.sym> --auswerten layout.json   (Kosten und teuerste Befehle einer Lage)
Die Messung (takt.tsv, .sym, .dmp stammen aus demselben Stand): bash testscripte/bis_messen.sh --behalten.
"""
import sys, os, re, random, math, json, argparse, collections, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bis_takt_nachspiel as replay

PLO, PHI = 0o40, 0o377            # Programmbereich
KERN_N = 27                       # Zellen des Druckkerns ab 0102 (ab .. done)
WLO, WHI = 0o7700, 0o7772         # Arbeitsbereich (nie 7773..7777)
SLO, SHI = 0o7640, 0o7677         # Spur: 16 Nullzellen (Lagen 16..31) und 16 freie Zellen (Lagen 0..15)
NULLZELLEN = sorted(SLO + ((13 * p) % 32) for p in range(16, 32))     # Lage p = 5 * s mod 32  =>  s = 13 * p mod 32
SFREI = [a for a in range(SLO, SHI + 1) if a not in NULLZELLEN]
SPERR_BAUSTEINE = [0o7715, 0o7716, 0o7720, 0o7721, 0o7725]   # Ersatzzellen der Bausteine (B 5.1: 7715/7716, B 5.4/B 5.5: 7720/7721, B 5.2/B 5.3: 7725); gilt nur mit --sperr bausteine
SPERR = []                        # gesperrte Zellen des Minimalprogramms: keine (Festlegung des Inhabers 01.12.2026); main() setzt sie bei --sperr bausteine
LA9ADR = 0o7745                   # LA9 = R4 der Bausteine (vereinbarte Schnittstelle): bei --raf fest liegt LA9 dort; bei --raf frei meldet die Ausgabe, was auf 7745 liegt
SFAEHIG = {'pr', 'pw', 'pm', 'ex', 'adr_rs', 'k1h', 'lak', 'k2adr', 'zr_c', 'wort'}   # ko_c entfaellt seit BG-006 (Komma: Phase am Vergleicher)


def arbeit_ok(a):
    """Adresse darf eine Arbeitszelle tragen (Arbeitsbereich oder freie Spurzelle, nicht gesperrt)"""
    return (WLO <= a <= WHI or a in SFREI) and a not in SPERR

FEST = [  # (Name, Startadresse, Laenge)
    ('befdruck', 0o53, 3), ('adrdruck', 0o100, 2), ('anschl3_9', 0o203, 7), ('anschl_plus', 0o220, 2), ('anschl_B', 0o222, 1), ('anschl_D', 0o224, 1),
    ('eigw', 0o262, 1), ('lpr', 0o263, 6), ('tri', 0o276, 1),
    ('tab0', 0o300, 11), ('tab_dp', 0o315, 2), ('tab_plus', 0o320, 1), ('tab_B', 0o322, 1), ('tab_D', 0o324, 1), ('tab_pkt', 0o333, 1),
    ('tab_schr', 0o361, 1), ('tab_bm', 0o372, 2), ('tab_tab', 0o375, 1),
]
EINZEL = ['c_3000', 'c_21000', 'c_la0', 'c_lq', 'c_st', 'c_jh0', 'c_jpa', 'c_jsx', 'c_jae', 'c_jrk', 'c_jew0', 'c_jinc',
          'c7', 'c_x', 'c_m', 'c_y', 'c_blank', 'c_jst', 'pat_a', 'pat_b', 'pat_t', 'zs3', 'aeing']
LAEUFE = [  # (Name, erstes Symbol, Laenge)
    ('sx', 'sx', 4), ('adr_eingab', 'adr_eingab', 7), ('aend', 'aend', 2), ('kern', 'ab', KERN_N), ('rs0', 'rs0', 9), ('inc', 'inc', 26), ('zsa', 'eing', 3),
    ('hb0', 'hb0', 3), ('h0', 'h0', 2), ('h1', 'h1', 3), ('h2', 'h2', 9), ('h2z', 'h2z', 2), ('anschl', 'anschl', 5), ('as_b', 'as_b', 2),
    ('k2ok', 'k2ok', 5), ('kodisp', 'kodisp', 5), ('up2', 'up2', 4), ('et', 'et', 6), ('pa_st', 'pa_ret', 6), ('init', 'init', 9), ('ew0', 'ew0', 8),
]
ARBEIT = [  # (Name, Symbole in Reihenfolge)
    ('RAF', ['RA', 'LA1', 'LA2', 'LA3', 'LA4', 'LA5', 'LA6', 'LA7', 'LA8', 'LA9']),
    ('k1h', ['k1h']), ('lak', ['lak']), ('k2adr', ['k2adr']), ('zr_c', ['zr_c']), ('kzz', ['kzz']), ('LAC', ['LAC']), ('wort', ['wort']),
    ('PA', ['PA', 'PA1']), ('PB', ['PB', 'PB1']), ('PX', ['PX', 'PX1']), ('PS', ['PS', 'PS1']),
    ('rueck_kz', ['rueck_kz']), ('adr_rs', ['adr_rs']), ('rueck_w', ['rueck_w']), ('ende_c', ['ende_c']),
    ('pr', ['pr']), ('pw', ['pw']), ('pm', ['pm']), ('ex', ['ex', 'ex1']),
]
POS = [(5 * s) & 31 for s in range(32)]


def lade_sym(f):
    d = {}
    for z in open(f, encoding='utf-8'):
        z = z.strip()
        if ',' in z:
            n, a = z.split(',', 1)
            d[n] = int(a, 8)
    return d


def lade_abs(f):
    d = {}
    for z in open(f, encoding='utf-8'):
        m = re.match(r'^(\w+):\s+abs\s+(0?[0-7]+)', z)
        if m:
            d[m.group(1)] = int(m.group(2), 8)
    return d


class Modell:
    def __init__(self, takt, asm, sym, kern, ohne_spur=False, raf='fest', sperr=()):
        self.sym = lade_sym(sym)
        self.abs = lade_abs(asm)
        inst = replay.laden(takt)
        # --- Einheiten ---
        self.units = []           # dict(name, art 'F','P','W', alt, n)
        for n, s, l in FEST:
            self.units.append(dict(name=n, art='F', alt=s, n=l))
        if kern == 'fest':
            self.units.append(dict(name='kern', art='F', alt=self.sym['ab'], n=KERN_N))
        for n in EINZEL:
            self.units.append(dict(name=n, art='P', alt=self.sym[n], n=1))
        for n, s, l in LAEUFE:
            if kern == 'fest' and n == 'kern':
                continue
            self.units.append(dict(name=n, art='P', alt=self.sym[s], n=l))
        for n, syms in ARBEIT:
            a0 = self.abs[syms[0]]
            for i, s in enumerate(syms):
                assert self.abs[s] == a0 + i, (n, s)
            if n == 'RAF' and raf == 'fest':          # RA + LA1..LA9 bleiben (LA9 = 7745 = R4 der Bausteine)
                self.units.append(dict(name=n, art='F', alt=a0, n=len(syms)))
            else:
                self.units.append(dict(name=n, art='W', alt=a0, n=len(syms)))
        self.sperr = set(sperr)
        if kern == 'frei':      # Einstieg 0102 braucht dann eine Sprungzelle 000 ab
            self.units.append(dict(name='kernsprung', art='F', alt=self.sym['ab'], n=1))
        self.by_name = {u['name']: i for i, u in enumerate(self.units)}
        # --- Fenster des Programmbereichs ---
        fest = set()
        for u in self.units:
            if u['art'] == 'F':
                for a in range(u['alt'], u['alt'] + u['n']):
                    assert a not in fest, ('doppelt fest', oct(a))
                    fest.add(a)
        self.fenster = []         # dict(lo, n, art)
        a = PLO
        while a <= PHI:
            if a in fest:
                a += 1
                continue
            b = a
            while b + 1 <= PHI and (b + 1) not in fest:
                b += 1
            self.fenster.append(dict(lo=a, n=b - a + 1, art='P'))
            a = b + 1
        gesperrt = set(self.sperr) | {a for a in fest if WLO <= a <= WHI}
        for u in self.units:                      # die Quelle darf keine gesperrte Zelle belegen (sonst ist die Anfangslage ungueltig)
            if u['art'] in 'PW':
                for a in range(u['alt'], u['alt'] + u['n']):
                    assert a not in self.sperr, ('Quelle belegt gesperrte Zelle', u['name'], oct(a))
        a = WLO
        while a <= WHI:                           # Arbeitsbereich: Fenster zwischen gesperrten und festen Zellen
            if a in gesperrt:
                a += 1
                continue
            b = a
            while b + 1 <= WHI and (b + 1) not in gesperrt:
                b += 1
            self.fenster.append(dict(lo=a, n=b - a + 1, art='W'))
            a = b + 1
        if not ohne_spur:
            a = 0
            while a < len(SFREI):
                b = a
                while b + 1 < len(SFREI) and SFREI[b + 1] == SFREI[b] + 1:
                    b += 1
                self.fenster.append(dict(lo=SFREI[a], n=b - a + 1, art='S'))
                a = b + 1
        # --- Anfangslage aus der alten Lage ---
        start = {}
        for i, u in enumerate(self.units):
            if u['art'] in 'PW':
                start[u['alt']] = i
        self.nloch = 0
        self.items = []           # Laenge je Item (Einheit i < len(units) -> units[i]['n'], Loch danach)
        self.lochart = {}
        self.ln = [u['n'] for u in self.units]
        self.art = [u['art'] for u in self.units]
        self.fen_items = []
        for f in self.fenster:
            lst = []
            a = f['lo']
            while a < f['lo'] + f['n']:
                if a in start and (self.units[start[a]]['art'] == f['art'] or (f['art'] == 'S' and self.units[start[a]]['art'] == 'W')):
                    i = start[a]
                    lst.append(i)
                    a += self.units[i]['n']
                else:
                    self.ln.append(1)
                    self.art.append(f['art'])
                    lst.append(len(self.ln) - 1)
                    a += 1
            assert a == f['lo'] + f['n'], (oct(f['lo']), oct(a))
            self.fen_items.append(lst)
        # --- Zellen des Protokolls ---
        self.cid = {}             # alte Adresse -> Zellnummer
        self.cell_of_unit = collections.defaultdict(list)   # Einheit -> [(Offset, Zellnummer)]
        self.basis = []           # feste Lage (Takt) je Zelle, None = beweglich
        unit_of_addr = {}
        for i, u in enumerate(self.units):
            for k in range(u['n']):
                unit_of_addr[u['alt'] + k] = (i, k)

        def zelle(a):
            if a in self.cid:
                return self.cid[a]
            c = len(self.basis)
            self.cid[a] = c
            ua = unit_of_addr.get(a)
            if ua is not None and self.units[ua[0]]['art'] in 'PW':
                self.basis.append(None)
                self.cell_of_unit[ua[0]].append((ua[1], c))
            else:
                self.basis.append(POS[a & 31])
            return c
        self.entries = []
        for (cur, steps), n in inst.items():
            c = zelle(cur)
            st = []
            for s in steps:
                st.append(-1 if s == 0 else zelle(s))
            self.entries.append((c, st, n))
        self.inst_summe = sum(inst.values())
        self.altadr = {c: a for a, c in self.cid.items()}

    # --- Lage berechnen ---
    def adressen(self, fen_items):
        """Startadresse je Einheit (Einzel, Lauf, Arbeit) aus den Fenstern"""
        st = {}
        for f, lst in zip(self.fenster, fen_items):
            a = f['lo']
            for i in lst:
                if i < len(self.units):
                    st[i] = a
                a += self.ln[i]
        return st

    def kosten(self, fen_items, detail=None):
        st = self.adressen(fen_items)
        sect = list(self.basis)
        for i, a in st.items():
            for off, c in self.cell_of_unit.get(i, ()):
                sect[c] = POS[(a + off) & 31]
        gesamt = 0
        for c, steps, n in self.entries:
            t = sect[c]
            t0 = t
            for s in steps:
                if s < 0:
                    t += 1
                else:
                    t += (sect[s] - t) & 31
            gesamt += (t - t0) * n
            if detail is not None:
                detail[self.altadr[c]] += (t - t0) * n
        return gesamt

    def lage_alt(self):
        return [list(x) for x in self.fen_items]


def gruppe_tausch(items_i, ln, rng, pos, laenge, art_ok):
    """Gruppe aufeinanderfolgender Items in items_i ab Index pos mit genau 'laenge' Zellen: (von, bis) oder None"""
    s = 0
    j = pos
    while j < len(items_i) and s < laenge:
        s += ln[items_i[j]]
        j += 1
    if s == laenge:
        return pos, j
    return None


def anneal(m, schritte, seed, T0, T1, start=None, log=None):
    rng = random.Random(seed)
    fen = [list(x) for x in (start if start is not None else m.fen_items)]
    ln = m.ln
    c = m.kosten(fen)
    best = c
    bestfen = [list(x) for x in fen]
    nf = len(fen)
    gew = [len(x) for x in fen]
    art = [f['art'] for f in m.fenster]
    # Fenster nach Art
    arten = {}
    for i, a in enumerate(art):
        arten.setdefault('W' if a == 'S' else a, []).append(i)      # S (freie Spurzellen) tauscht mit W (Arbeitsbereich)
    nu = len(m.units)

    def sok(i):                                                      # darf die Einheit in eine freie Spurzelle? (Loecher immer)
        return i >= nu or m.units[i]['name'] in SFAEHIG
    t_start = time.time()
    for it in range(schritte):
        T = T0 * (T1 / T0) ** (it / schritte)
        # Fenster waehlen (gewichtet nach Anzahl Items)
        r = rng.random() * sum(gew)
        fi = 0
        while r >= gew[fi]:
            r -= gew[fi]
            fi += 1
        lst = fen[fi]
        if len(lst) < 2:
            continue
        zug = rng.random()
        undo = []
        if zug < 0.35:                                 # Tausch zweier Items im Fenster
            p = rng.randrange(len(lst))
            q = rng.randrange(len(lst))
            if p == q or ln[lst[p]] == 0:
                continue
            undo.append((fi, list(lst)))
            lst[p], lst[q] = lst[q], lst[p]
        elif zug < 0.60:                               # Verschieben im Fenster
            p = rng.randrange(len(lst))
            q = rng.randrange(len(lst))
            if p == q:
                continue
            undo.append((fi, list(lst)))
            x = lst.pop(p)
            lst.insert(q, x)
        else:                                          # Gruppentausch zwischen zwei Fenstern gleicher Art
            kandidaten = [j for j in arten['W' if art[fi] == 'S' else art[fi]] if j != fi]
            if not kandidaten:
                continue
            fj = rng.choice(kandidaten)
            lstj = fen[fj]
            p = rng.randrange(len(lst))
            # Gruppe in fi ab p (eine oder mehrere Items), passende Gruppe in fj
            gl = rng.choice((1, 1, 1, 2, 3))
            g1 = lst[p:p + gl]
            laenge = sum(ln[x] for x in g1)
            q = rng.randrange(len(lstj))
            gr = gruppe_tausch(lstj, ln, rng, q, laenge, None)
            if gr is None:
                continue
            g2 = lstj[gr[0]:gr[1]]
            if art[fi] == 'S' and not all(sok(x) for x in g2):
                continue
            if art[fj] == 'S' and not all(sok(x) for x in g1):
                continue
            undo.append((fi, list(lst)))
            undo.append((fj, list(lstj)))
            lst[p:p + gl] = g2
            lstj[gr[0]:gr[1]] = g1
        cn = m.kosten(fen)
        if cn <= c or rng.random() < math.exp((c - cn) / T):
            c = cn
            if c < best:
                best = c
                bestfen = [list(x) for x in fen]
        else:
            for fi2, old in reversed(undo):
                fen[fi2] = old
        if log and it % log == 0:
            print('  Schritt %7d  T=%8.1f  aktuell %9d  bestes %9d  (%.0f s)' % (it, T, c, best, time.time() - t_start), flush=True)
    return best, bestfen


def lage_json(m, fen):
    st = m.adressen(fen)
    d = {}
    for i, a in st.items():
        d[m.units[i]['name']] = a
    for u in m.units:                             # feste Arbeitsgruppe (RAF bei --raf fest) gehoert zur vollstaendigen Lage
        if u['art'] == 'F' and u['name'] in [n for n, _ in ARBEIT]:
            d[u['name']] = u['alt']
    return d


def belegung(m, fen):
    """belegte und freie Arbeitszellen einer Lage (Arbeitsbereich 7700..7772 und freie Spurzellen); Grundlage der Sperrliste der Bausteine"""
    st = m.adressen(fen)
    bel = {}
    for i, u in enumerate(m.units):
        if u['art'] == 'W':
            a = st[i]
        elif u['art'] == 'F' and u['name'] in [n for n, _ in ARBEIT]:
            a = u['alt']
        else:
            continue
        for k in range(u['n']):
            bel[a + k] = u['name'] if u['n'] == 1 else '%s+%d' % (u['name'], k)
    frei = [a for a in list(range(WLO, WHI + 1)) + SFREI if a not in bel]
    return bel, frei


def lage_aus_json(m, d):
    """Fenster-Reihenfolge aus Startadressen (Loecher fuellen den Rest)"""
    fen = []
    for f in m.fenster:
        lo, hi = f['lo'], f['lo'] + f['n']
        inhalt = []
        for i, u in enumerate(m.units):
            if (u['art'] == f['art'] or (u['art'] == 'W' and f['art'] == 'S')) and u['name'] in d and lo <= d[u['name']] < hi:
                inhalt.append((d[u['name']], i))
        inhalt.sort()
        lst = []
        a = lo
        for s, i in inhalt:
            assert s >= a, ('Ueberlappung', m.units[i]['name'], oct(s))
            while a < s:
                m.ln.append(1)
                m.art.append(f['art'])
                lst.append(len(m.ln) - 1)
                a += 1
            lst.append(i)
            a += m.units[i]['n']
        assert a <= hi, ('ueber das Fensterende', oct(lo))
        while a < hi:
            m.ln.append(1)
            m.art.append(f['art'])
            lst.append(len(m.ln) - 1)
            a += 1
        fen.append(lst)
    return fen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('takt')
    ap.add_argument('--asm', required=True)
    ap.add_argument('--sym', required=True)
    ap.add_argument('--schritte', type=int, default=100000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--T0', type=float, default=30000.0)
    ap.add_argument('--T1', type=float, default=50.0)
    ap.add_argument('--kern', choices=('fest', 'frei'), default='fest')
    ap.add_argument('--raf', choices=('fest', 'frei'), default='fest', help='RA + LA1..LA9 bleiben (LA9 = 7745, Vorgabe) oder duerfen umziehen (7745 ist dann eine gewoehnliche Arbeitszelle)')
    ap.add_argument('--sperr', choices=('keine', 'bausteine'), default='keine', help='keine (Vorgabe, Festlegung 01.12.2026) oder die Ersatzzellen der Bausteine sperren (Stand BG-011)')
    ap.add_argument('--ohne-spur', action='store_true', help='freie Spurzellen nicht benutzen (zum Vergleich)')
    ap.add_argument('--aus')
    ap.add_argument('--auswerten')
    ap.add_argument('--start')
    ap.add_argument('--log', type=int, default=0)
    a = ap.parse_args()
    if a.sperr == 'bausteine':
        SPERR[:] = SPERR_BAUSTEINE
    m = Modell(a.takt, a.asm, a.sym, a.kern, a.ohne_spur, a.raf, SPERR)
    c0 = m.kosten(m.fen_items)
    print('Einheiten: fest %d, Einzel+Lauf %d, Arbeit %d; Fenster %d; Loecher Programm %d, Arbeit %d' % (
        sum(1 for u in m.units if u['art'] == 'F'), sum(1 for u in m.units if u['art'] == 'P'), sum(1 for u in m.units if u['art'] == 'W'),
        len(m.fenster) - 1, sum(1 for i in range(len(m.units), len(m.ln)) if m.art[i] == 'P'), sum(1 for i in range(len(m.units), len(m.ln)) if m.art[i] in 'WS')))
    print('alte Lage: %d Takte' % c0)
    if a.auswerten:
        d = json.load(open(a.auswerten))
        fen = lage_aus_json(m, d)
        det = collections.Counter()
        c = m.kosten(fen, det)
        print('Lage %s: %d Takte (%.1f %%)' % (a.auswerten, c, 100.0 * c / c0))
        for adr, t in det.most_common(25):
            print('   alt %04o  %8d  %5.1f %%' % (adr, t, 100.0 * t / c))
        return
    start = None
    if a.start:
        start = lage_aus_json(m, json.load(open(a.start)))
    best, fen = anneal(m, a.schritte, a.seed, a.T0, a.T1, start, a.log)
    print('Bestes: %d Takte (%.1f %%)' % (best, 100.0 * best / c0))
    d = lage_json(m, fen)
    if a.aus:
        json.dump(d, open(a.aus, 'w'), indent=1, sort_keys=True)
    for n, ad in sorted(d.items(), key=lambda x: x[1]):
        print('  %-11s %04o' % (n, ad))
    bel, frei = belegung(m, fen)
    print('belegte Arbeitszellen 7700..7772: %s' % ' '.join('%04o' % x for x in sorted(bel) if WLO <= x <= WHI))
    print('belegte freie Spurzellen: %s' % ' '.join('%04o' % x for x in sorted(bel) if x in SFREI))
    print('freie Arbeitszellen (%d): %s' % (len(frei), ' '.join('%04o' % x for x in frei)))
    print('7745 (R4 der Bausteine): %s' % bel.get(LA9ADR, 'frei'))


if __name__ == '__main__':
    main()
