#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests der Externbefehlserfassung (Version 0.01-002).

Aufruf: python3 Externprogramme/Scripte/test_externbefehlserfassung.py   (Rueckgabecode 0 = alle wahr)

Prueft die Logik ohne Fenster (Zeilennummer bei Enter, Tab, Vorlage, Pfade, Pruefung) und den Ablauf des Fensters
mit einer Attrappe fuer tkinter (Tippen, Enter, Rueckfrage beim Beenden, Speichern, .obj, Fehlermeldungen auf der
Konsole). Das echte Fenster (Aussehen, Tastenbelegung am Bildschirm) prueft der Inhaber: in der Cloud-Sitzung gibt es
kein tkinter.
"""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import types
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import externbefehlserfassung as X  # noqa: E402


# --------------------------------------------------------------------------------------------------
# Attrappe fuer tkinter (nur, was das Fenster benutzt)
# --------------------------------------------------------------------------------------------------

class Dummy:
    def __init__(self, *a, **k):
        self.bindings, self.proto, self.geplant = {}, {}, []
        self.zerstoert = False

    def __getattr__(self, n):
        if n.startswith('__'):
            raise AttributeError(n)
        if n.startswith('winfo_'):
            return lambda *a: 100
        return lambda *a, **k: None

    def bind(self, seq, fn, *a):
        self.bindings[seq] = fn

    def protocol(self, name, fn):
        self.proto[name] = fn

    def after(self, ms, fn):
        self.geplant.append(fn)
        return len(self.geplant)

    def after_cancel(self, i):
        pass


class Text(Dummy):
    instanzen = []

    def __init__(self, *a, **k):
        super().__init__()
        self.c, self.ins, self.mod, self.tags = '', 0, False, []
        Text.instanzen.append(self)

    def _off(self, idx):
        m = re.match(r'^(insert|end(?:-1c)?|\d+\.(?:\d+|end))(?: (linestart|lineend))?$', idx.strip())
        base, mod = m.groups()
        if base == 'insert':
            o = self.ins
        elif base.startswith('end'):
            o = len(self.c)
        else:
            zeile, spalte = base.split('.')
            starts = [0] + [i + 1 for i, ch in enumerate(self.c) if ch == '\n']
            ls = starts[int(zeile) - 1] if int(zeile) - 1 < len(starts) else len(self.c)
            le = self.c.find('\n', ls)
            le = len(self.c) if le < 0 else le
            o = le if spalte == 'end' else min(ls + int(spalte), le)
        if mod == 'linestart':
            o = self.c.rfind('\n', 0, o) + 1
        elif mod == 'lineend':
            le = self.c.find('\n', o)
            o = len(self.c) if le < 0 else le
        return o

    def insert(self, idx, text, tags=()):
        o = self._off(idx)
        self.c = self.c[:o] + text + self.c[o:]
        if o <= self.ins:
            self.ins += len(text)

    def delete(self, a, b=None):
        o1 = self._off(a)
        o2 = self._off(b) if b else o1 + 1
        self.c = self.c[:o1] + self.c[o2:]
        if self.ins > o2:
            self.ins -= o2 - o1
        elif self.ins > o1:
            self.ins = o1

    def get(self, a, b=None):
        o1 = self._off(a)
        return self.c[o1:self._off(b) if b else o1 + 1]

    def index(self, idx):
        o = self._off(idx)
        return f'{self.c.count(chr(10), 0, o) + 1}.{o - (self.c.rfind(chr(10), 0, o) + 1)}'

    def mark_set(self, name, idx):
        self.ins = self._off(idx)

    def tag_ranges(self, tag):
        return ()

    def tag_add(self, tag, a, b):
        self.tags.append((tag, a, b))

    def tag_remove(self, tag, a, b):
        self.tags = [t for t in self.tags if t[0] != tag]

    def edit_modified(self, flag=None):
        if flag is None:
            return self.mod
        self.mod = flag


class Tk(Dummy):
    skript = None
    letzte = None

    def __init__(self):
        super().__init__()
        Tk.letzte = self

    def destroy(self):
        self.zerstoert = True

    def mainloop(self):
        Tk.skript(self)


def attrappe():
    m = types.ModuleType('tkinter')
    for n in ('Frame', 'Scrollbar', 'Label', 'Toplevel', 'Button'):
        setattr(m, n, Dummy)
    m.Text, m.Tk = Text, Tk
    return m


EV = types.SimpleNamespace(x=0, y=0)


class Tmp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.alt = sys.modules.get('tkinter')
        sys.modules['tkinter'] = attrappe()
        Text.instanzen = []
        self.frage_alt = X.frage_speichern

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)
        X.frage_speichern = self.frage_alt
        if self.alt is None:
            sys.modules.pop('tkinter', None)
        else:
            sys.modules['tkinter'] = self.alt

    def schreibe(self, name, text):
        with open(os.path.join(self.d, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)

    def lies(self, name):
        with open(os.path.join(self.d, name), encoding='utf-8') as f:
            return f.read()

    def lauf(self, skript, antworten=(), quelle='a', fenster_ok=True):
        """Fuehrt main() mit der Attrappe aus; skript(root, txt, meld) steht fuer die Bedienung."""
        antworten = list(antworten)
        X.frage_speichern = lambda root, tk, name: antworten.pop(0)
        Tk.skript = lambda root: skript(root, Text.instanzen[0], Text.instanzen[1])
        fe = X.fenster_unmoeglich
        X.fenster_unmoeglich = lambda: None
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = X.main(['-p', self.d, '-s', quelle])
        finally:
            X.fenster_unmoeglich = fe
        return rc, err.getvalue()


def tippe(txt, text):
    for ch in text:
        if ch == '\n':
            txt.bindings['<Return>'](EV)
        elif ch == '\t':
            txt.bindings['<Tab>'](EV)
        else:
            txt.insert('insert', ch)
    txt.mod = True
    txt.bindings['<<Modified>>'](EV)


def schliesse(root):
    root.proto['WM_DELETE_WINDOW']()


# --------------------------------------------------------------------------------------------------

class Logik(unittest.TestCase):
    def test_vorlage_ist_fehlerfrei_bis_auf_leer(self):
        erg = X.pruefe_text(X.vorlage('x'))
        self.assertEqual([str(m) for m in erg.meldungen], ['Zeile 0: Fehler: Quellprogramm enthaelt keinen Befehl'])
        self.assertTrue(X.vorlage('x').endswith('\n0000  '))
        self.assertEqual(X.kommentarspalte(X.vorlage('x')), 37)

    def test_kommentarspalte_aus_kopfzeile(self):
        self.assertEqual(X.kommentarspalte('; a\n;      ; <AC>  Bem\n'), 7)
        self.assertEqual(X.kommentarspalte('nichts\n'), 37)

    def test_enter(self):
        self.assertEqual(X.enter_aktion('0007  02 0 211.', True), ('einfuegen', '\n0010  '))
        self.assertEqual(X.enter_aktion('0000  02 0 211.  ; a', True), ('einfuegen', '\n0001  '))
        self.assertEqual(X.enter_aktion('0007  02 0 211.', False), ('einfuegen', '\n'))
        self.assertEqual(X.enter_aktion('0007  02 0 211.', True, automatisch=False), ('einfuegen', '\n'))
        self.assertEqual(X.enter_aktion('0002  ', True), ('leeren', '\n'))
        self.assertEqual(X.enter_aktion('; Kommentar', True), ('einfuegen', '\n'))
        self.assertEqual(X.enter_aktion('', True), ('einfuegen', '\n'))
        self.assertEqual(X.enter_aktion('7777  +71.', True), ('einfuegen', '\n'))      # ueber 7777 keine Nummer

    def test_tab(self):
        z = '0000  02 0 211.'
        self.assertEqual(X.tab_einfuegung(z, len(z), 37), ' ' * 22 + '; ')
        self.assertEqual(X.tab_einfuegung(z + '  ; a', 20, 37), ' ' * 4)
        self.assertEqual(X.tab_einfuegung(z, 5, 37), ' ' * 3)                          # Cursor mitten in der Zeile
        self.assertEqual(X.tab_einfuegung('; Kommentar', 11, 37), ' ' * 1)
        self.assertEqual(X.tab_einfuegung('0000  ', 6, 37), ' ' * 2)                   # noch kein Befehl

    def test_tab_ergebnis_wird_gelesen(self):
        z = '0000  02 0 211.'
        zeile = z + X.tab_einfuegung(z, len(z), 37) + 'a'
        self.assertEqual(zeile.index(';'), 37)
        self.assertEqual(X.pruefe_text(zeile + '\n').meldungen, [])

    def test_pfade(self):
        self.assertTrue(X.projekt_neu_oder_vorhanden('gibtsnicht42').endswith(os.path.join('Projekte', 'gibtsnicht42')))
        d = tempfile.mkdtemp()
        try:
            neu = os.path.join(d, 'x', 'y')
            self.assertEqual(X.projekt_neu_oder_vorhanden(neu), os.path.abspath(neu))
            self.assertEqual(X.quelldatei(d, 'a'), (os.path.join(d, 'a.ext'), False))
            self.assertEqual(X.quelldatei(d, 'a.ext'), (os.path.join(d, 'a.ext'), False))
            open(os.path.join(d, 'b.ebf'), 'w', encoding='utf-8').close()
            self.assertEqual(X.quelldatei(d, 'b'), (os.path.join(d, 'b.ebf'), True))
            open(os.path.join(d, 'c.ext'), 'w', encoding='utf-8').close()
            self.assertEqual(X.quelldatei(d, 'c'), (os.path.join(d, 'c.ext'), True))
            self.assertEqual(X.quelldatei(d, 'c.ext'), (os.path.join(d, 'c.ext'), True))
        finally:
            shutil.rmtree(d)

    def test_speichern_legt_ordner_an_und_setzt_lf(self):
        d = tempfile.mkdtemp()
        try:
            p = os.path.join(d, 'neu', 'a.ext')
            X.speichere_ext(p, '0000 +71.')
            with open(p, 'rb') as f:
                self.assertEqual(f.read(), b'0000 +71.\n')
        finally:
            shutil.rmtree(d)

    def test_kein_fenster_rc2(self):
        fe = X.fenster_unmoeglich
        X.fenster_unmoeglich = lambda: 'Test'
        try:
            with contextlib.redirect_stderr(io.StringIO()) as err:
                rc = X.main(['-p', tempfile.gettempdir(), '-s', 'a'])
        finally:
            X.fenster_unmoeglich = fe
        self.assertEqual(rc, 2)
        self.assertIn('kein Fenster', err.getvalue())


class Ablauf(Tmp):
    def test_neu_erfassen_speichern_obj(self):
        def skript(root, txt, meld):
            self.assertTrue(txt.c.endswith('\n0000  '))
            tippe(txt, '02 0 211.\n')
            self.assertTrue(txt.c.endswith('0000  02 0 211.\n0001  '))
            tippe(txt, '00 7776 240.\n')
            tippe(txt, '\n')                          # nur Nummer: Nummer zurueck
            self.assertTrue(txt.c.endswith('240.\n\n'), repr(txt.c[-12:]))
            tippe(txt, '0002  00 1111 021.')
            txt.bindings['<F5>'](EV)
            self.assertEqual(txt.tags, [])             # keine Fehlermarken
            schliesse(root)
            self.assertTrue(root.zerstoert)
        rc, err = self.lauf(skript, ['speichern'])
        self.assertEqual(rc, 0, err)
        ext = self.lies('a.ext')
        self.assertTrue(ext.endswith('0002  00 1111 021.\n'))
        self.assertTrue(ext.startswith('; C 8205   a\n'))
        lst = self.lies('a.lst')
        self.assertIn('Band: 020000211.007776240.001111021./', lst)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.obj')))
        self.assertEqual(self.lies('a.obj').count('\n'), len('020000211.007776240.001111021./'))

    def test_fehler_meldungen_mit_zeilennummer_auf_konsole(self):
        def skript(root, txt, meld):
            tippe(txt, '02 0 211.\n+99.')             # Zeile 7: ungueltiger Externbefehl
            txt.bindings['<F5>'](EV)
            self.assertIn('fehler', [t[0] for t in txt.tags])
            self.assertIn(('fehler', '7.0', '7.end'), txt.tags)
            schliesse(root)
        rc, err = self.lauf(skript, ['speichern'])
        self.assertEqual(rc, 16)
        self.assertRegex(err, r'a\.ext: Zeile 7: Fehler: ')
        self.assertFalse(os.path.exists(os.path.join(self.d, 'a.obj')))
        self.assertIn('+99.', self.lies('a.ext'))      # gespeichert wurde trotzdem

    def test_fehler_loescht_alte_obj(self):
        self.schreibe('a.ext', '0000  +71.\n')
        self.schreibe('a.obj', 'alt\n')
        def skript(root, txt, meld):
            tippe(txt, '0001  +99.')
            schliesse(root)
        rc, err = self.lauf(skript, ['speichern'])
        self.assertEqual(rc, 16)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'a.obj')))

    def test_aendern_unveraendert_erzeugt_obj_neu_ohne_rueckfrage(self):
        self.schreibe('a.ext', '0000  +71.\n')
        self.schreibe('a.obj', 'alt\n')
        rc, err = self.lauf(lambda root, txt, meld: schliesse(root), [])    # keine Antwort bereit: es darf nicht gefragt werden
        self.assertEqual(rc, 0, err)
        self.assertNotEqual(self.lies('a.obj'), 'alt\n')
        self.assertEqual(self.lies('a.ext'), '0000  +71.\n')

    def test_aendern_speichern(self):
        self.schreibe('a.ext', '0000  +71.\n')
        def skript(root, txt, meld):
            self.assertEqual(txt.c, '0000  +71.\n')
            tippe(txt, '0001  +72.')
            schliesse(root)
        rc, err = self.lauf(skript, ['speichern'])
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.lies('a.ext'), '0000  +71.\n0001  +72.\n')
        self.assertIn('Band: +71.+72./', self.lies('a.lst'))

    def test_verwerfen_laesst_alles(self):
        self.schreibe('a.ext', '0000  +71.\n')
        self.schreibe('a.obj', 'alt\n')
        def skript(root, txt, meld):
            tippe(txt, '0001  +72.')
            schliesse(root)
        rc, err = self.lauf(skript, ['verwerfen'])
        self.assertEqual(rc, 0)
        self.assertEqual(self.lies('a.ext'), '0000  +71.\n')
        self.assertEqual(self.lies('a.obj'), 'alt\n')

    def test_abbrechen_bleibt_offen(self):
        self.schreibe('a.ext', '0000  +71.\n')
        def skript(root, txt, meld):
            tippe(txt, '\n+72.')
            schliesse(root)
            self.assertFalse(root.zerstoert)            # Abbrechen: Fenster bleibt
            schliesse(root)
            self.assertTrue(root.zerstoert)
        rc, err = self.lauf(skript, ['abbrechen', 'speichern'])
        self.assertEqual(rc, 0, err)
        self.assertIn('+72.', self.lies('a.ext'))

    def test_neue_datei_unveraendert_wird_nicht_angelegt(self):
        rc, err = self.lauf(lambda root, txt, meld: schliesse(root), [])
        self.assertEqual(rc, 0)
        self.assertFalse(os.path.exists(os.path.join(self.d, 'a.ext')))
        self.assertIn('Nichts gespeichert', err)

    def test_strg_s_speichert_ohne_beenden(self):
        def skript(root, txt, meld):
            tippe(txt, '02 0 211.')
            txt.bindings['<Control-s>'](EV)
            self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.ext')))
            self.assertFalse(root.zerstoert)
            schliesse(root)                              # nach Strg+S unveraendert: keine Rueckfrage
            self.assertTrue(root.zerstoert)
        rc, err = self.lauf(skript, [])
        self.assertEqual(rc, 0, err)
        self.assertTrue(os.path.isfile(os.path.join(self.d, 'a.obj')))

    def test_f2_schaltet_nummer_aus_und_tab(self):
        def skript(root, txt, meld):
            txt.bindings['<F2>'](EV)
            tippe(txt, '02 0 211.\n')
            self.assertTrue(txt.c.endswith('0000  02 0 211.\n'))
            tippe(txt, '0001  +71.\t')                  # Tab am Zeilenende: Kommentarspalte
            letzte = txt.c.split('\n')[-1]
            self.assertEqual(letzte.index(';'), 37)
            schliesse(root)
        rc, err = self.lauf(skript, ['verwerfen'])
        self.assertEqual(rc, 0)


if __name__ == '__main__':
    unittest.main(verbosity=1)
