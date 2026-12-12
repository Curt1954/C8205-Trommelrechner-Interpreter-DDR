#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bis_lesegeschwindigkeit.py - misst, mit wie vielen Zeichen/s das BIS-Minimalprogramm einen Lochstreifen liest.
Version: BL-004

Ausgabe auf stdout: NUR die Zahl (Zeichen je Sekunde Rechnerzeit, eine Nachkommastelle). Meldungen und Fehler gehen nach stderr.

Aufruf (aus dem Projektstamm oder von ueberall):
    python3 testscripte/bis_lesegeschwindigkeit.py BAND
    python3 testscripte/bis_lesegeschwindigkeit.py BAND --trommelzeit schnell     (gleiche Zahl, nur schneller gerechnet)
    python3 testscripte/bis_lesegeschwindigkeit.py BAND --info                     (Einzelheiten nach stderr)
    python3 testscripte/bis_lesegeschwindigkeit.py BAND --trommel Trommel/trommel.txt   (installierte Trommel, Tasten H G K1 R, Start bei Zelle 0)

Mit --trommel DATEI wird NICHT die Messtrommel benutzt, sondern DATEI (als Kopie, unveraendert): das dort installierte Minimalprogramm
liest das Band, gestartet mit H G R (BZ = 0). Das Band wird ungekuerzt eingelegt (kein '/' angehaengt oder abgeschnitten); gezaehlt werden
alle Eingabebefehle (OR 010 bis 017 und 110 bis 117) vom ersten bis zum letzten, Zeichen = Zahl - 1. Liest das Programm weniger Zeichen als das Band hat,
steht eine Warnung auf stderr (Rechner steht dann im Eingabe-Halt oder hat gestoppt).

BAND ist ein Lochstreifen als Textdatei (eine Zeile je Lochzeile, 8 Ziffern 0/1), aufgebaut wie die Baender des Minimalprogramms:
Woerter mit Kennzeichen (z. B. K1 K2 Ziffern Punkt), am Ende '/'. Fehlt das '/', haengt das Skript an einer TEMPORAEREN Kopie eines an.
Die Originaldatei wird nie veraendert oder verschoben.

Verfahren:
  1. Eine Nulltrommel wird in einem temporaeren Ordner angelegt; das Minimalprogramm kommt aus der .test (c8205_interp.py --LOADONLY).
     Die Standardtrommel Trommel/trommel.txt bleibt unberuehrt.
  2. In der Messkopie der Trommel ruft das Testhauptprogramm haupt (Zelle 2000) kz_eingabe auf (Eingabe eines Programmstueckes mit Kennzeichen);
     Zelle 0000 := Sprung nach 2000, und der Befehl hinter kz_eingabe (2025) wird durch den Stopp aus Zelle 2047 ersetzt.
  3. GRAFIK laeuft ohne Fenster und ohne Ton mit --trommelzeit echt (Vorgabe), Leser 1 = Band, mit Taktprotokoll.
  4. Aus dem Protokoll: Zeit vom ersten bis zum letzten Eingabebefehl (OR 010 bis 017 und 110 bis 117) in Wortzeiten zu 104 us; die Zeit im Eingabe-Halt
     (Warten auf den Leser) steht in der virtuellen Zeit still und zaehlt nicht mit. Zeichen = Zahl der Eingabebefehle - 1 (das letzte Zeichen ist
     nur der Abschluss; sein Verarbeiten liegt nicht mehr im Zeitraum).
  Ergebnis = Zeichen / Zeit. Das ist die Geschwindigkeit des PROGRAMMS; der Leser (303: 130 Zeichen/s, FS751: 750 Zeichen/s) ist nicht eingerechnet,
  sie ist die Obergrenze des Lesers und steht daneben (BIS-Dokumentation, Tabelle 13).

