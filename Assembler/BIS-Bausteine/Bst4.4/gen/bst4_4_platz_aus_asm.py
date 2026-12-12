#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_platz_aus_asm.py - rekonstruiert gen/bst4_4_platz.json aus einer fertig platzierten bst4_4.asm (Version 0.01-001, 06.12.2026)

Zweck: Die Platzierungsdatei bst4_4_platz.json (Ergebnis von bst4_4_platz.py, wird von bst4_4_gen.py gelesen) lag nicht im Zip. Dieses Skript liest die abgenommene
       Platzierung aus der .asm zurueck: jede Codezelle (Konstante, Befehl) steht dort auf ihrer Adresse (Zeilen 'equ'), die Arbeitszellen als Zeilen 'name: abs <Adresse>'.
Verfahren: Der Generator wird ohne Plan geladen (B44_OHNE_PLATZ=1); seine Codezellen in Erzeugungsreihenfolge geben Index und Hash. Jede Zelle der platzierten .asm wird
       der Zelle mit gleicher Quelltextzeile zugeordnet (gleichlautende Zeilen sind austauschbar und aendern die erzeugte .asm nicht).
Aufruf:  python3 gen/bst4_4_platz_aus_asm.py [<platzierte bst4_4.asm>] [--aus <json>]   (Vorgabe: ../bst4_4.asm, gen/bst4_4_platz.json)
Danach:  python3 gen/bst4_4_gen.py   muss dieselbe .asm erzeugen (cmp); sonst Abbruch dieses Skripts mit Rueckgabecode 1.
"""
import argparse, json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
os.environ['B44_OHNE_PLATZ'] = '1'
import bst4_4_gen as G


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('asm', nargs='?', default=os.path.join(HIER, '..', 'bst4_4.asm'))
    ap.add_argument('--aus', default=os.path.join(HIER, 'bst4_4_platz.json'))
    a = ap.parse_args()
    L0, _ = G.baustein()
    z0 = G.codezellen(L0)                                          # Zellen ohne Plan, Index = Reihenfolge
    zeilen = open(a.asm, encoding='utf-8').read().split('\n')
    zp = G.codezellen(zeilen)                                      # Zellen der platzierten .asm mit ihrer Adresse
    if len(zp) != len(z0):
        print('Zellenzahl verschieden: Plan-Quelle %d, Generator %d' % (len(zp), len(z0)), file=sys.stderr); return 1
    frei = {}
    for i, z in enumerate(z0): frei.setdefault(z['zeile'].rstrip(), []).append(i)
    code = {}
    for z in zp:
        lst = frei.get(z['zeile'].rstrip())
        if not lst:
            print('Zeile ohne Gegenstueck im Generator: %s' % z['zeile'][:80], file=sys.stderr); return 1
        code[str(lst.pop(0))] = z['adr']
    work = {}
    for l in zeilen:
        m = re.match(r'^(\w+):\s+abs\s+0?([0-7]+)\b', l)
        if m and m.group(1) in G.ABSZ and m.group(1) not in ('X', 'X1'): work[m.group(1)] = int(m.group(2), 8)
    fehlt = [n for n in G.ABSZ if n not in ('X', 'X1') and n not in work]
    if fehlt:
        print('Arbeitszellen nicht gefunden: %s' % fehlt, file=sys.stderr); return 1
    plan = {'hash': G.codehash(z0), 'code': code, 'work': {n: work[n] for n in G.ABSZ if n not in ('X', 'X1')}}
    json.dump(plan, open(a.aus, 'w'), indent=0)
    print('%s geschrieben: %d Codezellen, %d Arbeitszellen, Hash %s' % (os.path.basename(a.aus), len(code), len(plan['work']), plan['hash']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
