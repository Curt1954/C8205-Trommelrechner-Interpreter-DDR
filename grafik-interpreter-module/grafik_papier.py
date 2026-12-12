# -*- coding: utf-8 -*-
"""
grafik_papier.py - Papierdatei des Schreibwerks im Modus GRAFIK (Aufgabe 025, Teil A), ohne Tkinter.
Version: GP-003 (08.12.2026; GP-002: Datei im Ordner des Schreibwerks, GP-001: Datei direkt im Papierkorb)

Jedes Schreibwerk (heute SW1) schreibt zusaetzlich zu seiner Anzeige alles, was sein Papier zeigt, in eine Textdatei in SEINEM ORDNER (wie
Stanzer1/stanzer.ls beim Stanzer; Festlegung des Inhabers 08.12.2026):
    virtuelle_Geraete/SW<n>/SW<n>-ENDLOSPAPIER_<JJJJMMTT>-<HHMMSS>.txt     (Ortszeit beim Start des Schreibwerks)
Die Datei bleibt dort liegen, auch wenn der Rechner von Hand ausgeschaltet wird; GRAFIK selbst legt sie nie in den Papierkorb
(virtuelle_Geraete/SW<n>/PAPIERKORB/): das Weglegen dorthin ist Sache des Aufrufers (Commander, Inhaber).
Das Papier ist das, was die Textflaeche des SW-Fensters zeigt (grafik_sw.SwAnzeige): Ausgabe des Rechners (K2), Echo der angenommenen
Eingabe und Ruecktaste in einer Reihenfolge, mit Ueberdruck (WR), TAB, rechtem Anschlag (Spalte 130); benannte Zeichen werden nur
ausgefuehrt und nicht angezeigt. Die Datei enthaelt nach jedem uebernommenen Zeichen genau den Text des Papiers (UTF-8, LF, kein Kopf),
auch die noch offene letzte Zeile. Ueberdruck und Ruecktaste aendern nur die letzte Zeile: nur sie wird neu geschrieben.

Leitbild (Aufgabe 025, Teil 0): Die Nummer des Schreibwerks ist ein Parameter, der Papierkorb haengt am Schreibwerk; welches Schreibwerk
schreibt, bestimmt allein die Kanalanwahl des laufenden Programms. Es gibt dafuer keinen Schalter und keine Option (auch nicht fuer den Ordner).
Fehler (Ordner oder Datei nicht anlegbar oder beschreibbar): Warnung auf stderr, GRAFIK laeuft ohne Papierdatei weiter (Beobachtung, nicht Betrieb).
Keine Rotation, kein Loeschen alter Dateien.

GP-003 (Antwort des Inhabers 08.12.2026 "ja"): Das Schreibwerk schreibt eine vorhandene Papierdatei weiter (wie der Stanzer in stanzer.ls). Beim Start
sucht SwPapier im Ordner SW<n> die JUENGSTE Datei SW<n>-ENDLOSPAPIER_*.txt (juengste Aenderungszeit, bei Gleichstand der groesste Name: dieselbe Regel
wie DATEI:ENTHAELT im Commander) und schreibt in ihr weiter; nur wenn es keine gibt (Ordner leer, Papier weggelegt, z. B. mit PAPIER:KORB), entsteht eine
neue Datei mit dem Zeitstempel des Starts. Beim Weiterschreiben wird der vorhandene Text in das Zeilenmodell gelesen (die letzte Zeile bleibt offen, ihr
Ueberdruck und die Ruecktaste wirken wie im Lauf), die Schreibposition steht am Ende der letzten Zeile (die Wagenstellung am Ende des frueheren Laufs wird
nicht gemerkt). Nichts wird geloescht oder abgeschnitten. Ist die Datei nicht lesbar (kein UTF-8), nicht schreibbar oder gesperrt, warnt SwPapier auf
stderr und legt statt dessen eine neue Datei an. Das SW-Fenster zeigt weiter nur den Text des laufenden Starts, die Datei dahinter hat den ganzen Verlauf.
"""
import datetime
import fnmatch
import os
import sys
import threading

from grafik_sw import SwAnzeige, BREITE

