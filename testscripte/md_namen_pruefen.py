#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md_namen_pruefen.py - meldet .md-Dateien, deren Dateiname im Projekt mehrfach vorkommt.

Version: 0.01-001

Regel (Festlegung des Inhabers, 07.12.2026): Jeder `.md`-Dateiname darf im Projekt nur einmal vorkommen,
auch in verschiedenen Ordnern. Grund (Befund aus den Mini-Tests, 07.12.2026): Die Beschreibung der Mini-Tests
hiess wie die `README.md` im Projektstamm; beim Liefern und Einspielen ueber Projektpfade, beim Suchen mit
`find -name` und bei Verweisen im Text laesst sich dann nicht mehr sagen, welche Datei gemeint ist.
Die Gross-/Kleinschreibung zaehlt nicht (`Readme.md` und `README.md` sind derselbe Name), denn Windows
unterscheidet sie nicht.

Aufruf (aus dem Projektstamm oder von ueberall):
    python3 testscripte/md_namen_pruefen.py [Ordner]          Vorgabe: Projektstamm (Ordner ueber testscripte/)
    python3 testscripte/md_namen_pruefen.py --selbsttest
Rueckgabecode: 0 alle Namen eindeutig, 1 mindestens ein Name doppelt, 2 Aufruf falsch.
Uebergangen werden erzeugte oder fremde Ordner: `.git`, `__pycache__`, `Test-Protokolle`, `Regressionstest`
(dort liegt der entpackte Regressionstest, der eigene Dateien mitbringt).
"""
import os
import sys
import tempfile

UEBERGEHEN = {'.git', '__pycache__', 'Test-Protokolle', 'Regressionstest'}


def doppelte(wurzel):
    """Gibt {kleingeschriebener Name: [Pfade]} fuer alle Namen, die mehrfach vorkommen."""
    gefunden = {}
    for ordner, unterordner, namen in os.walk(wurzel):
        unterordner[:] = sorted(d for d in unterordner if d not in UEBERGEHEN)
        for n in sorted(namen):
            if n.lower().endswith('.md'):
                gefunden.setdefault(n.lower(), []).append(os.path.relpath(os.path.join(ordner, n), wurzel))
    return {k: v for k, v in gefunden.items() if len(v) > 1}


def selbsttest():
    fehler = 0
    with tempfile.TemporaryDirectory() as t:
        for pfad in ('README.md', 'a/Beschreibung.md', 'b/readme.MD', 'c/x.txt', 'Regressionstest/README.md'):
            vollpfad = os.path.join(t, pfad)
            os.makedirs(os.path.dirname(vollpfad), exist_ok=True)
            open(vollpfad, 'w').close()
        d = doppelte(t)
        ist = sorted(d)
        if ist != ['readme.md'] or len(d['readme.md']) != 2:
            fehler += 1
            print('  SELBSTTEST FALSCH: erwartet nur readme.md (2 Pfade), gemeldet %s' % d)
        os.remove(os.path.join(t, 'b', 'readme.MD'))
        if doppelte(t):
            fehler += 1
            print('  SELBSTTEST FALSCH: nach dem Entfernen darf nichts mehr gemeldet werden')
    print('md_namen_pruefen: Selbsttest 2 Faelle, %d falsch' % fehler)
    return 1 if fehler else 0


def main(argv):
    pfade = []
    for a in argv:
        if a in ('-h', '--help'):
            print(__doc__)
            return 0
        if a == '--selbsttest':
            return selbsttest()
        if a.startswith('-'):
            print('md_namen_pruefen: unbekannte Option %s (-h zeigt die Hilfe)' % a, file=sys.stderr)
            return 2
        pfade.append(a)
    if len(pfade) > 1:
        print('md_namen_pruefen: hoechstens ein Ordner', file=sys.stderr)
        return 2
    wurzel = pfade[0] if pfade else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.isdir(wurzel):
        print('md_namen_pruefen: kein Ordner: %s' % wurzel, file=sys.stderr)
        return 2
    d = doppelte(wurzel)
    for name in sorted(d):
        print('md_namen_pruefen: Name %s mehrfach: %s' % (name, ', '.join(d[name])))
    n = sum(len(v) for v in d.values())
    print('md_namen_pruefen: %d Namen doppelt (%d Dateien)' % (len(d), n))
    return 1 if d else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
