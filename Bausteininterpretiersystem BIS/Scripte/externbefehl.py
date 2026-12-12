#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""externbefehl.py - Externbefehlserfassung (BIS) von ueberall starten (Linux, macOS, Windows)

Version: 0.01-001   (Gegenstueck zu externbefehl.sh; unter Windows ruft externbefehl.bat dieses Skript auf)

Aufruf (aus jedem Verzeichnis):
  externbefehl.py [-e|-c] [<Projekt> [<Quelle>]]
  externbefehl.py [-e|-c] -p <Projekt> [-s <Quelle>]        (wie bei den Python-Skripten)

  -e, --erfassen   Fenster-Editor externbefehlserfassung.py (Vorgabe)
  -c, --pruefen, --COMPILE
                   kein Fenster: externbefehlspruefung.py prueft und schreibt .obj und .lst
  -p <Projekt>     wie <Projekt>; Schalter und Optionen duerfen in beliebiger Reihenfolge stehen
  -s <Quelle>      wie <Quelle>
  <Projekt>        Projektname (Ordner unter Externprogramme/Projekte/), Pfad zu einem Projektordner oder zu einer
                   Quelldatei darin (.ext/.obj/.lst/.soll; dann ist <Quelle> ueberfluessig)
  <Quelle>         Quellprogramm im Projektordner, Vorgabe: Name des Projekts (Endung .ext darf fehlen;
                   .obj / .lst / .soll gleichen Namens werden auf das .ext zurueckgefuehrt)

Ohne <Projekt>: steht das Terminal in einem Projektordner unter Externprogramme/Projekte/, gilt dieser.

Das Skript darf kopiert oder gelinkt werden. Den Projektordner mit Externprogramme/Scripte/ findet es der
Reihe nach: aufwaerts vom eigenen Ort, aufwaerts vom angegebenen Projektordner und vom aktuellen Verzeichnis,
ueber die Umgebungsvariable C8205_WURZEL, zuletzt unter /home/shared_folder_1/scan/fertig/neu.
Python: Umgebungsvariable PYTHON, sonst der Interpreter, der dieses Skript ausfuehrt.
Rueckgabecode: der des aufgerufenen Programms (0 ok, 16 Fehler im Quellprogramm, 2 Aufruf falsch).
"""
import os
import subprocess
import sys

PRUEF = os.path.join('Externprogramme', 'Scripte', 'externbefehlspruefung.py')
SELF = os.path.realpath(__file__)


def fehler(text):
    print(text, file=sys.stderr)


def hilfe(rc=0):
    print(__doc__.split('\n', 1)[1].strip('\n'))
    sys.exit(rc)


def gleich(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def hat_wurzel(d):
    return bool(d) and os.path.isfile(os.path.join(d, PRUEF))


def aufwaerts(d):
    """Erste Projektwurzel von d aufwaerts (d eingeschlossen), sonst None."""
    d = os.path.realpath(d)
    while True:
        if hat_wurzel(d):
            return d
        eltern = os.path.dirname(d)
        if eltern == d:
            return None
        d = eltern


def suche_wurzel(projekt):
    w = aufwaerts(os.path.dirname(SELF))
    if w:
        return w
    if projekt and os.path.isdir(projekt):
        w = aufwaerts(projekt)
        if w:
            return w
    w = aufwaerts(os.getcwd())
    if w:
        return w
    for w in (os.environ.get('C8205_WURZEL', ''), '/home/shared_folder_1/scan/fertig/neu'):
        if hat_wurzel(w):
            return w
    return None


def main(argv):
    modus = 'erfassung'
    projekt = ''
    quelle = ''
    pos = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('-e', '--erfassen'):
            modus = 'erfassung'
        elif a in ('-c', '--pruefen', '--COMPILE', '--compile'):
            modus = 'pruefung'
        elif a in ('-h', '--help'):
            hilfe(0)
        elif a in ('-p', '-s'):
            if i + 1 >= len(argv):
                fehler(f'Schalter {a} braucht ein Argument.')
                return 2
            if a == '-p':
                projekt = argv[i + 1]
            else:
                quelle = argv[i + 1]
            i += 1
        elif a == '--':
            pos.extend(argv[i + 1:])
            break
        elif a.startswith('-'):
            fehler(f'Unbekannter Schalter: {a}')
            return 2
        else:
            pos.append(a)
        i += 1
    # freie Argumente: erstes = Projekt, zweites = Quelle (soweit nicht mit -p / -s gegeben)
    for arg in pos:
        if not projekt:
            projekt = arg
        elif not quelle:
            quelle = arg
        else:
            fehler(f'Zu viele Argumente: {arg}')
            return 2

    # Pfad zu einer vorhandenen Datei statt zu einem Projektordner: Ordner und Quelle daraus ableiten
    if projekt and os.path.isfile(projekt):
        if not quelle:
            quelle = os.path.basename(projekt)
        projekt = os.path.dirname(projekt) or '.'

    wurzel = suche_wurzel(projekt)
    if not wurzel:
        fehler('Projektwurzel nicht gefunden (Externprogramme/Scripte/externbefehlspruefung.py).')
        fehler('Aus einem Ordner unter dem Projekt starten oder C8205_WURZEL setzen.')
        return 2
    scripte = os.path.join(wurzel, 'Externprogramme', 'Scripte')
    projekte = os.path.join(wurzel, 'Externprogramme', 'Projekte')

    if not projekt:
        if gleich(os.path.dirname(os.getcwd()), projekte):
            projekt = os.getcwd()
        else:
            hilfe(2)

    # Projektordner: vorhandener Pfad, sonst Name unter Projekte/, sonst neues Projekt (nur Erfassung)
    if os.path.isdir(projekt):
        projekt = os.path.realpath(projekt)
    elif os.path.isdir(os.path.join(projekte, projekt)):
        projekt = os.path.join(projekte, projekt)
    elif modus == 'pruefung':
        fehler(f'Projekt nicht gefunden: {projekt} (gesucht in {projekte})')
        return 2

    # Quelle: Vorgabe Projektname; .obj/.lst/.soll -> Name ohne Endung (.ext wird gefunden)
    if not quelle:
        quelle = os.path.basename(projekt.rstrip('/\\'))
    if quelle.endswith(('.obj', '.lst', '.soll')):
        quelle = quelle.rsplit('.', 1)[0]

    programm = os.path.join(scripte, f'externbefehls{modus}.py')
    if not os.path.isfile(programm):
        fehler(f'Programm fehlt: {programm}')
        return 2
    python = os.environ.get('PYTHON') or sys.executable or 'python3'
    return subprocess.call([python, programm, '-p', projekt, '-s', quelle])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