VERSION_PAPIER = 'GP-003'
GERAETE_ORDNER = 'virtuelle_Geraete'      # unter dem Projektstamm (wie Leser1, Leser2, Stanzer1)
KORB = 'PAPIERKORB'                       # Papierkorb je Schreibwerk (Unterordner des Schreibwerk-Ordners, nur zum Weglegen; GRAFIK schreibt nicht hinein)


def papier_ordner(basis, nr=1):
    """Ordner des Schreibwerks <nr>, hier liegt die laufende Papierdatei: <basis>/virtuelle_Geraete/SW<nr>."""
    return os.path.join(basis, GERAETE_ORDNER, f'SW{int(nr)}')


def papierkorb_pfad(basis, nr=1):
    """Ordner des Papierkorbs von Schreibwerk <nr>: <basis>/virtuelle_Geraete/SW<nr>/PAPIERKORB."""
    return os.path.join(basis, GERAETE_ORDNER, f'SW{int(nr)}', KORB)


def dateiname(nr, zeit, zusatz=0):
    """SW<n>-ENDLOSPAPIER_<JJJJMMTT>-<HHMMSS>.txt; zusatz >= 2 haengt -2, -3 ... vor .txt (zweiter Start in derselben Sekunde)."""
    z = f'-{zusatz}' if zusatz >= 2 else ''
    return f'SW{int(nr)}-ENDLOSPAPIER_{zeit.strftime("%Y%m%d-%H%M%S")}{z}.txt'


def juengste_datei(ordner, nr=1):
    """Die juengste Papierdatei SW<nr>-ENDLOSPAPIER_*.txt im Ordner (juengste Aenderungszeit, bei Gleichstand der groesste Name; wie DATEI:ENTHAELT des
    Commanders) oder None. Verzeichnisse mit passendem Namen zaehlen nicht."""
    try:
        namen = os.listdir(ordner)
    except OSError:
        return None
    beste = None
    for n in namen:
        if not fnmatch.fnmatchcase(n, f'SW{int(nr)}-ENDLOSPAPIER_*.txt'):
            continue
        p = os.path.join(ordner, n)
        try:
            if not os.path.isfile(p):
                continue
            schluessel = (os.stat(p).st_mtime_ns, n)
        except OSError:
            continue
        if beste is None or schluessel > beste[0]:
            beste = (schluessel, p)
    return beste[1] if beste else None


