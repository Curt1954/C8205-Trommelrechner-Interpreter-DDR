#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_takt_nachspiel.py - Nachspiel eines Taktprotokolls mit verschobenen Adressen (Zeitmodell der Trommel).
Version: BN-001 (29.11.2026)
Modell (am Protokoll geprueft: Nachspiel ohne Verschiebung ergibt genau die protokollierte Summe, 1 065 913 Takte beim Stand 022):
  Sektor s liegt bei Takt 5*s mod 32. Zeilen T (Phase I bis IV, Knoten ausser 9) kosten 1 Takt; Zeilen L/S (Zugriff) warten, bis der Sektor der
  Adresse unter dem Kopf liegt: (Lage - jetzt) mod 32 (0 moeglich); die L-Zeile Knoten 9 ist das Holen des NAECHSTEN Befehls; Phase III beginnt,
  wenn der Sektor des Befehls unter dem Kopf liegt. 616: erster Zugriff wartet, dann je Schritt 1 Takt auf den Folgesektor.
Aufruf: python3 testscripte/bis_takt_nachspiel.py <takt.tsv>      (Gesamtzahl der Takte; Modul: laden(), kosten(inst, reloc))
"""
# Nachspiel des Taktprotokolls mit verschobenen Adressen (Zeitmodell: Zugriff wartet auf Sektor, Sektor s liegt bei Takt 5*s mod 32)
import sys, collections, pickle, os

def pos(addr):                      # Taktlage des Sektors einer Adresse
    return (5 * (addr & 31)) & 31

def laden(f):
    """Liest takt.tsv und fasst gleiche Befehlsausfuehrungen zusammen: Schluessel = (Adresse, Schritte); Schritte: 0 = 1 Takt, a>0 = Zugriff auf Adresse a"""
    cache = f + '.pkl'
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(f):
        return pickle.load(open(cache, 'rb'))
    inst = collections.Counter()
    cur = None; steps = None; nxt = None
    first = True
    for line in open(f):
        if line[0] == '#': continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 11: continue
        art, kn = p[2], p[3]
        if art == 'T':
            if kn == '15':             # Phase III: neuer Befehl beginnt
                if cur is not None and steps is not None:
                    inst[(cur, tuple(steps))] += 1
                steps = [0]            # III selbst = 1 Takt
                cur = pending
            else:
                if steps is not None: steps.append(0)
        else:                           # L oder S: Zugriff
            a = int(p[10], 8)
            if art == 'L' and kn == '9':
                pending = a             # Befehl holen: Adresse des naechsten Befehls
            if steps is not None: steps.append(a)
        if art == 'L' and kn == '9' and steps is None:
            pass
    pickle.dump(inst, open(cache, 'wb'))
    return inst

def kosten(inst, reloc=lambda a: a, detail=None):
    gesamt = 0
    for (cur, steps), n in inst.items():
        c = reloc(cur)
        t = pos(c)                      # III beginnt, wenn der Sektor des Befehls unter dem Kopf liegt
        t0 = t
        for s in steps:
            if s == 0:
                t += 1
            else:
                t += (pos(reloc(s)) - t) & 31
        d = t - t0
        gesamt += d * n
        if detail is not None:
            detail[cur] += d * n
    return gesamt

if __name__ == '__main__':
    inst = laden(sys.argv[1])
    print('verschiedene Ausfuehrungen', len(inst), 'Befehle', sum(inst.values()))
    print('Gesamt Takte', kosten(inst))
