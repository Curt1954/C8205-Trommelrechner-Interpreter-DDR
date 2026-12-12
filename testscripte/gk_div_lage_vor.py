#!/usr/bin/env python3
"""gk_div_lage_vor.py - Lagesuche fuer Vorlauf und Nachlauf der Division von GK_MATH (Hilfsmakro GK_MATH_DIV in c82ass.makros).
Die Schleife (gkm_dv_l ... Zellen 010 bis 067 des Fensters) bleibt unveraendert; gesucht wird die Lage der Zellen von Vorlauf (gk_div bis Sprung nach gkm_dv_l)
und Nachlauf (gkm_dv_fin bis Sprung nach gkm_rueck) im selben Fenster: je Kette Segmentanfaenge und Fuellspruenge, Zelle je Literal (eigene Zelle je Verwendung,
die Konstanten 1 und 2^28 der Schleife duerfen mitbenutzt werden), Sektor der drei Arbeitszellen gkm_dte, gkm_dsg, gkm_dm (abs 7600 bis 7623 ohne 7603, 7605).
Zeitmodell wie testscripte/gk_div_lage.py (Sektor n bei Takt 5n mod 32; Einzelbefehl: Operand ab Holzeit+2, naechstes Holen 2 nach dem Operandzugriff;
Vergleich 330: Operand ab +1, naechstes Holen +3 nach dem Operandzugriff; genommener Sprung +4, nicht genommen +3). Szenarien gleich gewichtet:
Vorlauf 4 Vorzeichenfaelle; Nachlauf 2 Ausstiege der Schleife (Zelle 021 bzw. 036, Holen bei Takt 21 bzw. 22) x HI/LO x T negativ/nicht.
Ueberlauf und Division durch 0 (Sprung nach gkm_fue/gkm_null) zaehlen nicht (selten, nur gueltig platzieren).
Aufruf: python3 testscripte/gk_div_lage_vor.py suche <keim> [<sekunden=30> [<ausgabe.json>]]   Suche, schreibt den besten Zustand
        python3 testscripte/gk_div_lage_vor.py zeige <zustand.json>                           Kosten und Zellenliste
        python3 testscripte/gk_div_lage_vor.py makro <zustand.json> <ausgabe.txt>              Makrotext GK_MATH_DIV (ohne Einbau)
        python3 testscripte/gk_div_lage_vor.py einbau <zustand.json> <c82ass.makros>           Makrotext in c82ass.makros einbauen (Vorlauf aus GK_MATH heraus, Arbeitszellen gkm_dte/dsg/dm)
        python3 testscripte/gk_div_lage_vor.py basis                                           Kosten der sequentiellen Lage (Vergleich)"""
import random, sys, math, time, json, copy

W = 0o240            # Fensterbreite (Zellen), Obergrenze der Lage
K330 = 3
EINZEL = ('211', '240', '215', '220', '210', '200', '241', '212')
ABS = [0, 1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]   # Sektoren der Arbeitszellen 7600 bis 7623 ohne 7603, 7605
FEST = {0o10, 0o15, 0o16, 0o17, 0o20, 0o21, 0o22, 0o23, 0o30, 0o31, 0o33, 0o34, 0o35, 0o36, 0o37, 0o40, 0o52, 0o60, 0o61, 0o62, 0o63, 0o66, 0o67}
ONE_ADR, C28_ADR, DVL_SEC = 0o10, 0o52, 16
STRAFE = 0.02        # Takte je belegter Zelle (nur zum Gleichstand)
ENDE = 0o254         # Versatz hinter dem Fenster (Marke 'hinter das Fenster'): der Code dahinter (gkm_rueck, gkm_null, gkm_fue, Add/Mul) behaelt so seine Sektorlage; nicht aus den Zellen der Lage abgeleitet, sondern gemessen (Scan 0230 bis 0277 mit testscripte/grafik_messen_gk_div.sh, 09.12.2026: 0254 am besten)