class SwPapier:
    """Papierdatei eines Schreibwerks. schreibe(s) nimmt jedes Teil in der Reihenfolge des Papiers (Ausgabe, Echo, Ruecktaste); Thread-sicher."""

    def __init__(self, basis, nr=1, jetzt=None, warnung=None, melde=True, weiter=True):
        """basis: Projektstamm (darunter virtuelle_Geraete/SW<nr>); nr: Nummer des Schreibwerks; jetzt: Startzeit (datetime, Ortszeit;
        None = jetzt); warnung(text): Ausgabe von Warnungen (Standard stderr); melde: die Startzeile 'SW1-Endlospapier: <Pfad>' ausgeben;
        weiter: die juengste vorhandene Papierdatei weiterschreiben (GP-003, Vorgabe); False legt immer eine neue an (nur fuer Tests, GRAFIK ruft es nie so auf)."""
        self.nr = int(nr)
        self.pfad = None
        self.anzeige = SwAnzeige()              # eigenes Zeilenmodell: dasselbe Papier wie die Textflaeche
        self._f = None
        self._lock = threading.Lock()
        self._n = 0                             # Index der ersten noch nicht abgeschlossenen Zeile (nur die Zeilen ab hier werden neu geschrieben)
        self._off = 0                           # Byte-Position des Anfangs dieser Zeile in der Datei
        self._warn = warnung or (lambda t: print(t, file=sys.stderr, flush=True))
        self._gewarnt = False
        self.weitergeschrieben = False         # True: die Datei bestand schon, ihr Text steht im Zeilenmodell (GP-003)
        self.zeilen_vorher = 0                 # Zeilen der vorhandenen Datei beim Start (abgeschlossene Zeilen)
        zeit = jetzt or datetime.datetime.now()
        ordner = papier_ordner(basis, self.nr)
        try:
            os.makedirs(ordner, exist_ok=True)
            if weiter:
                self._weiter_oeffnen(ordner)
            zusatz = 0
            while self._f is None:
                pfad = os.path.join(ordner, dateiname(self.nr, zeit, zusatz))
                try:
                    self._f = open(pfad, 'xb', buffering=0)       # 'x': nie eine vorhandene Datei ueberschreiben
                    self.pfad = os.path.abspath(pfad)
                    break
                except FileExistsError:
                    zusatz = 2 if zusatz < 2 else zusatz + 1
        except OSError as e:
            self._f = None
            self._warn(f'WARNUNG: SW{self.nr}-Endlospapier: Papierdatei nicht anlegbar ({type(e).__name__}: {e}); GRAFIK laeuft ohne Papierdatei weiter')
            return
        if melde:
            zusatz_text = f' (weitergeschrieben, {self.zeilen_vorher} Zeilen vorhanden)' if self.weitergeschrieben else ''
            print(f'SW{self.nr}-Endlospapier: {self.pfad}{zusatz_text}', file=sys.stderr, flush=True)

    def _weiter_oeffnen(self, ordner):
        """GP-003: die juengste vorhandene Papierdatei zum Weiterschreiben oeffnen und ihren Text in das Zeilenmodell uebernehmen.
        Gelingt das nicht (nicht lesbar, kein UTF-8, nicht schreibbar), Warnung und self._f bleibt None: der Aufrufer legt dann eine neue Datei an."""
        pfad = juengste_datei(ordner, self.nr)
        if pfad is None:
            return
        f = None
        try:
            f = open(pfad, 'r+b', buffering=0)          # kein Abschneiden: der alte Text bleibt, ab der offenen letzten Zeile wird neu geschrieben
            roh = f.read()
            zeilen = roh.decode('utf-8').split('\n')
        except (OSError, UnicodeDecodeError) as e:
            if f is not None:
                try:
                    f.close()
                except OSError:
                    pass
            self._warn(f'WARNUNG: SW{self.nr}-Endlospapier: {os.path.basename(pfad)} nicht weiterschreibbar ({type(e).__name__}: {e}); es wird eine neue Papierdatei angelegt')
            return
        self.anzeige.zeilen = [list(z) for z in zeilen]
        self.anzeige.pos = min(len(zeilen[-1]), BREITE)
        self._n = len(zeilen) - 1
        self._off = roh.rfind(b'\n') + 1                 # Byte-Anfang der offenen letzten Zeile
        self._f = f
        self.pfad = os.path.abspath(pfad)
        self.weitergeschrieben = True
        self.zeilen_vorher = len(zeilen) - 1

    @property
    def offen(self):
        return self._f is not None

    def schreibe(self, s):
        """Ein Teil des Papiers (ein Zeichen, \\t, \\n, \\r, \\b oder <Name>), wie SwAnzeige.schreibe es erwartet."""
        with self._lock:
            self.anzeige.schreibe(s)
            self.anzeige.hole_geaenderte()      # nur das Zeilenmodell wird gebraucht; die Merkliste soll nicht wachsen
            if self._f is None:
                return
            z = self.anzeige.zeilen
            rest = '\n'.join(''.join(zeile) for zeile in z[self._n:]).encode('utf-8')
            try:
                self._f.seek(self._off)
                self._f.write(rest)
                self._f.truncate()
            except (OSError, ValueError) as e:
                self._f_zu()
                if not self._gewarnt:
                    self._gewarnt = True
                    self._warn(f'WARNUNG: SW{self.nr}-Endlospapier: Schreibfehler ({type(e).__name__}: {e}); GRAFIK laeuft ohne Papierdatei weiter')
                return
            if len(z) - 1 > self._n:            # abgeschlossene Zeilen: der Anfang der offenen Zeile rueckt vor
                fertig = '\n'.join(''.join(zeile) for zeile in z[self._n:len(z) - 1]).encode('utf-8')
                self._off += len(fertig) + 1
                self._n = len(z) - 1

    def text(self):
        with self._lock:
            return self.anzeige.text()

    def _f_zu(self):
        f, self._f = self._f, None
        if f is not None:
            try:
                f.close()
            except OSError:
                pass

    def schliessen(self):
        """Datei schliessen (idempotent); jedes Zeichen steht schon in der Datei."""
        with self._lock:
            self._f_zu()
