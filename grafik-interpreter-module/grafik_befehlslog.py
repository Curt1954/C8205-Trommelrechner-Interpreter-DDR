# -*- coding: utf-8 -*-
"""
grafik_befehlslog.py - Befehlsprotokoll des Modus GRAFIK (Schalter --befehlsprotokoll [DATEI]). Nur Standardbibliothek, kein Tkinter.
Aenderungen (07.12.2026, Auftrag des Inhabers: die abgearbeiteten Befehle als Zeilenfolge 'BZ: Maschinenwort' ausgeben, wie im HW-Check)

Zweck: je abgearbeitetem Befehl eine Zeile mit der Befehlsadresse (BZ, 4 Oktalziffern) und dem Maschinenwort (11 Oktalziffern = 11 Triaden,
in Vierergruppen von links gebildet: 4 + 4 + 3, genau wie AC und <<AR>> im HW-Check, grafik_hwcheck.gruppen4). Beispiel:
    1000: 0000 4600 030
Das Wort ist der Inhalt der Trommelzelle, aus der der Befehl geholt wurde (Anweisung 005, Phase II), gelesen im Augenblick des Holens ohne Koinzidenz
(einblick_lesen aus grafik_hwcheck: keine Wartezeit, keine Statistik, keine Wirkung auf den Lauf). Die letzten drei Ziffern sind der Operationsteil (OR),
davor stehen die vier Ziffern des Adressteils; die oberen vier Ziffern sind in der Regel 0000 (nur bei 601/661 mit Zusatztrommel belegt).
Die Adresse ist die Zelle, aus der geholt wurde (bei Sektorvariation x_fetch die tatsaechlich gelesene Zelle); im Normalfall ist das BZ-1 des HW-Checks.

Wann eine Zeile entsteht: Der Befehl wird beim naechsten Holen als abgearbeitet gemeldet (dann ist seine Phase IV sicher gelaufen); der zuletzt geholte
Befehl beim Ende (Halt, Ende, Abbruch). Nicht protokolliert werden Befehle, die nicht aus dem Speicher geholt werden: der von G aufgestellte Befehl
0000 000 und die vom Pult (Tasten) aufgestellten Befehle. Bei Einzelschritt mit E kann der zuletzt geholte Befehl am Ende noch nicht ausgefuehrt sein.

Ereigniszeilen (BL-002, 07.12.2026, Fehlersuche mt-0001: wer nimmt wann welche Taste an?): zwischen den Befehlszeilen stehen Zeilen mit '#', die Tastendruecke
und Stanzerausgaben mit dem Befehl in Beziehung setzen. Sie entstehen im Augenblick des Ereignisses (auch aus dem Pult-Thread), vor der Zeile des Befehls,
der gerade laeuft oder im Eingabe-Halt wartet; dessen Adresse steht in der Zeile ('Befehl BBBB'):
    # PULTTASTE <Taste> -> <Wirkung oder 'vorgemerkt'>     Taste ist am Rechner angekommen (Klick, Computertaste, Commander)
    # K0 annehmen <Quelle> <Zeichen> -> angenommen|abgelehnt   Eingabetaste (T) bzw. SW-Zeichen; abgelehnt = Rechner erwartet es nicht
    # K0 uebernommen <Zeichen> (Quelle T|SW)                 der Rechner hat das Zeichen im Eingabebefehl uebernommen
    # STANZER <Lochbild oktal>                               ein Zeichen wurde auf den Stanzer 1 gestanzt
Aus: ohne den Schalter ist dieses Modul nicht geladen und der Lauf bleibt unveraendert.

Dateiformat (UTF-8, LF; Kopf und Ende mit '#'; sonst eine Zeile je Befehl):
    BBBB: gggg gggg ggg        BBBB = Befehlsadresse oktal; ggg... = Maschinenwort oktal, 11 Stellen (4 + 4 + 3); '---- ---- ---' = nicht lesbar
Datei '-' schreibt auf die Standardausgabe. Hoechstzahl der Zeilen: --befehle-max (Standard 5000000, 0 = unbegrenzt); danach laeuft der Rechner weiter,
nur die Mitschrift endet ('# ABGEBROCHEN ...').
"""
import os
import sys
import threading

