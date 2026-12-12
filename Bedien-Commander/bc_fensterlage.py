#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 8205 - Bedien-Commander: merkt die Position des Anzeigefensters zwischen mehreren Starts. Nur Standardbibliothek.

Version: 0.97-001

Erstbau 08.12.2026 (Wunsch des Inhabers: der Bedien-Commander behaelt die Position seines Fensters zwischen mehreren Starts bei).

Der Commander ist voellig unabhaengig von GRAFIK und benutzt deshalb nicht grafik_fensterlage.py; dieses Modul folgt nur derselben Konvention
(Benutzerordner, kleine JSON-Datei, nur die Ecke links oben, jeder Fehler bleibt still) und hat eine eigene Datei:
  Windows  %APPDATA%\\C8205\\commander_fensterlage.json
  macOS    ~/Library/Application Support/C8205/commander_fensterlage.json
  sonst    $XDG_CONFIG_HOME/c8205/commander_fensterlage.json  (Vorgabe ~/.config/c8205/commander_fensterlage.json)
Umgebungsvariable C8205_COMMANDER_FENSTERLAGE ueberschreibt den Pfad (Pruefungen); C8205_COMMANDER_FENSTERLAGE=aus schaltet das Merken ab.
Gespeichert wird nur die Ecke links oben (x, y); das Fenster hat feste Groesse (80 x 25 Zeichen, nicht veraenderbar).

Gelesen wird ueber wm geometry (fenster.geometry()), nicht winfo_x/winfo_y: unter X11 weichen die um die Rahmenbreite ab und das Fenster
wuerde bei jedem Start wandern. Liegt die gespeicherte Ecke ausserhalb des sichtbaren Bereichs (Bildschirm abgesteckt, Aufloesung geaendert),
gilt die Vorgabe des Fenstermanagers. Jeder Fehler (Datei fehlt, kaputt, nicht schreibbar) bleibt still: dann gilt die Vorgabe.
Die Datei wird nur geschrieben, wenn der Bediener das Fenster tatsaechlich verschoben hat (Startlage = Lage nach dem ersten Erscheinen).
"""
import json
import os
import re
import sys

VERSION_FENSTERLAGE = '0.97-001'             # muss mit der Zeile Version: im Kopf uebereinstimmen
_GEOM = re.compile(r'^(?:\d+x\d+)?([+-]-?\d+)([+-]-?\d+)$')


def pfad():
    p = os.environ.get('C8205_COMMANDER_FENSTERLAGE')
    if p:
        return None if p.lower() == 'aus' else p
    if sys.platform.startswith('win'):
        basis = os.environ.get('APPDATA') or os.path.expanduser('~')
        return os.path.join(basis, 'C8205', 'commander_fensterlage.json')
    if sys.platform == 'darwin':
        return os.path.join(os.path.expanduser('~'), 'Library', 'Application Support', 'C8205', 'commander_fensterlage.json')
    basis = os.environ.get('XDG_CONFIG_HOME') or os.path.join(os.path.expanduser('~'), '.config')
    return os.path.join(basis, 'c8205', 'commander_fensterlage.json')


def laden():
    """(x, y) oder None."""
    p = pfad()
    if not p:
        return None
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        return int(d['x']), int(d['y'])
    except Exception:
        return None


def speichern(x, y):
    p = pfad()
    if not p:
        return False
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'x': int(x), 'y': int(y)}, f, indent=1)
        os.replace(tmp, p)
        return True
    except Exception:
        return False


def ecke(fenster):
    """Ecke links oben aus 'wm geometry' (z. B. '640x480+30+-5'); None, wenn nicht lesbar."""
    try:
        m = _GEOM.match(fenster.geometry())
        if m:
            return int(m.group(1).replace('+', '')), int(m.group(2).replace('+', ''))
    except Exception:
        pass
    return None


def sichtbar(fenster, x, y, breite):
    """True, wenn von dem Fenster an (x, y) noch ein greifbares Stueck im sichtbaren Bereich liegt (Titelleiste)."""
    try:
        vx, vy = int(fenster.winfo_vrootx()), int(fenster.winfo_vrooty())
        vb, vh = int(fenster.winfo_vrootwidth()), int(fenster.winfo_vrootheight())
        if vb <= 0 or vh <= 0:
            raise ValueError
    except Exception:
        try:
            vx = vy = 0
            vb, vh = int(fenster.winfo_screenwidth()), int(fenster.winfo_screenheight())
        except Exception:
            return True                      # nichts pruefbar: gespeicherte Lage gilt
    return (vx - breite + 80 <= x <= vx + vb - 80) and (vy <= y <= vy + vh - 60)


def anwenden(fenster, breite):
    """Setzt das noch nicht gezeigte Fenster auf die gespeicherte Lage; True, wenn eine gueltige gespeicherte Lage verwendet wurde."""
    p = laden()
    if p is None or not sichtbar(fenster, p[0], p[1], breite):
        return False
    try:
        fenster.geometry(f'+{p[0]}+{p[1]}')
        return True
    except Exception:
        return False


class Merker:
    """takt() wird im Takt des Fensters aufgerufen. Die Startlage gilt, sobald das Fenster zum ersten Mal sichtbar ist (die Lage, die der
    Fenstermanager tatsaechlich vergeben hat). Danach schreibt takt() die neue Lage, wenn sie sich geaendert hat und RUHE_S Sekunden gleich
    blieb (das Fenster wird gerade nicht mehr gezogen). beenden() schreibt sofort (Fenster schliessen)."""
    RUHE_S = 1.0

    def __init__(self, fenster, zeit):
        self.w, self.zeit = fenster, zeit
        self.gespeichert = None              # None: Startlage noch nicht erfasst
        self._kandidat = None
        self._seit = 0.0

    def _gezeigt(self):
        try:
            return bool(self.w.winfo_viewable())
        except Exception:
            return False

    def takt(self):
        if self.gespeichert is None:
            if self._gezeigt():
                self.gespeichert = ecke(self.w)
            return False
        e = ecke(self.w)
        if e is None or e == self.gespeichert:
            self._kandidat = None
            return False
        if e != self._kandidat:
            self._kandidat, self._seit = e, self.zeit()
            return False
        if self.zeit() - self._seit >= self.RUHE_S:
            return self._schreiben(e)
        return False

    def _schreiben(self, e):
        if speichern(e[0], e[1]):
            self.gespeichert, self._kandidat = e, None
            return True
        return False

    def beenden(self):
        if self.gespeichert is None:         # nie gezeigt: nichts zu merken
            return False
        e = ecke(self.w)
        if e is not None and e != self.gespeichert:
            return self._schreiben(e)
        return False
