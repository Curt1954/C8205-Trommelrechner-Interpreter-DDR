#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Externbefehlserfassung (BIS): Fenster-Editor mit Pruefung fuer .ext-Quellprogramme

Version: 0.01-002

Erfasst neue und aendert vorhandene Quellprogramme (.ext) der BIS-Externbefehle. Das Fenster ist dem
Lochstreifen-Eingabe-Hilfsprogramm (Hilfsprogramme/c8205_lochstreifen_eingabe.py) nachgebildet: Tkinter,
130 Zeichen breit, Bildlaufleiste, Standardposition rechts unten, bleibt offen, bis es geschlossen wird.
Die Pruefung ist die der Externbefehlspruefung (externbefehlspruefung.py); beschrieben in
Externprogramme/Dokumentation/C8205_Externbefehlserfassung_Dokumentation.md.

Aufruf (wie externbefehlspruefung.py und c82ass):
    python3 externbefehlserfassung.py -p <Projektpfad> -s <Quellprogramm>

    -p  Projektverzeichnis (zuerst relativ zum aktuellen Verzeichnis, sonst relativ zu Externprogramme/Projekte/).
        Gibt es es nicht, gilt ein Name ohne Pfadtrenner als neues Projekt unter Externprogramme/Projekte/,
        sonst als Pfad relativ zum aktuellen Verzeichnis; angelegt wird es erst beim Speichern.
    -s  Quellprogramm im Projektverzeichnis; die Endung .ext darf entfallen (.ebf wird noch gefunden).
        Gibt es die Datei nicht, wird ein neues Quellprogramm erfasst (mit Kopfzeilen als Vorlage).

Bedienung (Tasten):
    Enter     neue Zeile; am Zeilenende eines Befehls mit der naechsten Zeilennummer (oktal, 4 Stellen) davor;
              Enter auf einer Zeile, die nur eine Nummer hat, nimmt die Nummer zurueck (Ende der Befehle)
    Tab       am Ende einer Befehlszeile ohne Kommentar: zur Kommentarspalte und "; " setzen, sonst 4 Leerzeichen
    F2        automatische Zeilennummer ein/aus
    F5        sofort pruefen (sonst pruefen wenige Zehntelsekunden nach der letzten Eingabe)
    F8        zur naechsten Meldung springen (Fehler rot, Warnungen orange); Klick auf eine Meldung unten springt
              zur Zeile
    Strg+S    nur die .ext speichern (ohne Beenden)
    Strg+Z / Strg+Y   Rueckgaengig / Wiederholen
    Strg+Q oder X     beenden

Beenden (jedes Mal):
    * Wurde der Text geaendert: Rueckfrage Speichern / Verwerfen / Abbrechen. Speichern schreibt die .ext.
      Verwerfen laesst .ext und .obj unveraendert und beendet ohne weiteren Schritt.
    * Danach wird die Quelle ohne Rueckfrage geprueft. War die Pruefung erfolgreich, entsteht die .obj neu (und die
      .lst); war sie nicht erfolgreich, wird eine alte .obj geloescht und die Fehlermeldungen kommen mit Zeilennummer als
      Text auf die Konsole (Fehlerausgabe), Rueckgabecode 16. Eine neue Datei, in der nichts geaendert wurde, wird nicht
      angelegt.