# Knoten: (Name, Op, Operand, Ziel); Operand: None | ('v', Arbeitszelle) | ('l', Literalwert oktal)
# Ziele: Knotenname oder $DVL (gkm_dv_l), $rueck, $null, $fue (Ende der Messung)
CH = {
 'A': [('v1', '240', ('v', 'rueck'), None), ('v2', '211', ('l', 0o1), None), ('v3', '240', ('v', 'y'), None), ('v4', '211', ('v', 'r1'), None),
       ('v5', '040', None, 'an1'), ('v6', '211', ('v', 'r2'), None), ('v7', '040', None, 'ng1'), ('v8', '241', ('v', 'dsg'), None),
       ('t1', '211', ('v', 'r2'), None), ('t2', '200', ('l', 0o37400000000), None), ('t3', '240', ('v', 'dte'), None), ('t4', '211', ('v', 'r1'), None),
       ('t5', '200', ('l', 0o37400000000), None), ('t6', '220', ('v', 'dte'), None), ('t7', '240', ('v', 'dte'), None), ('t8', '211', ('v', 'r2'), None),
       ('t9', '200', ('l', 0o377777777), None), ('t10', '330', ('l', 0o200000000), None), ('t11', '150', None, 'o1'), ('t12', '000', None, '$fue')],
 'O': [('o1', '240', ('v', 'mb'), None), ('o2', '211', ('v', 'r1'), None), ('o3', '200', ('l', 0o377777777), None), ('o4', '330', ('l', 0o200000000), None),
       ('o5', '150', None, '$DVL'), ('o6', '000', None, '$null')],
 'N': [('an1', '211', ('v', 'r2'), None), ('an2', '040', None, 'ps1'), ('ng1', '211', ('l', 0o40000000000), None), ('ng2', '240', ('v', 'dsg'), None), ('ng3', '000', None, 't1')],
 'S': [('ps1', '241', ('v', 'dsg'), None), ('ps2', '000', None, 't1')],
 'F': [('f1', '220', ('l', 0o2000000000), None), ('f2', '330', ('l', 0o1000000000), None), ('f3', '150', None, 'hi1'),
       ('lo1', '212', ('l', 0o1), None), ('lo2', '240', ('v', 'dm'), None), ('lo3', '211', ('v', 'dte'), None), ('lo4', '040', None, 'n0a'),
       ('lo5', '330', ('l', 0o20000000000), None), ('lo6', '150', None, '$fue'), ('lo7', '210', ('l', 0o20000000000), None),
       ('lo8', '210', ('v', 'dm'), None), ('lo9', '210', ('v', 'dsg'), None), ('lo10', '000', None, '$rueck')],
 'G': [('n0a', '210', ('l', 0o20000000000), None), ('n0b', '040', None, '$null'), ('n0c', '210', ('v', 'dm'), None), ('n0d', '210', ('v', 'dsg'), None), ('n0e', '000', None, '$rueck')],
 'H': [('hi1', '212', ('l', 0o2), None), ('hi2', '212', ('l', 0o0), None), ('hi3', '240', ('v', 'dm'), None), ('hi4', '211', ('v', 'dte'), None),
       ('hi5', '040', None, 'n1a'), ('hi6', '330', ('l', 0o17400000000), None), ('hi7', '150', None, '$fue'), ('hi8', '210', ('l', 0o20400000000), None),
       ('hi9', '210', ('v', 'dm'), None), ('hi10', '210', ('v', 'dsg'), None), ('hi11', '000', None, '$rueck')],
 'I': [('n1a', '210', ('l', 0o20400000000), None), ('n1b', '040', None, '$null'), ('n1c', '210', ('v', 'dm'), None), ('n1d', '210', ('v', 'dsg'), None), ('n1e', '000', None, '$rueck')],
}
FESTSEK = {'y': 22, 'r1': 27, 'r2': 30, 'mb': 29}      # Sektoren der festen abs-Zellen (7626, 7773, 7776, 7635)
NODE, CHAIN_OF, IDX = {}, {}, {}
for c, l in CH.items():
    for i, (n, op, opd, tg) in enumerate(l):
        NODE[n] = (op, opd, tg); CHAIN_OF[n] = c; IDX[n] = i
TOT = [n for c in CH for (n, _, _, _) in CH[c]]
LITS = [n for n in TOT if NODE[n][1] and NODE[n][1][0] == 'l']
DEAD = {'t12'}       # nie ausgefuehrte Zelle: haengt immer an der Vorgaengerzelle
SHAREABLE = {'v2': ONE_ADR, 'f1': C28_ADR, 'lo1': ONE_ADR}   # Literal darf die Schleifenkonstante mitbenutzen (nur gleicher Wert)

def nxt(t, sec):
    p = (5 * sec) % 32
    return t + ((p - t) % 32)

def step(f, op, osec, ns, taken):
    if op == '330':
        return nxt(nxt(f + 1, osec) + K330, ns)
    if op in EINZEL:
        return nxt(nxt(f + 2, osec) + 2, ns)
    if op == '000' or taken:
        return nxt(f + 4, ns)
    return nxt(f + 3, ns)

