#!/usr/bin/env python3
"""fk_div_lage.py - Lagesuche fuer die Bitschleife der Division von FK_MATH (Fenster ab fkm_dvw in c82ass.makros).
Zeitmodell wie testscripte/gk_div_lage.py (Sektor n bei Takt 5n mod 32; Einzelbefehl: Operand ab Holzeit+2, naechstes Holen 2 nach dem Operandzugriff; Sprung +4).
Gesucht: Sektoren der Zellen r, y, xb, cn, eins und Lage der Befehlsketten (Strahlsuche, Fuellspruenge erlaubt). Vier Wege je Durchlauf, gleich gewichtet.
Aufruf: python3 testscripte/fk_div_lage.py einbau <c82ass.makros> [<sekunden=60> [<keim=1>]]   sucht und setzt das Fenster ein (einbau verlangt die sequentielle Schleife als Ausgang).
        python3 testscripte/fk_div_lage.py fuellen <c82ass.makros>                           legt die Zweige aus FUELLER in die Luecken des Fensters (groesster zuerst, erste passende Luecke) und schreibt den Kopf neu.
        python3 testscripte/fk_div_lage.py kopf <c82ass.makros>                              schreibt die Zeilen 'Freie Zellen' im Makrokopf neu.
Lueckenfuellung: die Zweige stehen nur hier (FUELLER, dazu die Zellen DATEN) und im Fenster; jeder wird angesprungen und endet auf einem Sprung. einbau ruft fuellen selbst."""
import random, sys, time

W = 0o200                       # Fensterbreite
BEAM = 24
OPS = ('r', 'y', 'xb', 'cn', 'eins')
SPR = ('000', '040')
DG = [('240', 'r'), ('215', 'y'), ('210', 'eins')]
N0 = [('210', 'xb'), ('240', 'r'), ('215', 'y')]
DN = [('240', 'y'), ('215', 'cn'), ('240', 'cn'), ('040', '@fkm_dl'), ('000', '@fkm_dx')]
CMP0 = [('211', 'r'), ('220', 'xb'), ('210', 'r')]
CMP1 = CMP0 + [('210', 'eins')]
# Ketten: (Marke, Befehle, Vorgaengerkette); die Kette beginnt als Ziel des Sprungs am Ende ('verzweigung') der Vorgaengerkette
KETTEN = [
    ('fkm_dl', [('211', 'y'), ('040', '@fkm_d1')], None),
    ('fkm_d0', CMP0 + [('040', '@fkm_n0')] + DG + DN, ('fkm_dl', False)),   # schliesst unmittelbar an
    ('fkm_d1', CMP1 + [('040', '@fkm_n1')] + DG + DN, ('fkm_dl', True)),
    ('fkm_n0', N0 + DN, ('fkm_d0', True)),
    ('fkm_n1', N0 + DN, ('fkm_d1', True)),
]
EXIT = [('311', 'y'), ('040', '@fkm_fue'), ('000', '@fkm_fin')]

def nxt(t, sec):
    return t + ((5 * sec - t) % 32)

def dauer(f, op, opsec, ns):
    if op in SPR:
        return nxt(f + 4, ns)
    return nxt(nxt(f + 2, opsec) + 2, ns)

