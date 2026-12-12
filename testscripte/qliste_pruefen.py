#!/usr/bin/env python3
"""qliste_pruefen.py - Version 0.01-001 - Selbstpruefung der Quellliste (--QLISTE): Speicherbild des Originals gegen das der .qlst.
Python-Gegenstueck zu qliste_pruefen.sh (gleiche Ausgaben und Rueckgabecodes); die .bat ruft dieses Programm auf (wie externbefehl.bat die .py).
Aufruf: python3 testscripte/qliste_pruefen.py [--binary PFAD] [-v] <ordner_mit_asm> <name>   (Ordner relativ zu Assembler/ oder absolut; ohne .asm)
   oder: python3 testscripte/qliste_pruefen.py [--binary PFAD] [-v] --alle                    (alle .asm unter Assembler/ ausser Regressionstest/, meldet nur Abweichungen)
  --binary PFAD  anderes Binary als Assembler/_Linux/c82ass (unter Windows Assembler/_Windows/c82ass.exe) pruefen
  -v             bei --alle auch die Programme nennen, die schon im Original abbrechen
Ablauf: Original mit --QLISTE assemblieren, die .qlst mit --no-opt assemblieren und je Adresse den Wert aus beiden .test vergleichen
(Zeilen "AAAA: 11 Oktalziffern"). Gearbeitet wird in einem temporaeren Verzeichnis; im Projekt entstehen keine Dateien.
Ein Programm, das schon ohne --QLISTE mit Rueckgabecode 16 abbricht, gilt nicht als Abweichung (bei --alle nur gezaehlt).
Rueckgabe: 0 = alle gleich, 1 = Abweichung oder Abbruch der .qlst, 3 = Aufruf/Umgebung falsch.
"""
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile

AUSSCHLUSS_ENDUNGEN = ('.obj', '.mqo', '.sym', '.dmp', '.test', '.log', '.qlst', '.kep', '.rc')


def speicherbild(testdatei):
    erg = []
    with open(testdatei, 'rb') as f:
        for roh in f.read().decode('utf-8', errors='replace').splitlines():
            if roh.startswith('Tastenfolge:'):
                break
            m = re.match(r'^([0-7]{4}): ([0-7]{11})', roh)
            if m:
                erg.append(m.group(1) + ' ' + m.group(2))
    return sorted(erg)


class Pruefer:
    def __init__(self, wurzel, binary, tmp):
        self.wurzel, self.bin, self.tmp = wurzel, binary, tmp
        self.ruhig = False   # bei --alle ohne -v: Abbruch schon im Original nicht ausgeben

    def lauf(self, args, ausgabe):
        with open(ausgabe, 'wb') as o:
            return subprocess.run([self.bin] + args, cwd=self.tmp, stdin=subprocess.DEVNULL, stdout=o,
                                  stderr=subprocess.STDOUT).returncode

    def eins(self, ord_, name):
        """0 = gleich, 1 = Abweichung oder Abbruch der .qlst, 2 = bricht schon ohne --QLISTE mit Rueckgabecode 16 ab"""
        asm = os.path.join(self.wurzel, 'Assembler')
        ord_ = os.path.normpath(ord_)
        if ord_ == os.path.normpath(asm):
            rel = '.'
        elif ord_.startswith(os.path.normpath(asm) + os.sep):
            rel = os.path.relpath(ord_, asm).replace(os.sep, '/')
        else:
            rel = 'extern'
        w = os.path.join(self.tmp, 'w', rel)
        os.makedirs(w, exist_ok=True)
        for f in os.listdir(ord_):
            p = os.path.join(ord_, f)
            if os.path.isfile(p) and not f.endswith(AUSSCHLUSS_ENDUNGEN):
                shutil.copy(p, w)
        rc = self.lauf(['-p', 'w/' + rel, '-s', name + '.asm', '--QLISTE', '--no-color'], os.path.join(self.tmp, 'o1.txt'))
        if rc != 0:
            if rc == 16:
                rc2 = self.lauf(['-p', 'w/' + rel, '-s', name + '.asm', '--no-color'], os.devnull)
                if rc2 == 16:
                    if not self.ruhig:
                        print('ABBRUCH(Original, auch ohne --QLISTE) %s/%s' % (rel, name))
                    return 2
                print('ABBRUCH nur mit --QLISTE %s/%s' % (rel, name))
                return 1
            print('ABBRUCH(Original mit --QLISTE, Rueckgabecode %d) %s/%s' % (rc, rel, name))
            return 1
        qlst = os.path.join(w, name + '.qlst')
        if not os.path.isfile(qlst):
            print('KEINE .qlst %s/%s' % (rel, name))
            return 1
        tmp = tempfile.mkdtemp(dir=self.tmp)
        shutil.copy(qlst, os.path.join(tmp, 'q.asm'))
        s1 = speicherbild(os.path.join(w, name + '.test'))
        o2 = os.path.join(tmp, 'o2.txt')
        if self.lauf(['-p', tmp, '-s', 'q.asm', '--no-opt', '--no-color'], o2) != 0:
            print('ABBRUCH(qlst) %s/%s' % (rel, name))
            with open(o2, 'rb') as f:
                z = f.read().decode('utf-8', errors='replace').splitlines()
            if len(z) >= 3:
                print(z[2])
            return 1
        s2 = speicherbild(os.path.join(tmp, 'q.test'))
        if s1 == s2:
            return 0
        n = sum(1 for z in difflib.ndiff(s1, s2) if z[:2] in ('- ', '+ '))
        print('ABWEICHUNG %s/%s (%d Zeilen)' % (rel, name, n))
        return 1


