#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
papierkorb_sauber.py - Tests und Messschleifen unter testscripte/, die GRAFIK starten, verändern die Papierdateien des Inhabers nicht
(Aufgabe 025, A6 Folge 2; kein Schalter von GRAFIK, die Skripte räumen selbst).
Version: 0.01-002 (08.12.2026; 0.01-001: entfernte nur neue Dateien)

GRAFIK legt in jedem Lauf, wenn keine Papierdatei da ist, SW<n>/SW<n>-ENDLOSPAPIER_<Zeit>.txt an und SCHREIBT SEIT GP-003 EINE VORHANDENE WEITER
(grafik_papier.py: die jüngste Datei des Schreibwerks). Ein Lauf eines Tests würde also eine Datei des Inhabers verlängern. Dieses Hilfsmittel stellt
deshalb vor dem Lauf alle Papierdateien in den Schreibwerk-Ordnern beiseite (Umbenennen in <Name>.sauber-merk im selben Ordner, Änderungszeit bleibt),
der Lauf beginnt damit auf leerem Papier und legt eine neue Datei an; danach werden alle Papierdateien, die der Lauf angelegt hat, entfernt (auch die
im PAPIERKORB, die neu dazugekommen sind) und die beiseitegestellten unter ihrem Namen zurückgenannt. Bleibt nach einem Absturz eine Datei
<Name>.sauber-merk liegen, genügt es, sie von Hand in <Name> zurückzubenennen.
Aus Python:  with papierkorb_sauber(): subprocess.run([... 'c8205_grafik.py' ...])        (Projektstamm: wie dieses Skript, eine Ebene höher)
Aus bash:    VOR=$(python3 testscripte/papierkorb_sauber.py vor); ...Lauf...; python3 testscripte/papierkorb_sauber.py nach "$VOR"
"""
import glob
import os
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MERK = '.sauber-merk'


def _sw_dateien(proj=PROJ):
    return sorted(glob.glob(os.path.join(proj, 'virtuelle_Geraete', 'SW*', 'SW*-ENDLOSPAPIER_*.txt')))


def _korb_dateien(proj=PROJ):
    return sorted(glob.glob(os.path.join(proj, 'virtuelle_Geraete', 'SW*', 'PAPIERKORB', 'SW*-ENDLOSPAPIER_*.txt')))


def _bestand(proj=PROJ):
    return set(_sw_dateien(proj)) | set(_korb_dateien(proj))


def stelle_beiseite(proj=PROJ):
    """Papierdateien der Schreibwerk-Ordner umbenennen (<Name>.sauber-merk); liefert die Liste der Originalpfade."""
    gemerkt = []
    for p in _sw_dateien(proj):
        if not os.path.isfile(p):
            continue
        ziel = p + MERK
        n = 1
        while os.path.exists(ziel):
            n += 1
            ziel = f'{p}{MERK}{n}'
        try:
            os.rename(p, ziel)
        except OSError:
            continue
        gemerkt.append((p, ziel))
    return gemerkt


def bringe_zurueck(gemerkt):
    for p, ziel in gemerkt:
        if os.path.exists(ziel) and not os.path.exists(p):
            try:
                os.rename(ziel, p)
            except OSError:
                pass


def entferne_neue(korb_vorher, proj=PROJ):
    """Entfernt alle Papierdateien in den Schreibwerk-Ordnern (nach stelle_beiseite sind es nur neue) und die neuen im PAPIERKORB."""
    for p in _sw_dateien(proj):
        try:
            os.remove(p)
        except OSError:
            pass
    for p in sorted(set(_korb_dateien(proj)) - set(korb_vorher)):
        try:
            os.remove(p)
        except OSError:
            pass


class papierkorb_sauber:
    def __init__(self, proj=PROJ):
        self.proj = proj

    def __enter__(self):
        self.korb_vorher = set(_korb_dateien(self.proj))
        self.gemerkt = stelle_beiseite(self.proj)
        return self

    def __exit__(self, *a):
        entferne_neue(self.korb_vorher, self.proj)
        bringe_zurueck(self.gemerkt)
        return False


def _kodiere(korb_vorher, gemerkt):
    return '|'.join(['K:' + p for p in sorted(korb_vorher)] + ['B:' + p + '\t' + z for p, z in gemerkt])


def _dekodiere(text):
    korb, gemerkt = [], []
    for x in (text or '').split('|'):
        if x.startswith('K:'):
            korb.append(x[2:])
        elif x.startswith('B:') and '\t' in x:
            p, z = x[2:].split('\t', 1)
            gemerkt.append((p, z))
    return korb, gemerkt


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'vor':
        kv = set(_korb_dateien())
        print(_kodiere(kv, stelle_beiseite()))
    elif len(sys.argv) >= 2 and sys.argv[1] == 'nach':
        kv, gm = _dekodiere(sys.argv[2] if len(sys.argv) > 2 else '')
        entferne_neue(kv)
        bringe_zurueck(gm)
    else:
        sys.exit('Aufruf: papierkorb_sauber.py vor | nach "$VOR"')