def kette(befehle, start, tstart, belegt, sek, folgend):
    """Strahlsuche. start: feste Anfangsadresse oder None. tstart: Funktion Adresse -> Holzeit. folgend: erste Zelle muss start sein.
    Zustand: (Zeit, [(adr, op, operand)], belegte Zellen, Zeit beim ersten 040-Verzweigen)"""
    anf = [start] if start is not None else [a for a in range(W) if a not in belegt]
    anf = sorted(anf, key=lambda a: (tstart(a), a))[:BEAM]
    st = [(tstart(a), a, [], belegt | {a}, None) for a in anf if a not in belegt]
    for i, (op, od) in enumerate(befehle):
        neu = []
        letzter = i == len(befehle) - 1
        ops = None if op in SPR else sek[od]
        for t, a, lst, bel, vz in st:
            l2 = lst + [(a, op, od)]
            v2 = vz
            if op == '040' and i < len(befehle) - 2 and vz is None:
                v2 = t                      # Holzeit des Verzweigungsbefehls
            if letzter or (op == '040' and od == '@fkm_dl'):
                if letzter:
                    neu.append((t, a, l2, bel, v2)); continue
                # Ruecksprung: Rundenzeit steht fest; die Zelle dahinter (nicht genommen) gehoert zum Ausgang
                if a + 1 < W and a + 1 not in bel:
                    neu.append((nxt(t + 4, 0), a + 1, l2, bel | {a + 1}, v2))
                continue
            n = a + 1
            if n < W and n not in bel:
                neu.append((dauer(t, op, ops, n & 31), n, l2, bel | {n}, v2))
                # Fuellsprung: erst der Befehl, dann in n der Sprung nach b
                tf = dauer(t, op, ops, n & 31)
                kand = {}
                for b in range(W):
                    if b not in bel and b != n:
                        kand.setdefault(b & 31, b)
                for b in sorted(kand.values(), key=lambda b: nxt(tf + 4, b & 31))[:3]:
                    neu.append((nxt(tf + 4, b & 31), b, l2 + [(n, '000', '=%d' % b)], bel | {n, b}, v2))
        if letzter or (op == '040' and od == '@fkm_dl'):
            if op == '040' and od == '@fkm_dl':
                # letzter Eintrag DN ('000 fkm_dx') liegt in der Zelle hinter dem Ruecksprung
                res = [(t, a, l2 + [(a, '000', '@fkm_dx')], bel, v2) for t, a, l2, bel, v2 in neu]
                return sorted(res, key=lambda s: s[0])[:BEAM]
        neu.sort(key=lambda s: (s[0], len(s[3])))
        st = neu[:BEAM]
        if not st:
            return []
    return st

def lage(sek, cell):
    """sek: Sektor je Operand, cell: Adresse je Operandenzelle. Liefert (Kosten, Ketten) oder None."""
    belegt = set(cell.values()) | {0, 1}
    fertig, zeit, vzeit = {}, [], {}
    head = [(0, '211', 'y'), (1, '040', '@fkm_d1')]
    t1 = dauer(0, '211', sek['y'], 1)
    fertig['fkm_dl'] = head
    for name, bef, vor in KETTEN[1:]:
        v, genommen = vor
        tv = t1 if v == 'fkm_dl' else vzeit[v]
        if v == 'fkm_dl' and not genommen:
            r = kette(bef, 2, lambda a: nxt(tv + 4, a & 31), belegt, sek, True)
        else:
            r = kette(bef, None, lambda a: nxt(tv + 4, a & 31), belegt, sek, False)
        if not r:
            return None
        t, a, lst, bel, vz = r[0]
        belegt = bel
        fertig[name] = lst
        vzeit[name] = vz
        zeit.append(t)
    # Ausgang (nicht zeitkritisch): drei aufeinanderfolgende freie Zellen
    for a in range(W - 3):
        if not ({a, a + 1, a + 2} & belegt):
            fertig['fkm_dx'] = [(a + i, op, od) for i, (op, od) in enumerate(EXIT)]
            break
    else:
        return None
    # zeit: d0 (Bit q=1), d1, n0, n1 = die vier Wege
    return sum(zeit) / 4.0, fertig

def zufall(rnd):
    sek = {k: rnd.randrange(32) for k in OPS}
    return sek

def zellen(sek):
    cell = {}
    for k in OPS:
        a = sek[k] + 0o100
        while a in cell.values():
            a += 0o40
        if a >= W:
            return None
        cell[k] = a
    return cell

