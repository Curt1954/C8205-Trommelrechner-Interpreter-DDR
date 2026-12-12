# -*- coding: utf-8 -*-
"""
grafik_virtuellpult.py - Hilfen fuer den Schalter --VIRTUELLPULT (Aufgabe 025, Teil B), ohne Tkinter.
Version: VP-001 (08.12.2026)

--VIRTUELLPULT = GRAFIK ohne Fenster, mit Pult-Logik (grafik_pult.py) und Pult-Port (grafik_pultport.py); Treiber: c8205_grafik.virtuell_betrieb.
Dieses Modul haelt nur, was auch die Tests brauchen: das Pult-Manifest. PultSteuerung liest beim Anlegen <Ordner>/pult_manifest.json; im Claude-Zip fehlt
der Ordner pult/. Es gilt das echte Manifest, wenn <Projektstamm>/pult/pult_manifest.json existiert, sonst ein Ersatz (leeres JSON-Objekt in einem
Temp-Ordner). Der Ersatz steht NUR hier (testscripte/grafik_pultport_tests.py nutzt diese Funktion, keine zweite Pflege).
"""
import json
import os
import shutil
import tempfile

VERSION_VIRTUELLPULT = 'VP-001'
TAKT_S = 0.04               # fensterloser Takt: wie der Takt des Fensters (grafik_pult.LAMPENTAKT_S, alle 40 ms)
ERSATZ_MANIFEST = {}        # Ersatz-Manifest: PultSteuerung braucht ohne Fenster nur, dass die Datei gueltiges JSON ist


def ersatz_ordner():
    """Neuer Temp-Ordner mit dem Ersatz-Manifest; der Aufrufer loescht ihn (shutil.rmtree) am Ende."""
    pd = tempfile.mkdtemp(prefix='c8205_pult_ersatz_')
    with open(os.path.join(pd, 'pult_manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(ERSATZ_MANIFEST, f)
    return pd


def pult_ordner(projektstamm):
    """-> (ordner, art, aufraeumen): art 'echt' oder 'Ersatz' (so steht es in der Meldung 'Pult-Manifest: ...'); aufraeumen() ist idempotent."""
    echt = os.path.join(projektstamm, 'pult')
    if os.path.isfile(os.path.join(echt, 'pult_manifest.json')):
        return echt, 'echt', (lambda: None)
    pd = ersatz_ordner()
    return pd, 'Ersatz', (lambda: shutil.rmtree(pd, ignore_errors=True))