from grafik_hwcheck import gruppen4, einblick_lesen

VERSION_BEFEHLSLOG = 'BL-002'
STANDARD_MAX = 5_000_000          # Zeilen; 0 = unbegrenzt
MASK12 = 0o7777
NICHT_LESBAR = '---- ---- ---'


def zeile(adresse, wort):
    """Eine Protokollzeile: 'BBBB: gggg gggg ggg' (wort None = nicht lesbar)."""
    return f'{adresse & MASK12:04o}: ' + (gruppen4(wort, 11) if wort is not None else NICHT_LESBAR)


class BefehlsLog:
    def __init__(self, pfad, maximum=STANDARD_MAX):
        self.pfad = pfad
        self.maximum = maximum
        self.anzahl = 0
        self.abgebrochen = False
        self._offen = None                       # (adresse, wort) des zuletzt geholten, noch nicht gemeldeten Befehls
        self._stdout = (pfad == '-')
        self._sperre = threading.Lock()          # Befehlszeilen (Rechner-Thread) und Ereigniszeilen (Pult-Thread) nie durcheinander
        if self._stdout:
            self.f = sys.stdout
        else:
            ordner = os.path.dirname(os.path.abspath(pfad))
            os.makedirs(ordner, exist_ok=True)
            self.f = open(pfad, 'w', encoding='utf-8', newline='\n')
        self.f.write(f'# C8205 Befehlsprotokoll {VERSION_BEFEHLSLOG}: je abgearbeitetem Befehl eine Zeile "BZ: Maschinenwort" '
                     '(oktal; Wort 11 Stellen in Vierergruppen 4 + 4 + 3 wie im HW-Check)\n')

    def holen(self, m):
        """Vom Rechner unmittelbar vor der Anweisung 005 (Befehl aus dem Speicher holen) gerufen. m: Machine."""
        if getattr(m, 'x_fetch', False):
            adresse = (m.AR & ~0o37) | m.x_sek               # Sektorvariation: wie a005 (c8205_interp.py)
        else:
            adresse = m.AR
        adresse &= MASK12
        wort = einblick_lesen(m.trommel, adresse)
        self._ausgeben()                                     # der vorige Befehl ist jetzt abgearbeitet
        self._offen = (adresse, wort)

    def notiz(self, text):
        """Ereigniszeile '# text (Befehl BBBB)' (BL-002); BBBB = zuletzt geholter, noch nicht gemeldeter Befehl. Aus jedem Thread rufbar."""
        with self._sperre:
            if self.abgebrochen or self.f is None:
                return
            o = self._offen
            self.f.write(f'# {text}' + (f' (Befehl {o[0] & MASK12:04o})' if o else '') + '\n')

    def _ausgeben(self):
        with self._sperre:
            if self._offen is None:
                return
            adresse, wort = self._offen
            self._offen = None
            if self.abgebrochen or self.f is None:
                return
            if self.maximum and self.anzahl >= self.maximum:
                self.abgebrochen = True
                self.f.write(f'# ABGEBROCHEN nach {self.anzahl} Zeilen (--befehle-max); der Rechner laeuft weiter, die Mitschrift endet\n')
                return
            self.anzahl += 1
            self.f.write(zeile(adresse, wort) + '\n')

    def zusammenfassung(self):
        return f'{self.pfad} ({self.anzahl} Befehle' + (', ABGEBROCHEN' if self.abgebrochen else '') + ')'

    def schliessen(self):
        """Idempotent: meldet den zuletzt geholten Befehl, schreibt die Endzeile, schliesst die Datei (Standardausgabe bleibt offen)."""
        if self.f is None:
            return
        self._ausgeben()
        with self._sperre:
            if self.f is None:
                return
            if not self.abgebrochen:
                self.f.write(f'# Ende: {self.anzahl} Befehle\n')
            try:
                self.f.flush()
            finally:
                if not self._stdout:
                    self.f.close()
                self.f = None
