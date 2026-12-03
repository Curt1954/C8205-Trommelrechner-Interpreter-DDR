#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_befehlsanalyse.py - Befehlsliste des BIS-Minimalprogramms mit Kosten, Operandversatz und Verlusttakten je Befehl (nur Analyse, aendert nichts).
Version: BB-001 (29.11.2026)
Aufruf: python3 testscripte/bis_befehlsanalyse.py <takt.tsv> <MP.dmp> [--min N] [--nur37]
Ausgabe je ausgefuehrter Befehlsadresse (nach Adresse sortiert): Adresse, Sektor, Quelltext, n, mittlere Takte, Verlust gegenueber dem Bestwert, Operandversatz.
Modell (bis_takt_nachspiel.py): Befehl an Sektor s beginnt bei Lage 5s mod 32; III, IV je 1 Takt, Operandzugriff wartet auf die Lage des Operandsektors,
I und II je 1 Takt, dann Holen des Folgebefehls (wartet auf dessen Lage). Folgebefehl im Sektor s+1 (Durchfall): 5 Takte nur, wenn der Operand im
Sektor s+7 oder s-6 liegt (Versatz 7 oder 26), sonst 37. Sprung (000, 004): 4 Takte plus Wartezeit auf das Ziel.
Verlust = Summe (Takte - Bestwert) mit Bestwert 5 (Durchfall, Operand) bzw. 4 (Sprung ohne Operand); fuer Befehle mit wechselndem Folgebefehl nur Naeherung.
"""
import sys, re, collections
HIER = __file__.rsplit('/', 1)[0]
sys.path.insert(0, HIER)
import bis_takt_nachspiel as rp

def pos(a): return (5 * (a & 31)) & 31

def lade_dmp(f):
    d = {}
    for z in open(f, encoding='utf-8'):
        m = re.match(r'^([0-7]{4}): 00 ([0-7]{4}) ([0-7]{3}) +(.*)$', z)
        if m:
            d[int(m.group(1), 8)] = (int(m.group(2), 8), m.group(3), m.group(4).strip())
    return d

def main():
    a = sys.argv[1:]
    tsv, dmp = a[0], a[1]
    mn = int(a[a.index('--min') + 1]) if '--min' in a else 1
    nur37 = '--nur37' in a
    inst = rp.laden(tsv)
    d = lade_dmp(dmp)
    per = collections.defaultdict(lambda: [0, 0, collections.Counter(), None])  # adr -> [n, summe, folge, steps]
    for (cur, steps), n in inst.items():
        t = pos(cur); t0 = t
        for s in steps:
            t = t + 1 if s == 0 else t + ((pos(s) - t) & 31)
        dd = t - t0
        p = per[cur]
        p[0] += n; p[1] += dd * n
        p[2][steps[-1]] += n
        p[3] = steps
    ges = 0
    zeilen = []
    for adr in sorted(per):
        n, sm, folge, steps = per[adr]
        if n < mn: continue
        op, code, txt = d.get(adr, (0, '???', '?'))
        sprung = code in ('000', '004', '001') or code.startswith('0') and code[0:2] == '00'
        best = 4 if code in ('000', '004', '001') else 5
        mean = sm / n
        verl = sm - best * n
        v = (pos(op) - pos(adr)) & 31 if code not in ('000', '004', '001') else None
        zeilen.append((adr, n, mean, verl, v, code, op, txt, folge))
        ges += sm
    print('Summe Takte (nur Befehle mit n >= %d): %d' % (mn, ges))
    print('adr   sek  code op    n      mittel  verlust  vers  quelltext (Folgebefehl)')
    for adr, n, mean, verl, v, code, op, txt, folge in zeilen:
        if nur37 and mean < 29: continue
        fl = ','.join('%04o:%d' % (k, c) for k, c in folge.most_common(3))
        print('%04o  %02o   %s  %04o %5d  %6.1f  %7d  %s  %s  (%s)' % (adr, adr & 31, code, op, n, mean, verl, '--' if v is None else '%2d' % ((op & 31) - (adr & 31) & 31), txt[:60], fl))

main()
