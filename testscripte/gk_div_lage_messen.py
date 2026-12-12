#!/usr/bin/env python3
"""gk_div_lage_messen.py - messende Lagesuche fuer die Division von GK_MATH (Hilfsmakro GK_MATH_DIV in c82ass.makros).
Das Kostenmodell von testscripte/gk_div_lage_vor.py kennt die Lage des Codes hinter dem Fenster nicht (Nachlauf real hoeher als im Modell).
Dieses Skript ersetzt das Modell durch die Messung: Zustand (und Fensterende ENDE) mutieren, mit dem Einbau aus gk_div_lage_vor.py in
Assembler/Sourcecode/c82ass.makros einbauen, testscripte/grafik_messen_gk_div.sh laufen lassen (Test wahr und \"Takte insgesamt\" von
gk_zeit_mess), nur Gleichstand oder Verbesserung behalten. Ein Versuch dauert rund 4 s.
Aufruf (aus dem Projektstamm): python3 testscripte/gk_div_lage_messen.py <zustand.json> <ausgabe.json> [<sekunden=150> [<keim=1> [<modellgrenze=4>]]]
  <zustand.json>   Startzustand (Ausgabe von gk_div_lage_vor.py suche; Schluessel 'ende' optional, sonst ENDE aus dem Skript)
  <ausgabe.json>   bester gemessener Zustand samt Schluessel 'ende' und 'takte'
  <modellgrenze>   ein Kandidat wird nur gemessen, wenn seine Modellkosten hoechstens so viel ueber dem Stand liegen (spart Messungen)
Ende: c82ass.makros enthaelt den besten Stand (ohne Verbesserung wieder den Anfangsstand). BZ-Sollwerte von gk_math_op und
gk_trigonomie_sin danach pruefen (asm_und_test.sh), sie haengen an der Lage des Fensters und seines Endes."""
import sys, os, re, json, random, shutil, subprocess, time, copy, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gk_div_lage_vor as L

MAKROS = 'Assembler/Sourcecode/c82ass.makros'
GRENZEN = (0o230, 0o277)          # Bereich des Fensterendes (wie der Scan in gk_div_lage_vor.py)

def messen():
    """liefert Takte insgesamt von gk_zeit_mess oder None (Assemblierung oder Test fehlgeschlagen)"""
    try:
        r = subprocess.run(['bash', 'testscripte/grafik_messen_gk_div.sh'], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None
    if 'Test wahr' not in r.stdout:
        return None
    m = re.search(r'Takte insgesamt: (\d+)', r.stdout)
    return int(m.group(1)) if m else None

def einbauen(S, ende):
    L.ENDE = ende
    with contextlib.redirect_stdout(io.StringIO()):      # Meldung "eingebaut" unterdruecken
        L.einbauen(S, MAKROS)

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); return 2
    dauer = float(a[2]) if len(a) > 2 else 150.0
    rng = random.Random(int(a[3]) if len(a) > 3 else 1)
    grenze = float(a[4]) if len(a) > 4 else 4.0
    S = json.load(open(a[0]))
    ende = S.pop('ende', L.ENDE); S.pop('takte', None)
    sicher = MAKROS + '.messen_sicher'
    shutil.copyfile(MAKROS, sicher)
    try:
        einbauen(S, ende)
        cur = messen()
        if cur is None:
            print('Startzustand nicht messbar'); return 3
        best = (cur, copy.deepcopy(S), ende)
        print('Start: ende 0%o  Takte %d' % (ende, cur), flush=True)
        n = m = 0; t0 = time.time(); cm = L.kosten(S)[0]
        while time.time() - t0 < dauer:
            S2, e2 = S, ende
            if rng.random() < 0.35:
                e2 = min(max(ende + rng.choice((-3, -2, -1, 1, 2, 3)), GRENZEN[0]), GRENZEN[1])
            else:
                S2 = L.mutate(S, rng)
                if rng.random() < 0.3:
                    S2 = L.mutate(S2, rng)
                c2 = L.kosten(S2)[0]
                if c2 >= 1e8 or c2 > cm + grenze:
                    continue
            if S2 == S and e2 == ende:
                continue
            n += 1
            einbauen(S2, e2)
            t = messen(); m += t is not None
            if t is not None and t <= cur:
                if t < cur:
                    print('  Versuch %d (%.0f s): ende 0%o  Takte %d (-%d)' % (n, time.time() - t0, e2, t, cur - t), flush=True)
                S, ende, cur, cm = S2, e2, t, L.kosten(S2)[0]
                if t < best[0]:
                    best = (t, copy.deepcopy(S), ende)
        print('Versuche %d, messbar %d; bester Stand: ende 0%o  Takte %d' % (n, m, best[2], best[0]))
        out = dict(best[1]); out['ende'] = best[2]; out['takte'] = best[0]
        json.dump(out, open(a[1], 'w'))
        einbauen(best[1], best[2])           # c82ass.makros traegt den besten Stand
        return 0
    except BaseException:
        shutil.copyfile(sicher, MAKROS)       # Abbruch: Anfangsstand wiederherstellen
        raise
    finally:
        if os.path.exists(sicher): os.remove(sicher)

if __name__ == '__main__':
    sys.exit(main())
