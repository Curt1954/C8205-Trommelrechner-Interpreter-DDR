#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bst4_4_zeitmessung.py - Rechenzeit des BIS-Bausteins B 4.4 je Zeichen, gemessen mit GRAFIK (Version 0.01-001, 05.12.2026)

Aufruf (von ueberall):  python3 Assembler/BIS-Bausteine/Bst4.4/bst4_4_zeitmessung.py [--arbeit ORDNER] [--behalten]
  --arbeit ORDNER  Arbeitsordner (Vorgabe: temporaer); liegt dort keine trommel.txt, laeuft vorher bst4_4_ladetest.sh mit B44_ARBEIT=ORDNER
  --behalten       Messordner (Trommel, takt.tsv) am Ende nicht loeschen
Verfahren: die Trommel aus dem Ladetest (BIS + B 4.4 + Starter mit 23 Faellen ab Zelle 1000) bekommt in Zelle 0000 den Sprung auf 1000;
GRAFIK laeuft ohne Fenster mit --trommelzeit schnell und --taktprotokoll (H G R). Gemessen wird die virtuelle Zeit vt (Wortzeit 104 us):
sie enthaelt Rechen- und Trommelwartezeit, nicht die Zeit der Geraete. Je Aufruf von 7557: Zeit vom Aufruf bis zur Zeilenschaltung des Starters,
und der Abstand von Ausgabebefehl (030) zu Ausgabebefehl = Rechenzeit je Zeichen. Rueckgabecode 0, 3 bei Umgebungsfehler.
"""
import argparse, collections, os, shutil, statistics as st, subprocess, sys, tempfile
HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
WORTZEIT_MS = 0.104          # eine Wortzeit der Trommel in ms (GRAFIK, grafik_trommel.py TICK_S)
SW_MS, STANZER_MS = 82.5, 20.0   # Schreibwerk im Mittel (75 bis 90 ms, GRAFIK-Beschreibung OP-28), Stanzer 50 Zeichen/s


def fehler(text, rc=3):
    print('bst4_4_zeitmessung: ' + text, file=sys.stderr); sys.exit(rc)


def befehle(takt):
    """Befehle mit vt in Phase III und Operationscode, Adressteil aus dem Taktprotokoll."""
    bef, cur = [], None
    for l in open(takt, encoding='utf-8'):
        if l.startswith('#'): continue
        c = l.rstrip('\n').split('\t')
        if c[2] == 'L' and c[3] == '9':
            cur = {'vt3': None, 'op': None, 'br': None}; bef.append(cur)
        elif c[2] == 'T' and c[3] == '15' and cur is not None and cur['vt3'] is None:
            cur.update(vt3=int(c[1]), op=c[7], br=c[6])
    return [b for b in bef if b['vt3'] is not None]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--arbeit'); ap.add_argument('--behalten', action='store_true')
    a = ap.parse_args()
    w = os.path.abspath(a.arbeit) if a.arbeit else tempfile.mkdtemp()
    os.makedirs(w, exist_ok=True)
    env = dict(os.environ, LC_ALL='C.UTF-8')
    if not os.path.exists(os.path.join(w, 'trommel.txt')):       # Trommel aus dem Ladetest holen
        r = subprocess.run(['bash', os.path.join(HIER, 'bst4_4_ladetest.sh')], env=dict(env, B44_ARBEIT=w, B44_ABLAGE_EGAL='1'), capture_output=True, text=True)
        if r.returncode != 0: fehler('Ladetest rc %d:\n%s' % (r.returncode, r.stdout[-800:]))
    m = os.path.join(w, 'mess'); os.makedirs(m, exist_ok=True)
    with open(os.path.join(m, 'trommel.txt'), 'w', encoding='utf-8') as f:     # Zelle 0000: Sprung auf den Starter 1000
        for l in open(os.path.join(w, 'trommel.txt'), encoding='utf-8'):
            f.write('0000: 00001000000\n' if l.startswith('0000:') else l)
    takt = os.path.join(m, 'takt.tsv')
    r = subprocess.run([sys.executable, 'c8205_grafik.py', '--ohne-fenster', '--STUMM', '--trommelzeit', 'schnell', '--trommel', os.path.join(m, 'trommel.txt'),
                        '--entwickler-tasten', 'H G R', '--taktprotokoll', takt, '--takt-max', '0'], cwd=ROOT, env=env, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(takt): fehler('GRAFIK rc %d:\n%s' % (r.returncode, (r.stdout + r.stderr)[-800:]))
    bef = befehle(takt)
    calls, i = [], 0
    while i < len(bef):                                         # Aufruf 025 7557 bis Zeilenschaltung 030 2720 des Starters
        if bef[i]['op'] == '025' and bef[i]['br'] == '7557':
            j, ausg = i + 1, []
            while j < len(bef) and not (bef[j]['op'] == '030' and bef[j]['br'] == '2720'):
                if bef[j]['op'] == '030': ausg.append(bef[j]['vt3'])
                j += 1
            if j < len(bef): calls.append((bef[i]['vt3'], ausg, bef[j]['vt3'], j - i))
            i = j
        i += 1
    if not calls: fehler('keine Aufrufe von 7557 im Taktprotokoll')
    zeichen = sum(len(c[1]) for c in calls); gesamt = sum(c[2] - c[0] for c in calls) * WORTZEIT_MS
    abst = [(c[1][k + 1] - c[1][k]) * WORTZEIT_MS for c in calls for k in range(len(c[1]) - 1)]
    anlauf = [(c[1][0] - c[0]) * WORTZEIT_MS for c in calls if c[1]]
    mit = st.mean(abst)
    print('B 4.4, Rechenzeit gemessen mit GRAFIK (Wortzeit 104 us), %d Aufrufe, %d Zeichen' % (len(calls), zeichen))
    print('Aufruf bis Zeilenschaltung: %.0f ms je Zeichen = %.1f Zeichen/s (mit Anlauf)' % (gesamt / zeichen, zeichen / (gesamt / 1000)))
    print('Anlauf (Aufruf bis erstes Zeichen): %.0f bis %.0f ms, Mittel %.0f ms' % (min(anlauf), max(anlauf), st.mean(anlauf)))
    print('Abstand Zeichen zu Zeichen: kleinster %.0f, Mittel %.0f, Median %.0f, groesster %.0f ms; Dauerleistung Mittel %.1f Zeichen/s'
          % (min(abst), mit, st.median(abst), max(abst), 1000 / mit))
    print('Vergleich: Schreibwerk %.1f ms je Zeichen (%.1f Zeichen/s), Stanzer %.0f ms (%.0f Zeichen/s): Baustein im Mittel %.1f mal so langsam wie das Schreibwerk, %.1f mal so langsam wie der Stanzer'
          % (SW_MS, 1000 / SW_MS, STANZER_MS, 1000 / STANZER_MS, mit / SW_MS, mit / STANZER_MS))
    d = collections.defaultdict(list)
    for x, y in zip(bef, bef[1:]): d[x['op']].append(y['vt3'] - x['vt3'])
    ges, n = sum(sum(v) for v in d.values()), len(bef) - 1
    unter = sum(min(v) * len(v) for v in d.values())
    print('Lage: %d Befehle, im Mittel %.1f Wortzeiten je Befehl; Untergrenze bei bester Sektorlage (je Code kuerzester beobachteter Abstand): %.0f%% der gemessenen Zeit'
          % (n, ges / n, 100 * unter / ges))
    if not a.arbeit and not a.behalten: shutil.rmtree(w, ignore_errors=True)
    elif a.behalten or a.arbeit: print('Messordner: ' + m)
    return 0


if __name__ == '__main__':
    sys.exit(main())