Rueckgabecodes: 0 fehlerfrei (Warnungen erlaubt) · 16 Fehler im Quellprogramm · 2 Aufruf falsch oder kein Fenster moeglich.
"""

import argparse
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import externbefehlspruefung as E  # noqa: E402

VERSION = '0.01-002'

RC_OK, RC_FEHLER, RC_AUFRUF = E.RC_OK, E.RC_FEHLER, E.RC_AUFRUF

KOMMENTARSPALTE = 37          # Spalte (ab 0) des ";" in den Beispielen, wenn keine Kopfzeile "; <AC>" sie festlegt
PRUEF_VERZOEGERUNG_MS = 400   # Pruefung nach der letzten Eingabe
RE_NUR_NUMMER = re.compile(r'^[0-7]{1,4}[ \t]*$')


# --------------------------------------------------------------------------------------------------
# Logik ohne Fenster (getestet in test_externbefehlserfassung.py)
# --------------------------------------------------------------------------------------------------

def vorlage(name):
    """Kopfzeilen und erste Zeilennummer eines neuen Quellprogramms."""
    return (f'; C 8205   {name}\n'
            '; Befehlsliste\n'
            ';\n'
            ';' + ' ' * 36 + '; <AC>      Bemerkungen\n'
            ';\n'
            '0000  ')


def projekt_neu_oder_vorhanden(p):
    """Verzeichnis des Projekts (auch wenn es noch nicht besteht)."""
    vorhanden = E.projektpfad(p)
    if vorhanden is not None:
        return vorhanden
    if os.sep in p or '/' in p or (os.altsep and os.altsep in p):
        return os.path.abspath(p)
    return os.path.normpath(os.path.join(HIER, '..', 'Projekte', p))


def quelldatei(verz, s):
    """(Pfad der Quelldatei, vorhanden?) zum Argument -s: vorhandene .ext/.ebf, sonst neue .ext."""
    pfad = os.path.join(verz, s)
    if os.path.isfile(pfad):
        return pfad, True
    for endung in ('.ext', '.ebf'):
        if os.path.isfile(pfad + endung):
            return pfad + endung, True
    if s.lower().endswith(('.ext', '.ebf')):
        return pfad, False
    return pfad + '.ext', False


def kommentarspalte(text):
    """Spalte des ";" der Kopfzeile "; <AC>", sonst KOMMENTARSPALTE."""
    for zeile in text.split('\n'):
        if E.AC_MARKE in zeile:
            davor = zeile[:zeile.index(E.AC_MARKE)].rstrip()
            if davor.endswith(';'):
                return len(davor) - 1
    return KOMMENTARSPALTE


def enter_aktion(zeile, am_ende, automatisch=True):
    """Wirkung von Enter auf die Zeile (Text der Zeile, Cursor am Zeilenende?).
    Liefert ('einfuegen', Text) oder ('leeren', '\n') (nur Nummer: Zeile leeren, dann Zeilenumbruch)."""
    if not am_ende or not automatisch:
        return 'einfuegen', '\n'
    if RE_NUR_NUMMER.match(zeile):
        return 'leeren', '\n'
    m = E.RE_BEFEHLSZEILE.match(zeile)
    if m:
        neu = int(m.group(1), 8) + 1
        if neu <= E.MAX_ZEILENNUMMER:
            return 'einfuegen', f'\n{neu:04o}  '
    return 'einfuegen', '\n'


def tab_einfuegung(zeile, spalte, ksp):
    """Text, den Tab an der Spalte einfuegt: Auffuellen bis zur Kommentarspalte mit "; " (Befehlszeile ohne
    Semikolon, Cursor am Zeilenende, davor noch Platz), sonst Leerzeichen bis zum naechsten Vielfachen von 4."""
    if (spalte == len(zeile) and ';' not in zeile and E.RE_BEFEHLSZEILE.match(zeile)
            and spalte < ksp and zeile.strip(' \t')):
        return ' ' * (ksp - spalte) + '; '
    return ' ' * (4 - spalte % 4)


def pruefe_text(text):
    """Prueft den Text wie das Skript Externbefehlspruefung (gleiche Zeilenzaehlung wie dort)."""
    zeilen = text.split('\n')
    if zeilen and zeilen[-1] == '':
        zeilen.pop()
    erg = E.verarbeite(zeilen)
    # eine Zeile, die nur die (automatische) Nummer hat, ist Arbeitsstand und kein Kommentar-Verdacht: im Fenster nicht melden
    erg.meldungen = [m for m in erg.meldungen
                     if not (m.art == 'Warnung' and 1 <= m.zeile <= len(zeilen) and RE_NUR_NUMMER.match(zeilen[m.zeile - 1]))]
    if not erg.band and erg.anzahl_fehler == 0:
        erg.fehler(0, 'Quellprogramm enthaelt keinen Befehl')
    return erg


def meldungszeilen(erg):
    return [str(m) for m in erg.meldungen]


def speichere_ext(pfad, text):
    """Schreibt die .ext (UTF-8, LF, Zeilenende am Schluss); legt das Projektverzeichnis bei Bedarf an."""
    os.makedirs(os.path.dirname(os.path.abspath(pfad)), exist_ok=True)
    if text and not text.endswith('\n'):
        text += '\n'
    with open(pfad, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def abschluss(ext_pfad, verworfen):
    """Nach dem Schliessen des Fensters: Pruefung und .obj ohne Rueckfrage; Fehlermeldungen auf die Konsole."""
    if verworfen:
        print('Aenderungen verworfen; .ext und .obj unveraendert', file=sys.stderr)
        return RC_OK
    if not os.path.isfile(ext_pfad):
        print('Nichts gespeichert, keine .ext angelegt', file=sys.stderr)
        return RC_OK
    return E.main(['-p', os.path.dirname(os.path.abspath(ext_pfad)), '-s', os.path.basename(ext_pfad)])


# --------------------------------------------------------------------------------------------------
# Fenster (Gestaltung wie c8205_lochstreifen_eingabe.py)
# --------------------------------------------------------------------------------------------------

def fenster_unmoeglich():
    """Grund, warum kein Fenster geoeffnet werden kann, sonst None (wie in c8205_lochstreifen_eingabe.py)."""
    if sys.platform.startswith('linux') and not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
        return 'keine grafische Oberflaeche (DISPLAY nicht gesetzt)'
    try:
        import tkinter  # noqa: F401
    except ImportError:
        return 'tkinter fehlt (Linux: Paket python3-tk installieren)'
    return None


def frage_speichern(root, tk, name):
    """Modale Rueckfrage mit deutschen Tasten: 'speichern', 'verwerfen' oder 'abbrechen'."""
    antwort = ['abbrechen']
    dlg = tk.Toplevel(root)
    dlg.title('Externbefehlserfassung')
    dlg.transient(root)
    dlg.resizable(False, False)
    tk.Label(dlg, text=f'{name} wurde geändert.\nÄnderungen speichern?', justify='left', padx=20, pady=14).pack()
    leiste = tk.Frame(dlg)
    leiste.pack(padx=10, pady=(0, 12))

    def waehle(w):
        antwort[0] = w
        dlg.destroy()

    for text, w in (('Speichern', 'speichern'), ('Verwerfen', 'verwerfen'), ('Abbrechen', 'abbrechen')):
        b = tk.Button(leiste, text=text, width=11, command=lambda w=w: waehle(w))
        b.pack(side='left', padx=4)
        if w == 'speichern':
            b.focus_set()
    dlg.bind('<Return>', lambda ev: waehle('speichern'))
    dlg.bind('<Escape>', lambda ev: waehle('abbrechen'))
    dlg.protocol('WM_DELETE_WINDOW', lambda: waehle('abbrechen'))
    dlg.update_idletasks()
    x = root.winfo_rootx() + max(0, (root.winfo_width() - dlg.winfo_reqwidth()) // 2)
    y = root.winfo_rooty() + max(0, (root.winfo_height() - dlg.winfo_reqheight()) // 3)
    dlg.geometry(f'+{x}+{y}')
    dlg.grab_set()
    root.wait_window(dlg)
    return antwort[0]


def erfassungs_fenster(ext_pfad, anfangstext, vorhanden):
    """Zeigt den Editor, bis er geschlossen wird. Liefert True, wenn Aenderungen verworfen wurden."""
    import tkinter as tk

    name = os.path.basename(ext_pfad)
    titel = f'Externbefehlserfassung – {name}'
    root = tk.Tk()
    rahmen = tk.Frame(root)
    rahmen.pack(fill='both', expand=True)
    txt = tk.Text(rahmen, width=130, height=30, wrap='char', font='TkFixedFont', undo=True, maxundo=-1)
    bildlauf = tk.Scrollbar(rahmen, orient='vertical', command=txt.yview)
    txt.configure(yscrollcommand=bildlauf.set)
    bildlauf.pack(side='right', fill='y')
    txt.pack(side='left', fill='both', expand=True)
    txt.tag_configure('fehler', foreground='#C00000')
    txt.tag_configure('warnung', foreground='#B36B00')

    unten = tk.Frame(root)
    unten.pack(fill='x')
    meld = tk.Text(unten, width=130, height=6, wrap='none', font='TkFixedFont', state='disabled', cursor='arrow')
    meld.pack(side='top', fill='x')
    meld.tag_configure('fehler', foreground='#C00000')
    meld.tag_configure('warnung', foreground='#B36B00')
    status = tk.Label(unten, anchor='w', font='TkFixedFont')
    status.pack(side='bottom', fill='x')

    zustand = {'gespeichert': anfangstext if vorhanden else None, 'verworfen': False, 'auto': True,
               'erg': None, 'plan': None, 'meldzeilen': []}
    if vorhanden:
        txt.insert('1.0', anfangstext)
    else:
        txt.insert('1.0', anfangstext)
        txt.mark_set('insert', 'end-1c')
    txt.edit_reset()
    txt.edit_modified(False)

    def aktueller_text():
        return txt.get('1.0', 'end-1c')

    def geaendert():
        t = aktueller_text()
        if zustand['gespeichert'] is None:                      # neue Datei: unveraendert = noch die Vorlage
            return t != anfangstext
        return t.rstrip('\n') != zustand['gespeichert'].rstrip('\n')

    def titel_setzen():
        root.title(titel + (' *' if geaendert() else ''))

    def cursor_status():
        zeile, spalte = txt.index('insert').split('.')
        erg = zustand['erg']
        f = erg.anzahl_fehler if erg else 0
        w = erg.anzahl_warnungen if erg else 0
        status.config(text=f'Zeile {zeile}, Spalte {int(spalte) + 1}   ·   {f} Fehler, {w} Warnungen'
                           f'   ·   Auto-Nummer {"ein" if zustand["auto"] else "aus"} (F2)')

    def pruefen(_ev=None):
        if zustand['plan'] is not None:
            root.after_cancel(zustand['plan'])
            zustand['plan'] = None
        erg = pruefe_text(aktueller_text())
        zustand['erg'] = erg
        txt.tag_remove('fehler', '1.0', 'end')
        txt.tag_remove('warnung', '1.0', 'end')
        meld.config(state='normal')
        meld.delete('1.0', 'end')
        zeilen = []
        for m in erg.meldungen:
            tag = 'fehler' if m.art == 'Fehler' else 'warnung'
            if m.zeile >= 1:
                txt.tag_add(tag, f'{m.zeile}.0', f'{m.zeile}.end')
                zeilen.append(m.zeile)
            meld.insert('end', str(m) + '\n', (tag,))
        if not erg.meldungen:
            meld.insert('end', 'Pruefung fehlerfrei.\n')
        meld.config(state='disabled')
        zustand['meldzeilen'] = sorted(set(zeilen))
        cursor_status()
        return 'break'

    def pruefung_planen():
        if zustand['plan'] is not None:
            root.after_cancel(zustand['plan'])
        zustand['plan'] = root.after(PRUEF_VERZOEGERUNG_MS, pruefen)

    def geaendert_ereignis(_ev=None):
        if txt.edit_modified():
            txt.edit_modified(False)
            titel_setzen()
            pruefung_planen()
        cursor_status()

    def zeile_und_spalte():
        zeile = txt.get('insert linestart', 'insert lineend')
        spalte = int(txt.index('insert').split('.')[1])
        return zeile, spalte

    def enter(_ev):
        if txt.tag_ranges('sel'):
            return None
        zeile, spalte = zeile_und_spalte()
        art, einf = enter_aktion(zeile, spalte == len(zeile), zustand['auto'])
        if art == 'leeren':
            txt.delete('insert linestart', 'insert lineend')
        txt.insert('insert', einf)
        txt.see('insert')
        return 'break'

    def tab(_ev):
        zeile, spalte = zeile_und_spalte()
        txt.insert('insert', tab_einfuegung(zeile, spalte, kommentarspalte(aktueller_text())))
        return 'break'

    def auto_umschalten(_ev=None):
        zustand['auto'] = not zustand['auto']
        cursor_status()
        return 'break'

    def naechste_meldung(_ev=None):
        zeilen = zustand['meldzeilen']
        if not zeilen:
            root.bell()
            return 'break'
        aktuell = int(txt.index('insert').split('.')[0])
        ziel = next((z for z in zeilen if z > aktuell), zeilen[0])
        txt.mark_set('insert', f'{ziel}.0')
        txt.see('insert')
        cursor_status()
        return 'break'

    def meldung_klick(ev):
        zeile = meld.get(f'@{ev.x},{ev.y} linestart', f'@{ev.x},{ev.y} lineend')
        m = re.match(r'^Zeile (\d+):', zeile)
        if m and int(m.group(1)) >= 1:
            txt.mark_set('insert', f'{int(m.group(1))}.0')
            txt.see('insert')
            txt.focus_set()
            cursor_status()
        return 'break'

    def speichern(_ev=None):
        try:
            speichere_ext(ext_pfad, aktueller_text())
        except OSError as e:
            root.bell()
            root.title(f'{titel} – Speichern fehlgeschlagen: {e}')
            return False
        zustand['gespeichert'] = aktueller_text()
        titel_setzen()
        pruefen()
        return True

    def strg_s(_ev):
        speichern()
        return 'break'

    def schliessen(_ev=None):
        if geaendert():
            antwort = frage_speichern(root, tk, name)
            if antwort == 'abbrechen':
                return 'break'
            if antwort == 'speichern':
                if not speichern():
                    return 'break'
            else:
                zustand['verworfen'] = True
        root.destroy()
        return 'break'

    txt.bind('<Return>', enter)
    txt.bind('<KP_Enter>', enter)
    txt.bind('<Tab>', tab)
    txt.bind('<<Modified>>', geaendert_ereignis)
    txt.bind('<KeyRelease>', lambda ev: cursor_status())
    txt.bind('<ButtonRelease-1>', lambda ev: cursor_status())
    txt.bind('<Control-y>', lambda ev: (txt.edit_redo(), 'break')[1])
    txt.bind('<Control-Z>', lambda ev: (txt.edit_redo(), 'break')[1])
    for taste, fkt in (('<F2>', auto_umschalten), ('<F5>', pruefen), ('<F8>', naechste_meldung),
                       ('<Control-s>', strg_s), ('<Control-q>', schliessen)):
        txt.bind(taste, fkt)
    meld.bind('<ButtonRelease-1>', meldung_klick)
    root.protocol('WM_DELETE_WINDOW', schliessen)
    txt.focus_set()

    root.resizable(False, False)
    pruefen()
    titel_setzen()
    root.update_idletasks()
    b, h = root.winfo_reqwidth(), root.winfo_reqheight()
    x = max(0, root.winfo_screenwidth() - b - 10)
    y = max(0, root.winfo_screenheight() - h - 70)   # Rand fuer Taskleiste/Dock
    root.geometry(f'+{x}+{y}')
    root.lift()
    root.attributes('-topmost', True)                # kurz nach vorn, damit das Fenster sichtbar ist
    root.after(300, lambda: root.attributes('-topmost', False))
    root.mainloop()                                  # bleibt offen, bis es beendet wird
    return zustand['verworfen']


def main(argv=None):
    for strom in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(strom, 'reconfigure'):
            strom.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(
        prog='externbefehlserfassung.py', allow_abbrev=False,
        description='Erfasst und aendert BIS-Externbefehle (.ext) in einem Fenster; beim Beenden Pruefung und .obj.')
    ap.add_argument('-p', dest='projekt', required=True, metavar='Projektpfad',
                    help='Projektverzeichnis (relativ zum aktuellen Verzeichnis oder zu Externprogramme/Projekte/; neu: wird beim Speichern angelegt)')
    ap.add_argument('-s', dest='quelle', required=True, metavar='Quellprogramm',
                    help='Quellprogramm im Projektverzeichnis (Endung .ext darf entfallen; fehlt es, wird es neu erfasst)')
    ap.add_argument('--version', action='version', version='Externbefehlserfassung ' + VERSION)
    args = ap.parse_args(argv)

    verz = projekt_neu_oder_vorhanden(args.projekt)
    ext_pfad, vorhanden = quelldatei(verz, args.quelle)
    if vorhanden:
        try:
            with open(ext_pfad, encoding='utf-8') as f:
                anfang = f.read().replace('\r\n', '\n').replace('\r', '\n')
        except (OSError, UnicodeDecodeError) as e:
            print(f'Fehler: Quellprogramm nicht lesbar: {e}', file=sys.stderr)
            return RC_AUFRUF
    else:
        anfang = vorlage(os.path.splitext(os.path.basename(ext_pfad))[0])

    grund = fenster_unmoeglich()
    if grund:
        print(f'Fehler: kein Fenster moeglich: {grund}. Zum Pruefen ohne Fenster: externbefehlspruefung.py -p ... -s ...',
              file=sys.stderr)
        return RC_AUFRUF
    verworfen = erfassungs_fenster(ext_pfad, anfang, vorhanden)
    return abschluss(ext_pfad, verworfen)


if __name__ == '__main__':
    sys.exit(main())