Hinweise:
  - GRAFIK beendet den Lauf selbst, wenn der Rechner 15 s lang keine Befehlsgrenze mehr durchlaufen hat: Nach dem Stopp kommen also rund 15 s dazu.
  - Mit --trommelzeit echt dauert ein Lauf so lange wie die gemessene Rechnerzeit (bei 62 Zeichen/s: 395 Zeichen etwa 6 s) plus die 15 s.
  - Die Startlage der Trommel ist beliebig wie am echten Geraet (Streuung beim ersten Zugriff bis 31 Wortzeiten = 3,2 ms); bei einem Band mit
    einigen hundert Zeichen ist der Einfluss auf die Zahl unter 0,2 %.
Leitadresse (BL-004): Beginnt das Band nicht mit einem Leitadressen-Wort (K1 = 2, z. B. 212000.), stellt das Skript in der TEMPORAEREN Kopie
`212000.` voran (HLA := 2000 und RA := 0, Anhang B). Ohne dieses Wort speichert das Minimalprogramm die Woerter dort, wo HLA und RA der Trommel
stehen (Reste des letzten Laufs); bei HLA = RA = 0 ueberschreibt das Band die Zelle 0000, das KEP und das Minimalprogramm selbst, der Rechner
laeuft in Bandcode und haelt nie (Messung haengt bis zur Zeitgrenze). Der Vorspann zaehlt nicht mit: gezaehlt wird ab dem ersten Wort des Bandes.
Rueckgabecodes: 0 in Ordnung, 2 Aufruf oder Datei falsch, 8 Lauf fehlgeschlagen oder Protokoll nicht auswertbar.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

WORTZEIT_S = 104e-6                                   # eine Wortzeit der Trommel (TICK_NS im C-Modul)
EINGABE_OPS = ('010', '011', '012', '013', '014', '015', '016', '017',
               '110', '111', '112', '113', '114', '115', '116', '117')   # alle Eingabe-Halte (BL-002: die Ziffernschleife liest mit 016, BL-001 zaehlte nur 010/011; BL-003: auch 11x, Eingabe 2. Art mit Vergleicher: das MP liest K1 und K2 seit Entwicklungsstand 3 mit 111)
CODE_SCHRAEG = '01100001'                             # Lochzeile des Zeichens '/' (Ende der Programmstueckeingabe)
CODE_ZIFFER_2 = '00000010'                            # Lochzeile der Ziffer 2 (K1 = 2: Leitadressen-Wort)
VORSPANN = ['00000010', '00000001', '00000010', '00010000', '00010000', '00010000', '00111011']   # 2 1 2 0 0 0 . = Leitadresse HLA 2000, RA 0
TEST_VORGABE = os.path.join('Tests', 'BIS-Minimalprogramm.test')
ADR_START = 0o2000                                    # haupt (Testhauptprogramm des Minimalprogramms)
ADR_NACH_KZ = 0o2025                                  # Befehl hinter 025 kz_eingabe: wird durch den Stopp ersetzt
ADR_STOPP = 0o2047                                    # .STOP 0 (Ende des Tests)


def fehler(text, code=2):
    sys.stderr.write('bis_lesegeschwindigkeit: ' + text + '\n')
    sys.exit(code)


def projektstamm():
    """Projektstamm = Ordner mit c8205_interp.py und c8205_grafik.py (eine Ebene ueber testscripte/)."""
    stamm = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for datei in ('c8205_interp.py', 'c8205_grafik.py'):
        if not os.path.isfile(os.path.join(stamm, datei)):
            fehler('%s nicht im Projektstamm %s gefunden' % (datei, stamm))
    return stamm


def band_lesen(pfad):
    """Lochzeilen des Bandes (nur Zeilen aus 8 Ziffern 0/1; Leerzeilen und Kommentare mit # werden ueberlesen)."""
    zeilen = []
    try:
        with open(pfad, encoding='utf-8') as fh:
            for roh in fh:
                z = roh.strip()
                if not z or z.startswith('#'):
                    continue
                if not re.fullmatch('[01]{8}', z):
                    fehler('Band %s: ungueltige Zeile "%s" (erwartet 8 Ziffern 0/1)' % (pfad, z))
                zeilen.append(z)
    except OSError as e:
        fehler('Band nicht lesbar: %s' % e)
    if not zeilen:
        fehler('Band %s enthaelt keine Lochzeile' % pfad)
    return zeilen