def main(a):
    wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    binary = os.path.join(wurzel, 'Assembler', '_Windows', 'c82ass.exe') if os.name == 'nt' \
        else os.path.join(wurzel, 'Assembler', '_Linux', 'c82ass')
    verbose = False
    args = []
    i = 0
    while i < len(a):
        if a[i] == '--binary':
            i += 1
            if i >= len(a):
                print('qliste_pruefen: --binary erwartet einen Pfad')
                return 3
            d = os.path.dirname(os.path.abspath(a[i]))
            if not os.path.isdir(d):
                print('qliste_pruefen: Verzeichnis von %s fehlt' % a[i])
                return 3
            binary = os.path.join(d, os.path.basename(a[i]))
        elif a[i] == '-v':
            verbose = True
        else:
            args.append(a[i])
        i += 1
    if not os.path.isfile(binary):
        print('qliste_pruefen: %s fehlt' % binary)
        return 3
    tmp = tempfile.mkdtemp()
    try:
        asm = os.path.join(wurzel, 'Assembler')
        for kand in ('c82ass.makros', 'c82ass.opsym'):
            for ort in (asm, os.path.join(asm, 'Sourcecode')):
                p = os.path.join(ort, kand)
                if os.path.isfile(p):
                    shutil.copy(p, tmp)
                    break
        # projektspezifische Makro-, Include- und Namensdateien mit gleichem Pfad in den Arbeitsbaum
        for ort, _ds, fs in os.walk(asm):
            relort = os.path.relpath(ort, asm).replace(os.sep, '/')
            if relort.split('/')[0] in ('Regressionstest', 'Sourcecode'):
                continue
            for f in fs:
                if f.endswith(('.macro', '.inc', '.opsym')):
                    ziel = os.path.join(tmp, 'w', '' if relort == '.' else relort)
                    os.makedirs(ziel, exist_ok=True)
                    shutil.copy(os.path.join(ort, f), ziel)
        pr = Pruefer(wurzel, binary, tmp)
        if args and args[0] == '--alle':
            n = bad = orig = 0
            pr.ruhig = not verbose
            alle = []
            for ort, _ds, fs in os.walk(asm):
                if 'Regressionstest' in ort.replace(os.sep, '/').split('/'):
                    continue
                alle += [os.path.join(ort, f) for f in fs if f.endswith('.asm')]
            for p in sorted(alle):
                n += 1
                r = pr.eins(os.path.dirname(p), os.path.basename(p)[:-4])
                if r == 0:
                    pass
                elif r == 2:
                    orig += 1
                else:
                    bad += 1
            print('qliste_pruefen: %d Programme, %d mit Abweichung oder Abbruch der .qlst, %d mit Abbruch schon im Original (nicht gezaehlt)' % (n, bad, orig))
            return 0 if bad == 0 else 1
        if len(args) < 2:
            print('Aufruf: qliste_pruefen [--binary PFAD] [-v] <ordner> <name> | --alle')
            return 3
        ord_ = args[0] if os.path.isabs(args[0]) else os.path.join(asm, args[0])
        if not os.path.isdir(ord_):
            print('qliste_pruefen: Ordner %s fehlt' % args[0])
            return 3
        if not os.path.isfile(os.path.join(ord_, args[1] + '.asm')):
            print('qliste_pruefen: %s fehlt' % os.path.join(ord_, args[1] + '.asm'))
            return 3
        r = pr.eins(ord_, args[1])
        if r == 0:
            print('qliste_pruefen: %s gleich' % args[1])
        return r
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