def suche(sekunden, keim):
    rnd = random.Random(keim)
    best = None
    t0 = time.time()
    cur = None
    while time.time() - t0 < sekunden:
        if cur is None or rnd.random() < 0.25:
            s = zufall(rnd)
        else:
            s = dict(cur)
            for k in rnd.sample(OPS, rnd.choice((1, 1, 2))):
                s[k] = (s[k] + rnd.choice((1, -1, 7, -7, 13, rnd.randrange(32)))) % 32
        c = zellen(s)
        r = c and lage(s, c)
        if r and (best is None or r[0] <= best[0]):
            best = (r[0], r[1], s, c)
            cur = s
    return best

def text(best):
    kosten, ketten, sek, cell = best
    adr = {}
    marken = {}
    for name, lst in ketten.items():
        marken[lst[0][0]] = name
    for name, lst in ketten.items():
        for a, op, od in lst:
            adr[a] = (op, od)
    namen = {'r': 'fkm_r', 'y': 'fkm_y', 'xb': 'fkm_xb', 'cn': 'fkm_cn', 'eins': 'fkm_c1'}
    for k, a in cell.items():
        adr[a] = ('dw', '1') if k == 'eins' else ('db', '1')
        marken[a] = namen[k]
    # Ziele der Fuellspruenge brauchen Marken
    for a, (op, od) in list(adr.items()):
        if od.startswith('='):
            b = int(od[1:])
            marken.setdefault(b, 'fkm_f%03o' % b)
    kom = {'211': 'laden', '220': 'abziehen', '210': 'addieren', '240': 'speichern', '215': 'laden und links schieben',
           '040': 'Sprung, wenn negativ', '000': 'Sprung', '311': 'AC := Quotient', 'db': 'Arbeitszelle', 'dw': 'Konstante 1'}
    z = ['; ---- Fenster der Bitschleife (erzeugt von testscripte/fk_div_lage.py, nicht von Hand aendern). Zeit vor Speicher; Zellen mit spa auf ihrem Versatz zu fkm_dvw',
         '                equ100  *                       ; Fenster auf eine 0100-Grenze (Sektor 0)',
         'fkm_dvw:                                        ; Fensteranfang']
    block = 0
    for a in sorted(adr):
        while a // 0o100 > block:
            block += 1
            z.append('                equ100  *                       ; Block ab Versatz %04o' % (block * 0o100))
        op, od = adr[a]
        if od.startswith('='):
            od = marken[int(od[1:])]
        elif od.startswith('@'):
            od = od[1:]
        elif od in namen:
            od = namen[od]
        z.append('                spa     %03o                     ; Versatz %04o' % (a % 0o100, a))
        m = marken[a] + ':' if a in marken else ''
        z.append('%-16s%-8s%-24s; %s' % (m, op, od, kom[op]))
    return '\n'.join(z) + '\n'

