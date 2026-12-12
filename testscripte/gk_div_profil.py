#!/usr/bin/env python3
"""gk_div_profil.py - Taktprofil eines gk_zeit_mess-Laufs: wohin geht die Zeit AUSSERHALB der Divisionsschleife?
Eingabe: Taktprotokoll (GRAFIK --taktprotokoll, wie testscripte/grafik_messen_gk_div.sh es erzeugt) und die .sym des Programms.
Je Befehl: Dauer = vt(Phase III dieses Befehls) bis vt(Phase III des Folgebefehls), Wartezeit eingeschlossen (wie gk_div_takte.py).
Ausgabe: Summe ausserhalb der Schleife, Summe je Symbolbereich (Name des letzten Symbols vor der Adresse), und die Befehle, die einen
Sektorfehlgriff haben (Mittel ueber 33 Takte: ein Einzelbefehl mit passendem Operanden braucht 5, mit falschem 37).
Aufruf: python3 testscripte/gk_div_profil.py <takt.tsv> <programm.sym> <schleife_von> <schleife_bis> [--divisionen=N] [--alle]
  schleife_von/bis: Adressen (oktal) des Schleifenfensters (gkm_dvw bis letzte Zelle vor gkm_dv_fin), diese Befehle zaehlen nicht mit.
  --divisionen: Zahl der Divisionen des Laufs (Standard 96, gk_zeit_mess), nur fuer die Spalte je Division.
  --alle: auch die Befehle ohne Fehlgriff auflisten.
Standardaufruf aus dem Projektstamm nach grafik_messen_gk_div.sh (Arbeitsordner /tmp/gk_div_mess):
  python3 testscripte/gk_div_profil.py /tmp/gk_div_mess/takt.tsv Assembler/Projekt_Gleitkomma/gk_zeit_mess.sym 0100 0167"""
import sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gk_div_takte import lies


def lies_sym(pfad):
    """Liefert Liste (adresse, name) aufsteigend aus der .sym (Zeilen name,adresse,...)."""
    s = []
    with open(pfad, encoding='utf-8', errors='replace') as f:
        for z in f:
            p = z.strip().split(',')
            if len(p) >= 2 and p[0] and not p[0].startswith('#'):
                try:
                    s.append((int(p[1], 8), p[0]))
                except ValueError:
                    pass
    s.sort()
    return s


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 4:
        print(__doc__)
        return 2
    divn = 96
    for x in sys.argv[1:]:
        if x.startswith('--divisionen='):
            divn = int(x.split('=', 1)[1])
    von, bis = int(a[2], 8), int(a[3], 8)
    fo = lies(a[0])
    sym = lies_sym(a[1])
    summe = defaultdict(int)
    anz = defaultdict(int)
    for i in range(len(fo) - 1):
        ad = fo[i][0]
        summe[ad] += fo[i + 1][3] - fo[i][3]
        anz[ad] += 1
    aussen = {ad: t for ad, t in summe.items() if not (von <= ad <= bis)}
    ges = sum(aussen.values())
    print(f'Takte ausserhalb der Schleife {von:04o}-{bis:04o}: {ges}  (je Division {ges / divn:.0f})')
    # Symbolbereiche
    def name_zu(ad):
        n = ''
        for sa, sn in sym:
            if sa > ad:
                break
            n = sn
        return n
    ber = defaultdict(lambda: [0, 0])
    for ad, t in aussen.items():
        b = ber[name_zu(ad)]
        b[0] += t
        b[1] += anz[ad]
    print('\nJe Symbolbereich (letztes Symbol vor der Adresse), absteigend:')
    for n, (t, c) in sorted(ber.items(), key=lambda kv: -kv[1][0])[:15]:
        print(f'  {n:16s} {t:8d} Takte  {t / divn:7.1f} je Division  {c / divn:5.1f} Befehle je Division')
    print('\nBefehle mit Sektorfehlgriff (Mittel > 33 Takte), nach Summe absteigend:')
    zeil = []
    for ad, t in aussen.items():
        m = t / anz[ad]
        if m > 33 or '--alle' in sys.argv:
            zeil.append((t, ad, anz[ad], m))
    for t, ad, c, m in sorted(zeil, reverse=True)[:60]:
        print(f'  {ad:04o} {name_zu(ad):14s} n={c:5d} Summe={t:7d} Mittel={m:6.1f}')
    fehl = sum(1 for t, ad, c, m in zeil if m > 33)
    print(f'\nBefehle mit Fehlgriff: {fehl} von {len(aussen)} Adressen ausserhalb der Schleife')
    return 0


if __name__ == '__main__':
    sys.exit(main())
