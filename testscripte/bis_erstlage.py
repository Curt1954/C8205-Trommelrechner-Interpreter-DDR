#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_erstlage.py - erste gueltige Lage fuer das BIS-Minimalprogramm nach einer Codeaenderung (Einheiten neu, Zahl der Zellen anders).
Version: EL-001 (29.11.2026). Nur Rechnung, aendert kein Programm.

Warum: bis_platzierung.py braucht ein Taktprotokoll des laufenden Programms; das Programm braucht dafuer irgendeine gueltige Lage. Dieses Skript legt die Einheiten
aus bis_platzierung.py (LAEUFE, EINZEL) nach der Regel "groesster Lauf zuerst, kleinstes passendes Fenster" in die Fenster des Programmbereichs (zwischen den festen Zellen
FEST und dem Druckkern 0102..0136); die Einzelzellen fuellen den Rest, uebrige Zellen bleiben Loecher. Die Arbeitszellen behalten ihre abs-Adressen aus der Quelle.
Die Quelle muss fuer bis_platzierung_anwenden.py lesbar sein (Zellen mit Adressen; die geaenderten Einheiten duerfen auf beliebigen, auch ausserhalb 0040..0377
liegenden Adressen stehen, z. B. ab 0400). Ergebnis ist eine Lage-JSON; das Anwenden macht bis_platzierung_anwenden.py.

Aufruf: python3 testscripte/bis_erstlage.py <MP.asm> --aus lage.json
"""
import sys, os, json, argparse

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bis_platzierung as bp
import bis_platzierung_anwenden as an


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('asm')
    ap.add_argument('--aus', required=True)
    a = ap.parse_args()
    zeilen = an.lese(a.asm)
    absz, zellen, erste = an.zerlege(zeilen)
    label = {lab: ad for ad, (lab, _) in zellen.items() if lab}
    absw = bp.lade_abs(a.asm)
    fest = set()
    for n, s, l in bp.FEST:
        fest.update(range(s, s + l))
    fest.update(range(label['ab'], label['ab'] + bp.KERN_N))
    # Fenster
    fenster = []
    ad = bp.PLO
    while ad <= bp.PHI:
        if ad in fest:
            ad += 1
            continue
        b = ad
        while b + 1 <= bp.PHI and (b + 1) not in fest:
            b += 1
        fenster.append([ad, b - ad + 1])        # Start, freie Laenge ab Start (belegt wird vorn)
        ad = b + 1
    gesamt = sum(f[1] for f in fenster)
    laeufe = [(n, s, l) for n, s, l in bp.LAEUFE if n != 'kern']
    bedarf = sum(l for _, _, l in laeufe) + len(bp.EINZEL)
    print('Fenster: %d, freie Zellen: %d, Bedarf: %d, Loecher: %d' % (len(fenster), gesamt, bedarf, gesamt - bedarf))
    if bedarf > gesamt:
        print('FEHLER: zu wenig Platz'); sys.exit(16)
    lage = {}
    belegt = set()
    rest = [dict(lo=f[0], n=f[1], pos=f[0]) for f in fenster]    # pos = naechste freie Adresse im Fenster
    for n, s, l in sorted(laeufe, key=lambda x: -x[2]):
        pass_ = [f for f in rest if f['lo'] + f['n'] - f['pos'] >= l]
        if not pass_:
            print('FEHLER: kein Fenster fuer Lauf', n, l); sys.exit(16)
        f = min(pass_, key=lambda f: f['lo'] + f['n'] - f['pos'])
        lage[n] = f['pos']
        belegt.update(range(f['pos'], f['pos'] + l))
        f['pos'] += l
    frei = [x for f in rest for x in range(f['lo'], f['lo'] + f['n']) if x not in belegt]
    for i, n in enumerate(bp.EINZEL):
        lage[n] = frei[i]
    for n, syms in bp.ARBEIT:
        lage[n] = absw[syms[0]]
    json.dump(lage, open(a.aus, 'w'), indent=0, sort_keys=True)
    print('Lage geschrieben:', a.aus, '(%d Einheiten)' % len(lage))


if __name__ == '__main__':
    main()