def breakable(c, i):
    l = CH[c]
    return i < len(l) - 1 and l[i][1] != '000' and l[i + 1][0] not in DEAD

def neu_zustand(rng):
    """sequentielle Anfangslage hinter der Schleife"""
    S = {'br': {c: [] for c in CH}, 'st': {}, 'lit': {}, 'share': {}, 'var': {}}
    a = 0o70
    for c in CH:
        S['st'][c] = [a]; a += len(CH[c]) + 1
    for n in LITS:
        S['lit'][n] = a; a += 1; S['share'][n] = False
    S['var'] = dict(zip(('dte', 'dsg', 'dm'), rng.sample(ABS, 3)))
    return S

def build(S):
    """liefert dict addr (Knoten -> Adresse), fj (Knoten -> Adresse des Fuellsprungs, nur am Segmentende), lit (Knoten -> Adresse) oder None"""
    used = set(FEST); addr = {}; fj = {}; lit = {}; top = 0o67
    for c, l in CH.items():
        br = sorted(set(S['br'][c])); starts = S['st'][c]
        segs = []; cur = []
        for i in range(len(l)):
            cur.append(i)
            if i in br:
                segs.append(cur); cur = []
        segs.append(cur)
        if len(starts) < len(segs):
            return None
        for si, seg in enumerate(segs):
            a0 = starts[si]
            n = len(seg) + (1 if si < len(segs) - 1 else 0)
            if a0 < 0 or a0 + n > W:
                return None
            for k, i in enumerate(seg):
                if a0 + k in used:
                    return None
                used.add(a0 + k); addr[l[i][0]] = a0 + k
            if si < len(segs) - 1:
                if a0 + len(seg) in used:
                    return None
                used.add(a0 + len(seg)); fj[l[seg[-1]][0]] = a0 + len(seg)
            top = max(top, a0 + n - 1)
    for n in LITS:
        if S['share'][n] and n in SHAREABLE:
            lit[n] = SHAREABLE[n]; continue
        a = S['lit'][n]
        if a < 0 or a >= W or a in used:
            return None
        used.add(a); lit[n] = a; top = max(top, a)
    return {'addr': addr, 'fj': fj, 'lit': lit, 'top': top}

def sektor_op(S, B, n):
    opd = NODE[n][1]
    if opd is None:
        return None
    if opd[0] == 'l':
        return B['lit'][n] & 31
    v = opd[1]
    if v == 'rueck':
        return (B['addr'][n] + 7) & 31      # Lage von gkm_rueck unbekannt: Bestfall angenommen (Konstante fuer alle Lagen)
    if v in FESTSEK:
        return FESTSEK[v]
    return S['var'][v]

def laufzeit(S, B, start, dec, f0):
    f = f0; cur = start
    for _ in range(80):
        op, opd, tg = NODE[cur]
        osec = sektor_op(S, B, cur)
        taken = True if op == '000' else (dec.get(cur, False) if op in ('040', '150', '170') else False)
        if taken:
            if tg.startswith('$'):
                return nxt(f + 4, DVL_SEC) if tg == '$DVL' else f + 4
            f = step(f, op, osec, B['addr'][tg] & 31, True); cur = tg; continue
        c, i = CHAIN_OF[cur], IDX[cur]
        nn = CH[c][i + 1][0]
        if cur in B['fj']:
            f = step(f, op, osec, B['fj'][cur] & 31, False)
            f = step(f, '000', None, B['addr'][nn] & 31, True)
        else:
            f = step(f, op, osec, B['addr'][nn] & 31, False)
        cur = nn
    raise ValueError('Endlosweg')

def kosten(S, detail=False):
    B = build(S)
    if B is None:
        return 1e9, None
    f0 = (5 * (B['addr']['v1'] & 31)) % 32
    P = []
    for d5 in (False, True):             # a < 0
        for d7 in (False, True):          # b < 0
            dec = {'v5': d5, 'o5': True, 't11': True}
            if d5:
                dec['an2'] = d7             # b < 0: positiv (ps1), sonst negativ (ng1)
            else:
                dec['v7'] = d7
            P.append(laufzeit(S, B, 'v1', dec, f0) - f0)
    Q = []
    for fa in (21, 22):                   # Holen der Austrittsbefehle 021 (Takt 21) und 036 (Takt 22)
        for hi in (False, True):
            for neg in (False, True):
                dec = {'f3': hi, 'lo4': neg, 'hi5': neg}
                f = step(fa, '150', None, B['addr']['f1'] & 31, True)
                Q.append(laufzeit(S, B, 'f1', dec, f) - fa)
    zellen = B['top'] + 1 - 0o70
    c = sum(P) / len(P) + sum(Q) / len(Q) + STRAFE * zellen
    return (c, (P, Q, B)) if detail else (c, None)