def trommel_vorbereiten(stamm, testdatei, ziel, env):
    """Nulltrommel anlegen, Minimalprogramm aus der .test laden, Messkopie fuer den Lauf herrichten."""
    with open(ziel, 'w', encoding='utf-8', newline='') as fh:           # newline='': LF auch unter Windows
        for a in range(0o10000):
            fh.write('%04o: 00000000000\n' % a)
    r = subprocess.run([sys.executable, '-I', 'c8205_interp.py', '--MODUS=TEST', '--LOADONLY', '--trommel', ziel, testdatei],
                       cwd=stamm, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        fehler('Laden des Minimalprogramms fehlgeschlagen (rc %d): %s' % (r.returncode, (r.stdout + r.stderr).strip()[-400:]), 8)
    with open(ziel, encoding='utf-8') as fh:
        zellen = fh.read().splitlines()
    if len(zellen) != 0o10000:
        fehler('Trommeldatei hat %d statt 4096 Zeilen' % len(zellen), 8)
    wort_stopp = zellen[ADR_STOPP].split(': ')[1]
    if wort_stopp != '00000000020':
        fehler('Zelle 2047 enthaelt nicht den Stopp (.STOP 0), sondern %s: falsche .test?' % wort_stopp, 2)
    if zellen[ADR_START].split(': ')[1] == '00000000000':
        fehler('Zelle 2000 ist leer: die .test enthaelt das Testhauptprogramm haupt nicht', 2)
    zellen[0] = '0000: %011o' % (ADR_START * 0o1000)                    # 000 2000: Start bei haupt (Taste G setzt BZ auf 0)
    zellen[ADR_NACH_KZ] = '%04o: %s' % (ADR_NACH_KZ, wort_stopp)        # nach kz_eingabe: Stopp
    with open(ziel, 'w', encoding='utf-8', newline='') as fh:
        fh.write('\n'.join(zellen) + '\n')


def protokoll_auswerten(pfad, ueberspringen=0):
    """Liefert (Zahl der Eingabebefehle gesamt, vt des ersten, vt des letzten gezaehlten Eingabebefehls, vt am Ende).
    ueberspringen: so viele Eingabebefehle am Anfang (Vorspann) zaehlen nicht mit; der erste gezaehlte ist der danach."""
    holen = False                                    # eine Zeile L mit Knoten 9 (Befehl holen) wurde gesehen
    n = 0
    t_erst = t_letzt = None
    vt_ende = None
    with open(pfad, encoding='utf-8') as fh:
        for zeile in fh:
            if zeile.startswith('#'):
                continue
            c = zeile.rstrip('\n').split('\t')
            if len(c) < 11:
                continue
            art, knoten = c[2], c[3]
            vt_ende = int(c[1])
            if art == 'L' and knoten == '9':
                holen = True
            elif art == 'T' and knoten == '15' and holen:        # Phase III des geholten Befehls: OR steht jetzt fest
                holen = False
                if c[7] in EINGABE_OPS:
                    n += 1
                    if n > ueberspringen:
                        t_letzt = int(c[1])
                        if t_erst is None:
                            t_erst = t_letzt
    return n, t_erst, t_letzt, vt_ende


def main():
    ap = argparse.ArgumentParser(description='Zeichen/s des BIS-Minimalprogramms beim Lesen eines Lochstreifens (Ausgabe: nur die Zahl).')
    ap.add_argument('band', help='Lochstreifen als Textdatei (eine Zeile je Lochzeile, 8 Ziffern 0/1)')
    ap.add_argument('--trommelzeit', choices=('echt', 'schnell', 'alt'), default='echt',
                    help='Zeitmodell der Trommel (Vorgabe echt; alt hat kein Taktprotokoll und ist hier nicht erlaubt)')
    ap.add_argument('--trommel', default=None, help='installierte Trommeldatei (Kopie, Start H G R bei Zelle 0) statt der Messtrommel')
    ap.add_argument('--tasten', default=None, help='Pult-Tastenfolge fuer GRAFIK (Vorgabe: "H G R" auf der Messtrommel, "H G K1 R" mit --trommel; Tasten wie bei --entwickler-tasten)')
    ap.add_argument('--test', default=None, help='.test des Minimalprogramms (Vorgabe: %s im Projektstamm)' % TEST_VORGABE)
    ap.add_argument('--leser', choices=('303', 'FS751'), default=None, help='Lesertyp (Vorgabe: Standard von GRAFIK, 303); wirkt nicht auf die Zahl')
    ap.add_argument('--stellen', type=int, default=1, help='Nachkommastellen der Ausgabe (Vorgabe 1)')
    ap.add_argument('--timeout', type=int, default=None, help='Zeitgrenze des GRAFIK-Laufs in Sekunden (Vorgabe: 90 + 0,1 s je Zeichen)')
    ap.add_argument('--info', action='store_true', help='Einzelheiten nach stderr (Zeichen, Wortzeiten, Rechnerzeit)')
    ap.add_argument('--behalten', action='store_true', help='temporaeren Ordner nicht loeschen (Fehlersuche), Pfad nach stderr')
    args = ap.parse_args()
    if args.trommelzeit == 'alt':
        fehler('--trommelzeit alt hat kein Taktprotokoll (GRAFIK-Beschreibung 7.11); echt oder schnell waehlen')

    if not args.tasten:
        args.tasten = 'H G K1 R' if args.trommel else 'H G R'    # installierte Trommel: Taste K1 (Eingabe von Leser 1) vor R noetig
    stamm = projektstamm()
    band = os.path.abspath(args.band)
    if not os.path.isfile(band):
        fehler('Band nicht gefunden: %s' % args.band)
    eigene_trommel = os.path.abspath(args.trommel) if args.trommel else None
    if eigene_trommel and not os.path.isfile(eigene_trommel):
        fehler('Trommeldatei nicht gefunden: %s' % args.trommel)
    testdatei = args.test or os.path.join(stamm, TEST_VORGABE)
    if not eigene_trommel and not os.path.isfile(testdatei):
        fehler('.test des Minimalprogramms nicht gefunden: %s' % testdatei)
    zeilen = band_lesen(band)
    vorspann = 0                                     # Zahl der vorangestellten Lochzeilen (zaehlen nicht mit)
    if zeilen[0] != CODE_ZIFFER_2:                   # kein Leitadressen-Wort (K1 = 2) am Anfang: HLA und RA waeren Reste der Trommel
        zeilen = VORSPANN + zeilen
        vorspann = len(VORSPANN)
        sys.stderr.write('bis_lesegeschwindigkeit: Band beginnt ohne Leitadresse (K1 = 2): in der temporaeren Kopie wird 212000. vorangestellt '
                         '(zaehlt nicht mit)\n')

    # Zeichen, die kz_eingabe wirklich liest: bis einschliesslich dem ersten '/'; fehlt es, wird eines angehaengt
    if eigene_trommel:
        erwartet = None                              # ungekuerztes Band, Zahl der gelesenen Zeichen steht erst nach dem Lauf fest
    elif CODE_SCHRAEG in zeilen:
        erwartet = zeilen.index(CODE_SCHRAEG) + 1
        zeilen = zeilen[:erwartet]
    else:
        zeilen.append(CODE_SCHRAEG)
        erwartet = len(zeilen)
    if erwartet is not None and erwartet < 3:
        fehler('Band zu kurz: mindestens ein Wort und das Ende / noetig')

    env = dict(os.environ)
    if os.name != 'nt':
        env['LC_ALL'] = 'C.UTF-8'                    # vor jedem Lauf (CLAUDE.md, Falle 3)
    tmp = tempfile.mkdtemp(prefix='bis_lesegeschw_')
    try:
        l1, l2 = os.path.join(tmp, 'l1'), os.path.join(tmp, 'l2')
        os.makedirs(l1)
        os.makedirs(l2)
        with open(os.path.join(l1, 'band.txt'), 'w', encoding='utf-8', newline='') as fh:
            fh.write('\n'.join(zeilen) + '\n')       # temporaere Kopie: GRAFIK schiebt gelesene Baender in den LOCHSTREIFENKORB
        trommel = os.path.join(tmp, 'trommel.txt')
        takt = os.path.join(tmp, 'takt.tsv')
        if eigene_trommel:
            shutil.copyfile(eigene_trommel, trommel)
        else:
            trommel_vorbereiten(stamm, testdatei, trommel, env)

        cmd = [sys.executable, 'c8205_grafik.py', '--ohne-fenster', '--STUMM', '--trommelzeit', args.trommelzeit,
               '--trommel', trommel, '--leser1', l1, '--leser2', l2,
               '--entwickler-tasten', args.tasten, '--taktprotokoll', takt, '--takt-max', '0']
        if args.leser:
            cmd += ['--LS-LESER-TYP', args.leser]
        grenze = args.timeout if args.timeout else int(60 + len(zeilen) / 30)   # erwartet: Zeilen / 60 s + 15 s Leerlauf; BL-004: war 90 + 0,1 s je Zeile
        try:
            sys.path.insert(0, os.path.join(stamm, 'testscripte'))
            from papierkorb_sauber import papierkorb_sauber       # Aufgabe 025 A6: GRAFIK legt in jedem Lauf eine Papierdatei an, hier wieder entfernen
            with papierkorb_sauber(stamm):
                r = subprocess.run(cmd, cwd=stamm, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=grenze)
        except subprocess.TimeoutExpired:
            fehler('GRAFIK-Lauf nach %d s abgebrochen: das Programm hat das Band nicht bis zum Ende gelesen (--timeout erhoehen? '
                   'Band mit Leitadresse? Trommel mit Minimalprogramm?)' % grenze, 8)
        if r.returncode != 0:
            fehler('GRAFIK endete mit Rueckgabecode %d: %s' % (r.returncode, (r.stdout + r.stderr).strip()[-600:]), 8)
        if not os.path.isfile(takt):
            fehler('kein Taktprotokoll erzeugt: %s' % (r.stdout + r.stderr).strip()[-600:], 8)

        n, t1, t2, vt_ende = protokoll_auswerten(takt, vorspann)
        if erwartet is None:
            if n < len(zeilen):
                sys.stderr.write('bis_lesegeschwindigkeit: Warnung: %d Eingabebefehle, das Band hat %d Zeilen\n' % (n, len(zeilen)))
        elif n != erwartet:
            fehler('%d Eingabebefehle im Protokoll, erwartet %d (Zeichen bis einschliesslich /): Lauf nicht auswertbar, '
                   'Band kein Programmstueck des Minimalprogramms?' % (n, erwartet), 8)
        n -= vorspann                                # ab hier nur noch die Zeichen des Bandes selbst
        if n < 2:
            fehler('nur %d Eingabebefehl(e) des Bandes im Protokoll: das Programm hat das Band nicht gelesen (BZ-Start bei H G R richtig? Trommel mit Minimalprogramm?)' % n, 8)
        wortzeiten = t2 - t1
        if wortzeiten <= 0:
            fehler('Zeitraum vom ersten bis zum letzten Eingabebefehl ist 0', 8)
        zeichen = n - 1
        sekunden = wortzeiten * WORTZEIT_S
        rate = zeichen / sekunden
        if args.info:
            sys.stderr.write('Zeichen %d, Wortzeiten %d, Rechnerzeit %.4f s, Trommelzeit %s, Lauf bis vt %d\n'
                             % (zeichen, wortzeiten, sekunden, args.trommelzeit, vt_ende))
        print('%.*f' % (max(0, args.stellen), rate))
    finally:
        if args.behalten:
            sys.stderr.write('temporaerer Ordner: %s\n' % tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