ENDMARKE = '; ---- Multiplikation'      # erste Zeile hinter dem Fenster
TAG = '[Fueller] '                      # Kennzeichen im Kommentar: diese Fensterzeile ist ein Fueller
# Zweige ausserhalb der Bitschleife: (Marke, OR, Adresse, Kommentar)
FUELLER = [
    [('fkm_ml', '213', 'fkm_t', 'AC := t / 2'), ('', '240', 'fkm_cn', 'cn := t / 2'), ('', '210', 'fkm_cn', 'AC := 2 * (t / 2)'),
     ('', '240', 'fkm_d', 'd := 2 * (t / 2)'), ('', '211', 'fkm_t', 't'), ('', '220', 'fkm_d', 't - 2 * (t / 2) = unterstes Bit von t'),
     ('', '240', 'fkm_d', 'd := unterstes Bit von t'), ('', '311', 'fkm_d', 'AC := d, V3 bei d = 0'), ('', '170', 'fkm_m0', 'Bit 0: nichts addieren'),
     ('', '211', 'fkm_y', 'Summe'), ('', '210', 'fkm_xa', '+ a * 2^i (Ueberlauf: Maschine)'), ('', '240', 'fkm_y', 'merken'),
     ('fkm_m0', '211', 'fkm_cn', 't / 2'), ('', '240', 'fkm_t', 't := t / 2'), ('', '311', 'fkm_t', 'AC := t, V3 bei t = 0'),
     ('', '170', 'fkm_me', 't = 0: alle Bits behandelt'), ('', '211', 'fkm_xa', 'a * 2^i'), ('', '210', 'fkm_xa', '2 mal'),
     ('', '240', 'fkm_xa', 'a * 2^(i+1) (nur, wenn noch Bits folgen; Ueberlauf: Maschine)'), ('', '000', 'fkm_ml', 'naechstes Bit')],
    [('fkm_fin', '240', 'fkm_z', 'Vorzeichen anbringen: Betrag merken'), ('', '211', 'fkm_sg', 'sg'), ('', '330', '#1', 'mit 1 vergleichen'),
     ('', '170', 'fkm_ng', '1: Ergebnis negativ'), ('', '211', 'fkm_z', 'Betrag'), ('', '000', 'fkm_rueck', 'zurueck')],
    [('fkm_b0', '311', 'fkm_fl', 'b = 0: AC := fl, V3 bei Multiplikation'), ('', '170', 'fkm_null', 'Multiplikation mit 0: Ergebnis 0'),
     ('fkm_fue', '211', '#037777777777', 'Division durch 0, Quotient zu gross: 2^32 - 1'), ('', '210', '#1', '+ 1: Ueberlauf (FUE), Halt beim naechsten Befehl'),
     ('', '000', 'fkm_rueck', '(nie erreicht)')],
    [('fkm_me', '311', 'fkm_r', 'AC := unterstes Bit von b, V3 bei 0'), ('', '170', 'fkm_mz', '0: fertig'), ('', '211', 'fkm_y', 'Summe'),
     ('', '210', 'fkm_h', '+ a / 2 (Ueberlauf: Maschine)'), ('', '000', 'fkm_fin', 'Betrag des Produkts im AC')],
    [('fkm_ng', '221', 'fkm_z', 'AC := -Betrag'), ('', '000', 'fkm_rueck', 'zurueck')],
    [('fkm_mz', '211', 'fkm_y', 'Betrag des Produkts (Wort)'), ('', '000', 'fkm_fin', 'Vorzeichen anbringen')],
    [('fkm_null', '001', 'fkm_rueck', 'Ergebnis 0: AC loeschen, zurueck')],
]
# Arbeitszellen der ml-Schleife in Luecken auf guenstigen Sektoren (sonst wird fk_mul durch die neue Lage langsamer): (Marke, Sektor, Kommentar)
DATEN = [('fkm_t', 11, 'Hilfszelle (Multiplikator)'), ('fkm_d', 1, 'unterstes Bit des Multiplikators'), ('fkm_xa', 28, 'Operand a (dann Betrag)')]

def fenster(zeilen):
    '''(Anfang, Ende, {Versatz: Befehlszeile}) des eingebauten Fensters.'''
    i = next(k for k, z in enumerate(zeilen) if z.startswith('fkm_dvw:'))
    j = next(k for k in range(i, len(zeilen)) if zeilen[k].startswith(ENDMARKE))
    bel = {}
    for k in range(i, j):
        if zeilen[k].split()[:1] == ['spa']:
            bel[int(zeilen[k].split('Versatz')[1], 8)] = zeilen[k + 1]
    return i, j, bel

def fuellen(pfad):
    zeilen = open(pfad, encoding='utf-8').read().split('\n')
    i, j, bel = fenster(zeilen)
    bel = {a: z for a, z in bel.items() if TAG not in z}
    ende = max(bel) + 1
    for zweig in sorted(FUELLER, key=len, reverse=True):
        n = len(zweig)
        a = next((a for a in range(ende - n) if all(a + k not in bel for k in range(n))), None)
        if a is None:
            sys.exit('keine Luecke fuer %s (%d Zellen)' % (zweig[0][0], n))
        for k, (m, op, od, kom) in enumerate(zweig):
            bel[a + k] = '%-16s%-8s%-24s; %s%s' % (m + ':' if m else '', op, od, TAG, kom)
    for m, sektor, kom in DATEN:
        a = next((a for a in range(ende) if a not in bel and a % 32 == sektor), None)
        if a is None:
            sys.exit('keine freie Zelle auf Sektor %d fuer %s' % (sektor, m))
        bel[a] = '%-16s%-8s%-24s; %s%s' % (m + ':', 'db', '1', TAG, kom)
    neu, block = [zeilen[i]], 0
    for a in sorted(bel):
        while a // 0o100 > block:
            block += 1
            neu.append('                equ100  *                       ; Block ab Versatz %04o' % (block * 0o100))
        neu.append('                spa     %03o                     ; Versatz %04o' % (a % 0o100, a))
        neu.append(bel[a])
    zeilen[i:j] = neu
    open(pfad, 'w', encoding='utf-8').write('\n'.join(zeilen))

