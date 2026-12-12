#!/usr/bin/env python3
"""gk_div_takte.py - wertet das Taktprotokoll (GRAFIK --taktprotokoll, TP-002) eines gk_zeit_mess-Laufs aus.
Je Befehl: Dauer = vt(Phase III dieses Befehls) bis vt(Phase III des Folgebefehls), Wartezeit eingeschlossen
(wie testscripte/grafik_takt_schleife.py). Ausgabe: Takte insgesamt, je gk_div-Aufruf, in der Divisionsschleife, je Durchlauf.
Aufruf: python3 testscripte/gk_div_takte.py <takt.tsv> <von_adresse> <bis_adresse> [--zaehl=<adresse>] [--ohne=<von>-<bis>,...] [--arten]
  von/bis: Adressen (oktal) des ersten und letzten Befehls der Schleife (gkm_dv_l bis gkm_dv_fin aus der .sym), beide einschliesslich. Bei der Fensterlage (GK_MATH_DIV) ist von = gkm_dvw, bis = letzte Zelle des Fensters (gkm_dv_fin - 1).
  --zaehl: Adresse, deren Ausfuehrungen als Durchlaeufe zaehlen (Standard: von; bei der Fensterlage gkm_dv_l).
  --ohne: Adressbereiche (oktal) im Fenster, die nicht zur Schleife gehoeren (Lueckenfueller).
  --arten: zusaetzlich mittlere Takte je Befehlsart (OR) und je Folge (Befehl -> Folgebefehl) der Schleife."""
import sys
from collections import defaultdict

def lies(pfad):
    """Liefert die Liste (adresse, or_, br, vt_III) in Ausfuehrungsreihenfolge."""
    folge = []
    adr = None
    with open(pfad, encoding='utf-8', errors='replace') as f:
        for z in f:
            if z.startswith('#'):
                continue
            s = z.rstrip('\n').split('\t')
            if len(s) < 11:
                continue
            if s[2] == 'L' and s[3] == '9':
                adr = int(s[10], 8)
            elif s[2] == 'T' and s[3] == '15' and adr is not None:
                folge.append((adr, s[7], s[6], int(s[1])))
                adr = None
    return folge

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    zz = [x for x in sys.argv[1:] if x.startswith('--zaehl=')]
    if len(a) != 3:
        print(__doc__)
        return 2
    von, bis = int(a[1], 8), int(a[2], 8)
    fo = lies(a[0])
    n = len(fo)
    dauer = [fo[i + 1][3] - fo[i][3] for i in range(n - 1)]
    ges = fo[-1][3] - fo[0][3]
    ohne = set()
    for x in sys.argv[1:]:
        if x.startswith('--ohne='):
            for teil in x.split('=', 1)[1].split(','):
                v, b = (int(t, 8) for t in teil.split('-'))
                ohne.update(range(v, b + 1))
    schl = sum(d for i, d in enumerate(dauer) if von <= fo[i][0] <= bis and fo[i][0] not in ohne)
    zadr = int(zz[0].split('=', 1)[1], 8) if zz else von
    durchl = sum(1 for i in range(n) if fo[i][0] == zadr)
    print(f'Befehle: {n}   Takte insgesamt: {ges}')
    print(f'Divisionsschleife {von:04o}-{bis:04o}: {schl} Takte in {durchl} Durchlaeufen = {schl / max(durchl, 1):.3f} Takte je Durchlauf')
    if '--arten' in sys.argv:
        s = defaultdict(lambda: [0, 0])
        for i, d in enumerate(dauer):
            if von <= fo[i][0] <= bis:
                k = (f'{fo[i][0]:04o}', fo[i][1], f'{fo[i + 1][0]:04o}')
                s[k][0] += d
                s[k][1] += 1
        for k in sorted(s):
            print(f'  {k[0]} {k[1]} -> {k[2]}: {s[k][1]}x Mittel {s[k][0] / s[k][1]:.2f}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