def mutate(S, rng):
    S = copy.deepcopy(S)
    r = rng.random()
    cs = list(CH)
    if r < 0.12:
        c = rng.choice(cs); i = rng.randrange(len(CH[c]) - 1) if len(CH[c]) > 1 else 0
        if breakable(c, i):
            if i in S['br'][c]:
                S['br'][c].remove(i)
            else:
                S['br'][c].append(i)
            while len(S['st'][c]) < len(S['br'][c]) + 1:
                S['st'][c].append(rng.randrange(W))
    elif r < 0.55:
        c = rng.choice(cs); k = rng.randrange(len(S['st'][c]))
        q = rng.random()
        if q < 0.4:
            S['st'][c][k] = rng.randrange(W)
        elif q < 0.7:
            S['st'][c][k] = (S['st'][c][k] + rng.choice((-2, -1, 1, 2))) % W
        else:
            S['st'][c][k] = (rng.randrange(W // 32 + 1) * 32 + rng.randrange(32)) % W
    elif r < 0.82:
        n = rng.choice(LITS)
        if n in SHAREABLE and rng.random() < 0.3:
            S['share'][n] = not S['share'][n]
        else:
            S['lit'][n] = rng.randrange(W) if rng.random() < 0.6 else (S['lit'][n] + rng.choice((-2, -1, 1, 2))) % W
    else:
        v = rng.choice(('dte', 'dsg', 'dm')); s = rng.choice(ABS)
        if s not in S['var'].values():
            S['var'][v] = s
    return S

def suche(keim, dauer):
    rng = random.Random(keim); best = None; bc = 1e18; t0 = time.time()
    while time.time() - t0 < dauer:
        s = neu_zustand(rng); c, _ = kosten(s); T = 30.0
        for it in range(9000):
            s2 = mutate(s, rng); c2, _ = kosten(s2)
            if c2 <= c or rng.random() < math.exp((c - c2) / T):
                s, c = s2, c2
            T = max(0.2, T * 0.9993)
            if c < bc:
                bc, best = c, copy.deepcopy(s)
    return bc, best

def zellen(S):
    """Liste (Adresse, Text) aufsteigend; Text = (Marke, Op, Operand, Kommentar)"""
    c, (P, Q, B) = kosten(S, True)
    out = {}
    for n in TOT:
        op, opd, tg = NODE[n]
        out[B['addr'][n]] = (n, op, opd, tg)
    for n, a in B['fj'].items():
        c_, i = CHAIN_OF[n], IDX[n]
        out[a] = ('fj_' + n, '000', None, CH[c_][i + 1][0])
    for n in LITS:
        if not (S['share'][n] and n in SHAREABLE):
            out[B['lit'][n]] = ('lit_' + n, 'dw', None, NODE[n][1][1])
    return out, B, P, Q

def zeige(S):
    c, (P, Q, B) = kosten(S, True)
    print('Kosten %.2f  Vorlauf %s (Mittel %.1f)  Nachlauf %s (Mittel %.1f)  Zellen bis %04o' % (c, P, sum(P) / len(P), Q, sum(Q) / len(Q), B['top']))
    out, B, P, Q = zellen(S)
    for a in sorted(out):
        n, op, opd, tg = out[a]
        print('%04o s%02d %-8s %s %s %s' % (a, a & 31, n, op, opd if opd else '', tg or ''))
    print('Arbeitszellen (Sektor):', S['var'])

COM = {'v1': 'Eintritt: Rueckkehrwort sichern', 'v2': 'Endekennung 1', 'v3': 'y := 1 (nach 28 Schritten steht 2^28 + Y in y)', 'v4': 'R1 = a (Vorzeichen z0)',
 'v5': 'a < 0', 'v6': 'a >= 0: R2 = b', 'v7': 'b < 0: Ergebnis negativ', 'v8': 'Vorzeichen des Ergebnisses +, AC := 0', 't1': 'b', 't2': 'Exponentenfeld eb (ohne Schieben)',
 't3': 'merken', 't4': 'a', 't5': 'Exponentenfeld ea', 't6': 'ea - eb im Feld (Einheit 2^26)', 't7': 'T merken', 't8': 'b', 't9': 'Mantisse Mb (Null = Wort 0 hat Mantisse 0)',
 't10': 'mit 2^25 vergleichen', 't11': 'Mb >= 2^25: b <> 0', 't12': 'b = 0: Division durch 0: kuenstlicher Ueberlauf', 'o1': 'Mb merken', 'o2': 'a',
 'o3': 'Mantisse Ma', 'o4': 'mit 2^25 vergleichen', 'o5': 'Ma >= 2^25: a <> 0, Rest := Ma im AC, zur Schleife', 'o6': 'a = 0: Ergebnis 0',
 'an1': 'a < 0: b', 'an2': 'auch negativ: Ergebnis positiv', 'ng1': 'Vorzeichen des Ergebnisses: -', 'ng2': 'merken', 'ng3': 'weiter',
 'ps1': 'Vorzeichen des Ergebnisses: +', 'ps2': 'weiter', 'f1': 'AC := y - 2^28 = Y', 'f2': 'mit 2^27 vergleichen', 'f3': 'Y >= 2^27',
 'lo1': 'm := (Y + 1) / 2 (Mantisse stets < 2^26: Y <= 2^27 - 3)', 'lo2': 'Mantisse', 'lo3': 'T = ea - eb im Feld, Zuwachs 0', 'lo4': 'T < 0',
 'lo5': 'mit 32 * 2^26 vergleichen (ee >= 64)', 'lo6': 'Ueberlauf (Annahme A9)', 'lo7': '+ 32 * 2^26: Exponentenfeld ee', 'lo8': '+ Mantisse', 'lo9': '+ Vorzeichen',
 'lo10': 'zurueck', 'n0a': 'T + 32 * 2^26', 'n0b': '< 0: Unterlauf, Ergebnis 0 (Annahme A8)', 'n0c': '+ Mantisse', 'n0d': '+ Vorzeichen', 'n0e': 'zurueck',
 'hi1': '(Y + 2) / 2', 'hi2': '/ 2 : m := (Y + 2) / 4 (stets 2^25 <= m < 2^26: Y <= 2^28 - 4)', 'hi3': 'Mantisse', 'hi4': 'T, Zuwachs 1', 'hi5': 'T < 0',
 'hi6': 'mit 31 * 2^26 vergleichen (ee >= 64)', 'hi7': 'Ueberlauf', 'hi8': '+ 33 * 2^26', 'hi9': '+ Mantisse', 'hi10': '+ Vorzeichen', 'hi11': 'zurueck',
 'n1a': 'T + 33 * 2^26', 'n1b': '< 0: Unterlauf', 'n1c': '+ Mantisse', 'n1d': '+ Vorzeichen', 'n1e': 'zurueck'}
VARSYM = {'rueck': 'gkm_rueck', 'y': 'gkm_y', 'r1': 'gkm_r1', 'r2': 'gkm_r2', 'mb': 'gkm_mb', 'dsg': 'gkm_dsg', 'dte': 'gkm_dte', 'dm': 'gkm_dm'}
LOOP = {0o10: ('gkm_dv_one', 'dw', '1', 'Konstante 1'), 0o15: ('gkm_dv_g4', '215', 'gkm_y', ''), 0o16: ('', '210', 'gkm_dv_one', ''), 0o17: ('', '240', 'gkm_y', ''),
 0o20: ('', '330', 'gkm_dv_c28', ''), 0o21: ('', '150', 'gkm_dv_fin', 'y >= 2^28: 28 Stellen fertig'), 0o22: ('', '215', 'gkm_r', ''), 0o23: ('', '000', 'gkm_dv_l', 'naechster Durchlauf'),
 0o30: ('gkm_dv_g2', '240', 'gkm_r', ''), 0o31: ('', '000', 'gkm_dv_g4', 'Fuellsprung (Lage)'), 0o33: ('gkm_dv_n2', '215', 'gkm_y', ''), 0o34: ('', '240', 'gkm_y', ''),
 0o35: ('', '330', 'gkm_dv_c28', ''), 0o36: ('', '150', 'gkm_dv_fin', 'y >= 2^28: 28 Stellen fertig'), 0o37: ('', '215', 'gkm_r', ''), 0o40: ('', '000', 'gkm_dv_l', 'naechster Durchlauf'),
 0o52: ('gkm_dv_c28', 'dw', '02000000000', '2^28 (Endekennung)'), 0o60: ('gkm_dv_l', '330', 'gkm_mb', 'Rest mit Mb vergleichen'), 0o61: ('', '150', 'gkm_dv_ge', 'Rest >= Mb: abziehen'),
 0o62: ('', '240', 'gkm_r', 'Zweig ohne Abziehen'), 0o63: ('', '000', 'gkm_dv_n2', 'Fuellsprung (Lage)'), 0o66: ('gkm_dv_ge', '220', 'gkm_mb', ''), 0o67: ('', '000', 'gkm_dv_g2', 'Fuellsprung (Lage)')}

def marke(n):
    return 'gk_div' if n == 'v1' else ('gkm_dv_fin' if n == 'f1' else 'gkm_dv_' + n)

def ziel(tg):
    return {'$DVL': 'gkm_dv_l', '$rueck': 'gkm_rueck', '$null': 'gkm_null', '$fue': 'gkm_fue'}.get(tg) or marke(tg)

def frei_zeilen(cells):
    """Kommentarzeilen 'Freie Zellen': Versaetze (oktal, relativ zu gkm_dvw) im Fenster, die das Makro nicht belegt, als Laeufe von-bis."""
    ende = max(max(cells) + 1, ENDE)
    laeufe = []
    for v in range(ende):
        if v in cells:
            continue
        if laeufe and laeufe[-1][1] == v - 1:
            laeufe[-1][1] = v
        else:
            laeufe.append([v, v])
    teile = ['0%o' % a if a == b else '0%o..0%o' % (a, b) for a, b in laeufe]
    zeilen, aktuell = [], ''
    for t in teile:
        if len(aktuell) + len(t) + 2 > 130:
            zeilen.append(aktuell)
            aktuell = ''
        aktuell += ('' if not aktuell else ' ') + t
    zeilen.append(aktuell)
    kopf = ('# Freie Zellen: Versaetze (oktal, relativ zu gkm_dvw; Sektor = Versatz mod 040, Anfang auf 0100-Grenze), die das Makro nicht belegt; der Optimierer fuellt sie mit Literalen des Programms (die Luecken zwischen den spa-Zellen sind frei), '
            'und ein Programm darf sie auch selbst mit equ $CALCO(adr(gkm_dvw)+<Versatz>) und eigener Zelle belegen, ohne die Division zu verlangsamen (Beispiel Assembler/Claude/gk_freie_zellen/frei_belegen.asm). '
            'Die Liste ist erzeugt und gilt fuer eine Assemblierung ohne Optimierer (--no-opt); Pruefung testscripte/makro_freie_zellen_test.sh, Anzeige testscripte/makro_freie_zellen.py --makro GK_MATH_DIV.')
    return [kopf] + ['#             ' + z for z in zeilen]


def makro_text(S):
    """Text des Hilfsmakros GK_MATH_DIV: Vorlauf (gk_div), Schleife, Nachlauf in einem Fenster; liefert (text, abs_zeilen)"""
    c, (P, Q, B) = kosten(S, True)
    ziele = set(NODE[n][2] for n in TOT if NODE[n][2] and not NODE[n][2].startswith('$')) | {'v1', 'f1'}
    fjziel = {}
    cells = {}
    for n in TOT:
        op, opd, tg = NODE[n]
        lab = marke(n) if n in ziele else ''
        if opd is None:
            opr = ziel(tg)
        elif opd[0] == 'v':
            opr = VARSYM[opd[1]]
        else:
            opr = ('gkm_dv_one' if n in ('v2', 'lo1') else 'gkm_dv_c28') if (S['share'][n] and n in SHAREABLE) else 'gkm_dl_' + n
        cells[B['addr'][n]] = (lab, op, opr, COM[n])
    for n, a in B['fj'].items():
        c_, i = CHAIN_OF[n], IDX[n]
        nn = CH[c_][i + 1][0]
        cells[a] = ('', '000', marke(nn), 'Fuellsprung (Lage)')
        ziele.add(nn)
    # Marken der Fuellsprung-Ziele nachtragen
    for a, (lab, op, opr, com) in list(cells.items()):
        pass
    for n in TOT:
        a = B['addr'][n]
        if n in ziele and not cells[a][0]:
            cells[a] = (marke(n),) + cells[a][1:]
    for n in LITS:
        if not (S['share'][n] and n in SHAREABLE):
            v = NODE[n][1][1]
            cells[B['lit'][n]] = ('gkm_dl_' + n, 'dw', ('0%o' % v) if v > 7 else str(v), 'Konstante %s (%s)' % (oct(v)[2:] if v else '0', COM[n]))
    for a, v in LOOP.items():
        cells[a] = v
    zl = ['GK_MATH_DIV: MACRO', '         $SPEC   TYP=E CLASS=GK ACTION=None',
          '# GK_MATH_DIV: innere Hilfe von GK_MATH div (nicht einzeln aufrufen): Vorlauf, Divisionsschleife und Nachlauf in zeitoptimaler Sektorlage (Einsprung gk_div).',
          '#             TYP=E (Eingebettet, Assemblerdokumentation 4.32): Hilfskonstrukt ohne eigene Einmalerzeugung; GK_MATH ruft es nur im Zweig auf, der durch den Merker gkm_div schon einmalig ist. Mit TYP=M kam bei',
          '#             jedem Lauf die Warnung "TYP=Macro ohne $GLOBAL/$BLOCK"; der Rumpf bleibt im Block von GK_MATH und wandert mit ihm, der erzeugte Code ist bitgleich.',
          '#             Eigenes Makro, weil die Lage frueher adr(gkm_dva) in $CALCO brauchte (der Assembler wertet $CALCO auch in unwirksamen $IF-Zweigen aus); jetzt genuegen equ100 und spa, das Makro blieb eigenstaendig.',
          '# Lage:       Fenster ab gkm_dvw auf einer 0100-Grenze (equ100 *, Sektor 0); jede Zelle steht mit spa <Versatz mod 0100> auf ihrem Versatz, aufsteigend. spa ersetzt nur die rechten zwei Oktalziffern des Zaehlers,',
          '#             darum steht vor dem ersten Versatz jedes weiteren 0100-Blocks (0100, 0200) ein equ100 *. Die Lage stimmt nur bei Ladeadresse 0 oder einem Vielfachen von 040 (Assemblerdokumentation 3.3.14).',
          '#             Zeit vor Speicher (Festlegung 011, Gleitkomma ist Sonderfall): das Fenster belegt Zellen bis zum letzten Versatz, die Luecken bleiben im Makro ungenutzt;',
          '#             ein Programm darf sie belegen (naechste Zeilen: Freie Zellen).',
          '#             Fensterende: die Marke hinter dem Fenster (letzte Zeile des Makros) ist gemessen, nicht aus den Zellen abgeleitet (Konstante ENDE des Skripts): sie bestimmt die Sektorlage des Codes dahinter (gkm_rueck, gkm_null, gkm_fue, Addition, Multiplikation); Scan mit testscripte/grafik_messen_gk_div.sh.',
          '#             Erzeugt mit testscripte/gk_div_lage_vor.py (Lagesuche fuer Vorlauf und Nachlauf; die Schleife 010 bis 067 ist fest). Eine Aenderung der Lage laeuft ueber dieses Skript, nicht von Hand.',
          '# Zellen:     gk_div (Vorlauf), gkm_dv_l (Vergleich), gkm_dv_ge (Zweig mit Abziehen), Zweig ohne Abziehen (ohne Marke: nie Sprungziel, nur ueber den Fuellsprung gkm_dv_n2 erreicht), gkm_dv_c28 (2^28), gkm_dv_one (1), gkm_dv_fin (Nachlauf), je Literal eine Zelle gkm_dl_<Knoten>, Fuellspruenge.',
          '# Arbeitszellen: gkm_dte (T), gkm_dsg (Vorzeichen), gkm_dm (Mantisse), alle abs im Arbeitsbereich 7600 bis 7623; gkm_y, gkm_r, gkm_mb (abs 7626, 7631, 7635) wie in der Schleife.',
          '                equ100  *                                 ; Fenster auf eine 0100-Grenze (Sektor 0)',
          'gkm_dvw:                                        ; Fensteranfang']
    zl[zl.index(next(x for x in zl if 'ein Programm darf sie belegen' in x)) + 1:0] = frei_zeilen(cells)
    blk = 0
    for a in sorted(cells):
        lab, op, opr, com = cells[a]
        if (a >> 6) != blk:
            assert (a >> 6) == blk + 1, 'Block %d uebersprungen' % (blk + 1)   # equ100 * rundet nur bis zur naechsten Grenze
            blk = a >> 6
            zl.append('                equ100  *                                 ; Block ab Versatz 0%o' % (blk << 6))
        zl.append('                spa     0%02o                             ; Zelle 0%o (Sektor %d)' % (a & 0o77, a, a & 31))
        zl.append(('%-15s %-7s %-23s ; %s' % (lab + ':' if lab else '', op, opr, com)).rstrip() if lab else ('                %-7s %-23s ; %s' % (op, opr, com)).rstrip())
    e = max(max(cells) + 1, ENDE)
    if (e >> 6) != blk:
        assert (e >> 6) == blk + 1, 'Block %d uebersprungen' % (blk + 1)
        zl.append('                equ100  *                                 ; Block ab Versatz 0%o' % ((e >> 6) << 6))
    zl.append('                spa     0%02o                             ; hinter das Fenster (Versatz 0%o)' % (e & 0o77, e))
    zl.append('         MEND')
    ab = ['gkm_dte:         abs     0%o                   ; Division: T = ea - eb im Feld (Lage: Sektor %d)' % (0o7600 + S['var']['dte'], S['var']['dte']),
          'gkm_dsg:         abs     0%o                   ; Division: Vorzeichenwort des Ergebnisses (Sektor %d)' % (0o7600 + S['var']['dsg'], S['var']['dsg']),
          'gkm_dm:          abs     0%o                   ; Division: Ergebnismantisse (Sektor %d)' % (0o7600 + S['var']['dm'], S['var']['dm'])]
    return '\n'.join(zl) + '\n', ab

def einbauen(S, pfad):
    text, ab = makro_text(S)
    z = open(pfad, encoding='utf-8').read().split('\n')
    s1 = next(i for i, x in enumerate(z) if x.startswith('GK_MATH_DIV: MACRO'))
    e1 = next(i for i in range(s1, len(z)) if z[i].strip() == 'MEND')
    neu = text.rstrip('\n').split('\n')
    z[s1:e1 + 1] = neu
    # Erster Einbau (Vorlauf noch in GK_MATH): Vorlauf entfaellt dort. Spaeterer Einbau (Vorlauf schon im Fenster): nichts zu entfernen.
    v1 = next((i for i in range(s1 + len(neu), len(z)) if z[i].startswith('gk_div:') and '240' in z[i] and 'gkm_rueck' in z[i]), None)
    if v1 is not None:
        v2 = next(i for i in range(v1, len(z)) if z[i].strip().startswith('GK_MATH_DIV') and 'Hilfsmakro' in z[i])
        z[v1:v2] = ['; Vorlauf, Schleife und Nachlauf der Division stehen gemeinsam im Fenster des Hilfsmakros GK_MATH_DIV (Einsprung gk_div, Lagesuche testscripte/gk_div_lage_vor.py)']
    # abs-Zellen gkm_dte, gkm_dsg, gkm_dm: vorhandene Zeilen ersetzen (Sektor kann sich mit der Lage aendern), sonst hinter gkm_y einfuegen
    alt = [i for i, x in enumerate(z) if x.startswith(('gkm_dte:', 'gkm_dsg:', 'gkm_dm:')) and 'abs' in x]
    if alt:
        assert len(alt) == 3 and alt == list(range(alt[0], alt[0] + 3)), 'abs-Zeilen gkm_dte/dsg/dm nicht zusammenhaengend'
        z[alt[0]:alt[0] + 3] = ab
    else:
        ya = next(i for i, x in enumerate(z) if x.startswith('gkm_y:') and 'abs' in x)
        z[ya + 1:ya + 1] = ab
    open(pfad, 'w', encoding='utf-8').write('\n'.join(z))
    print('eingebaut:', pfad)

def basis():
    rng = random.Random(1); S = neu_zustand(rng)
    S['var'] = {'dte': 2, 'dsg': 6, 'dm': 7}
    c, d = kosten(S, True)
    print('sequentielle Lage: Kosten %.2f  Vorlauf %s  Nachlauf %s' % (c, d[0], d[1]))

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    if a[0] == 'suche':
        bc, best = suche(int(a[1]), float(a[2]) if len(a) > 2 else 30)
        print('beste Kosten %.2f' % bc)
        if len(a) > 3:
            json.dump(best, open(a[3], 'w'))
        zeige(best)
    elif a[0] == 'zeige':
        zeige(json.load(open(a[1])))
    elif a[0] == 'makro':
        open(a[2], 'w', encoding='utf-8').write(makro_text(json.load(open(a[1])))[0])
    elif a[0] == 'einbau':
        einbauen(json.load(open(a[1])), a[2])
    elif a[0] == 'basis':
        basis()
    else:
        print(__doc__); sys.exit(2)