def einbau(pfad, best):
    s = open(pfad, encoding='utf-8').read()
    a = s.index('fkm_dl:         211     fkm_y')
    b = s.index(ENDMARKE, a)
    kopf = '                000     fkm_dl                  ; in das Fenster\n'
    s = s[:a] + kopf + text(best) + s[b:]
    for n in ('fkm_xb', 'fkm_r', 'fkm_y', 'fkm_cn'):      # diese Zellen liegen jetzt im Fenster
        i = s.index('FK_MATH: MACRO 1')
        j = s.index('\n%s:' % n, i) + 1
        if s[j:].split('\n', 1)[0].split()[1] == 'db' and j < s.index('fkm_md:         211', i):
            s = s[:j] + s[s.index('\n', j) + 1:]
    open(pfad, 'w', encoding='utf-8').write(s)

def kopf(pfad):
    """Kopfkommentarzeilen 'Freie Zellen' von FK_MATH aus dem eingebauten Fenster erzeugen; liefert die Fensterlaenge."""
    zeilen = open(pfad, encoding='utf-8').read().split('\n')
    bel = set(fenster(zeilen)[2])
    ende = max(bel) + 1
    gr, a = [], 0
    while a < ende:
        if a not in bel:
            b = a
            while b + 1 < ende and b + 1 not in bel:
                b += 1
            gr.append('%03o' % a if a == b else '%03o..%03o' % (a, b))
            a = b
        a += 1
    neu = ['# Freie Zellen: Versaetze (oktal, relativ zu fkm_dvw) im Fenster der Bitschleife von fk_div, die das Makro nicht belegt (erzeugt von testscripte/fk_div_lage.py):']
    neu += ['#             ' + ' '.join(gr[k:k + 12]) for k in range(0, len(gr), 12)]
    zeilen = [z for z in zeilen]
    m = next(k for k, z in enumerate(zeilen) if z.startswith('FK_MATH: MACRO'))
    n = next(k for k in range(m, len(zeilen)) if zeilen[k].startswith('$PR1'))
    alt = [k for k in range(m, n) if zeilen[k].startswith('# Freie Zellen:')]
    if alt:
        k = alt[0] + 1
        while zeilen[k].startswith('#             '):
            k += 1
        zeilen[alt[0]:k] = neu
    else:
        zeilen[n:n] = neu
    open(pfad, 'w', encoding='utf-8').write('\n'.join(zeilen))
    return ende

if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'fuellen':
        fuellen(sys.argv[2]); print('Fensterlaenge 0%o' % kopf(sys.argv[2])); sys.exit(0)
    if len(sys.argv) == 3 and sys.argv[1] == 'kopf':
        print('Fensterlaenge 0%o' % kopf(sys.argv[2])); sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] != 'einbau':
        print(__doc__); sys.exit(2)
    best = suche(float(sys.argv[3]) if len(sys.argv) > 3 else 60, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    print('Takte je Durchlauf (Modell, Mittel der 4 Wege): %.1f' % best[0], 'Sektoren', best[2])
    einbau(sys.argv[2], best)
    fuellen(sys.argv[2])
    print('Fensterlaenge 0%o (Tabelle FENSTER in makro_freie_zellen.py)' % kopf(sys.argv[2]))
