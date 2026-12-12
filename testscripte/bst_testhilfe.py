#!/usr/bin/env python3
"""bst_testhilfe.py - Version 0.01-002 - gemeinsame Hilfen der Python-Gegenstuecke der BIS-Baustein-Ladetests
(Assembler/BIS-Bausteine/Bst*/bst*_ladetest.py und bst2_2_nach_b25_satztest.py; Windows-Aufruf ueber die gleichnamige .bat).
Das ist kein eigener Test, nur eine Bibliothek: Arbeitsordner, Meldungen, Assemblieren einer Kopie mit Ablagevergleich, Symbole,
Lochband-Umwandlung, Testdatei-Zeilen (zelle), Interpreterlauf und der Vergleich der Trommel mit der Assemblerliste (.dmp).
Laeuft unter Linux und Windows; die Ausgaben sind die der .sh."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pfad(*teile):
    return os.path.join(*teile)


def rest(s, n):
    return '\n'.join(s.splitlines()[-n:])


class Test:
    def __init__(self, name, arbeit_env):
        """name = Meldungsvorsatz (z. B. bst2_3_ladetest); arbeit_env = Name der Umgebungsvariablen fuer den Arbeitsordner"""
        self.name = name
        self.fehler = 0
        os.chdir(WURZEL)
        v = os.environ.get(arbeit_env, '')
        if v:
            os.makedirs(v, exist_ok=True)
            self.W = os.path.abspath(v)
            self.loeschen = False
        else:
            self.W = tempfile.mkdtemp()
            self.loeschen = True
        os.makedirs(os.path.join(self.W, 'asm'), exist_ok=True)

    def ende(self, rc):
        if self.loeschen:
            shutil.rmtree(self.W, ignore_errors=True)
        sys.stdout.flush()
        sys.exit(rc)

    def w(self, *teile):
        return os.path.join(self.W, *teile)

    def meld(self, text):
        print('%s: %s' % (self.name, text))

    def pruefe_dateien(self, dateien):
        for f in dateien:
            if not os.path.exists(f):
                print('%s: Datei fehlt: %s' % (self.name, f), file=sys.stderr)
                self.ende(3)

    def py(self, args, ausgabe=None, cwd=None):
        """Python mit -I starten; Rueckgabecode; ausgabe = Datei fuer stdout und stderr (sonst verworfen)"""
        o = open(ausgabe, 'wb') if ausgabe else subprocess.DEVNULL
        try:
            return subprocess.run([sys.executable, '-I'] + args, cwd=cwd, stdin=subprocess.DEVNULL, stdout=o,
                                  stderr=subprocess.STDOUT).returncode
        finally:
            if ausgabe:
                o.close()

    def bin(self, textdatei, bandausgabe):
        """Text in ein binaer codiertes Lochband umwandeln"""
        log = self.w('umwandlung.log')
        rc = self.py([pfad('Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'), '--LS-LESER', textdatei,
                      '--LS-STANZER', bandausgabe, '--IN-BIN'], ausgabe=log)
        if rc != 0:
            sys.stderr.write(open(log, encoding='utf-8', errors='replace').read())
            self.meld('Umwandlung von %s fehlgeschlagen' % textdatei)
            self.ende(3)

    def text_bin(self, text, textname, binname):
        """text (ohne Zeilenende) in <W>/<textname> schreiben und nach <W>/<binname> umwandeln"""
        with open(self.w(textname), 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        self.bin(self.w(textname), self.w(binname))

    def cat(self, ziel, *quellen):
        with open(ziel, 'wb') as z:
            for q in quellen:
                with open(q, 'rb') as f:
                    z.write(f.read())

    def kopie(self, von, nach):
        shutil.copyfile(von, nach)

    @staticmethod
    def zelle(adr, opnd, code, kommentar):
        return '%s: 0000%s%s # %s' % (adr, opnd, code, kommentar)

    def schreibe(self, dateiname, zeilen):
        with open(self.w(dateiname), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(zeilen) + '\n')

    def lauf(self, name, testdatei, zusatz=None):
        """Test <testdatei> auf der Arbeitstrommel ausfuehren; Rueckgabecode des Interpreters"""
        aus = self.w(name + '.ausgabe')
        rc = self.py(['c8205_interp.py', '--MODUS=TEST', '--trommel', self.w('trommel.txt'), self.w(testdatei)], ausgabe=aus)
        if rc != 0:
            self.meld('Test %s: rc %d (Ausgabe %s, Auszug):' % (name, rc, aus))
            print(rest(open(aus, encoding='utf-8', errors='replace').read(), 12))
            self.fehler = 1
        else:
            self.meld('Test %s: Test wahr (rc 0)%s' % (name, zusatz() if zusatz else ''))
        return rc

    def assembliere(self, quelle_dir, name, ablage, ablage_egal=False, ablage_hinweis=None):
        """<name>.asm aus quelle_dir in einer Kopie assemblieren (--BAUSTEIN --OHNE-ENDEKZ), .obj mit der Ablage vergleichen;
        liefert den Pfad der .obj. Bei Assemblerfehler Ende mit 1."""
        shutil.copyfile(os.path.join(quelle_dir, name + '.asm'), self.w('asm', name + '.asm'))
        binary = os.path.join('_Windows', 'c82ass.exe') if os.name == 'nt' else os.path.join('_Linux', 'c82ass')
        aus = self.w('asm', 'assembler.ausgabe')
        with open(aus, 'wb') as o:
            rc = subprocess.run([os.path.join('.', binary), '-p', self.w('asm'), '-s', name + '.asm', '-WARN=ALLE', '--BAUSTEIN',
                                 '--OHNE-ENDEKZ', '--no-color'], cwd='Assembler', stdin=subprocess.DEVNULL, stdout=o,
                                stderr=subprocess.STDOUT).returncode
        if rc != 0:
            print(rest(open(aus, encoding='utf-8', errors='replace').read(), 20))
            self.meld('Assembler rc %d' % rc)
            self.ende(1)
        obj = self.w('asm', name + '.obj')
        gleich = os.path.exists(ablage) and open(obj, 'rb').read() == open(ablage, 'rb').read()
        if gleich:
            self.meld('Assembler rc 0, %s.obj gleich der Ablage %s' % (name, ablage))
        elif ablage_egal:
            self.meld('Hinweis: %s.obj weicht von der Ablage %s ab (%s: zaehlt nicht als Fehler, z. B. fuer die Zeitmessung vor der Abnahme)'
                      % (name, ablage, ablage_egal if isinstance(ablage_egal, str) else 'Ablage egal'))
        else:
            self.meld('FEHLER: %s.obj weicht von der Ablage %s ab (oder fehlt); neu ablegen mit: cp %s %s' % (name, ablage, obj, ablage))
            self.fehler = 1
        return obj

    def symbole(self, name, pflicht):
        """Symboldatei <W>/asm/<name>.sym lesen (Zeilen Name,Adresse); fehlt eines der pflicht-Symbole: Ende mit 3"""
        d = {}
        with open(self.w('asm', name + '.sym'), encoding='utf-8', errors='replace') as f:
            for z in f:
                m = re.match(r'^(.*),([0-7]*)$', z.rstrip('\r\n'))
                if m:
                    d[m.group(1)] = m.group(2)
        for n in pflicht:
            if not d.get(n):
                self.meld('Symbol %s fehlt in %s.sym' % (n, name))
                self.ende(3)
        return d

    @staticmethod
    def sprung(hla, sym):
        """Wort 000 HLA+Einsprung (unbedingter Sprung, Inhalt der Anschluss- und Ansprungzellen)"""
        return '0000%04o000' % (int(hla, 8) + int(sym, 8))

    def minimal_trommel(self):
        """Leere Trommel <W>/trommel.txt, darauf KEP und BIS-Minimalprogramm wie am Geraet; Kopie nach trommel_minimal.txt"""
        if self.py([pfad('testscripte', 'erzeuge_leere_trommel.py'), '--aus', self.w('trommel.txt')]) != 0:
            self.ende(3)
        if os.name == 'nt':
            befehl = ['cmd', '/c', pfad('testscripte', 'bis_ueber_kep_laden.bat')]
        else:
            befehl = ['bash', pfad('testscripte', 'bis_ueber_kep_laden.sh')]
        aus = self.w('minimalprogramm.ausgabe')
        with open(aus, 'wb') as o:
            rc = subprocess.run(befehl + ['--trommel', self.w('trommel.txt')], stdin=subprocess.DEVNULL, stdout=o,
                                stderr=subprocess.STDOUT).returncode
        if rc != 0:
            print(rest(open(aus, encoding='utf-8', errors='replace').read(), 5))
            self.meld('BIS-Minimalprogramm nicht geladen')
            self.ende(3)
        self.kopie(self.w('trommel.txt'), self.w('trommel_minimal.txt'))

    def vergleich(self, dmp, vorher, nachher, hla_text, erlaubt_zusatz, bereich=0, fremdtext='ausserhalb des Bausteins geaendert',
                  endtext='', kopf='Vergleich mit der Assemblerliste'):
        """Zelle fuer Zelle der Trommel gegen die Assemblerliste; ausserhalb des Bausteins und der erlaubten Zellen darf sich gegenueber
        der Trommel <vorher> nichts geaendert haben (nur unter 07600). 0 = in Ordnung, 1 = Abweichung."""
        hla = int(hla_text, 8)

        def trommel(p):
            d = {}
            for z in open(p, encoding='utf-8'):
                a, w = z.split(':')
                d[int(a, 8)] = int(w.strip(), 8)
            return d
        t0, t1 = trommel(vorher), trommel(nachher)
        erw = {}
        for z in open(dmp, encoding='utf-8'):
            m = re.match(r'^([0-7]{4}): (\d\d) ([0-7]{4}) ([0-7]{3}) ', z)
            if m:
                k2, w = int(m.group(2)), (int(m.group(3), 8) << 9) | int(m.group(4), 8)
            else:
                m = re.match(r'^([0-7]{4}): (\d\d) ([0-7]{11})\b', z)
                if m:
                    k2, w = int(m.group(2)), int(m.group(3), 8)
                else:
                    m = re.match(r'^([0-7]{4}): 0\s', z)
                    if not m:
                        continue
                    k2, w = 0, 0
            if k2 not in (0, 1):
                continue
            if k2 == 1:
                w += hla << 9
            erw[hla + int(m.group(1), 8)] = w
        bad = [(a, w, t1[a]) for a, w in sorted(erw.items()) if t1[a] != w]
        for a, w, ist in bad:
            print('  Zelle %04o: soll %011o ist %011o' % (a, w, ist))
        erlaubt = set(erw) | set(erlaubt_zusatz)
        if bereich:
            erlaubt |= {hla + a for a in range(bereich)}
        fremd = [a for a in range(0o10000) if t0[a] != t1[a] and a not in erlaubt and a < 0o7600]
        for a in fremd:
            print('  Zelle %04o %s: %011o -> %011o' % (a, fremdtext, t0[a], t1[a]))
        print('%s: %s: %d Zellen geprueft, %d abweichend, %d fremde Aenderungen%s' % (self.name, kopf, len(erw), len(bad), len(fremd), endtext))
        return 1 if bad or fremd or not erw else 0

    def basp_hinweis(self, obj, hla, start, *zusatz):
        """Hinweis Bahnsperre: testscripte/lochstreifen_basp_pruefen (.sh oder .bat) fuer <obj> bei <hla>; liefert die Meldezeilen
        (lauf1_, lauf2_, ABWEICHUNG, in Ordnung) in einer Zeile; None, wenn das Skript fehlt. Kein Fehler, nur Hinweis."""
        if os.name == 'nt':
            skript = pfad('testscripte', 'lochstreifen_basp_pruefen.bat')
            befehl = ['cmd', '/c', skript]
        else:
            skript = pfad('testscripte', 'lochstreifen_basp_pruefen.sh')
            befehl = ['bash', skript]
        if not os.path.isfile(skript):
            return None
        r = subprocess.run(befehl + [obj, hla, start] + list(zusatz), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT)
        zeilen = [z for z in r.stdout.decode('utf-8', 'replace').splitlines() if re.search(r'lauf[12]_|ABWEICHUNG|in Ordnung', z)]
        return ' '.join(zeilen)
