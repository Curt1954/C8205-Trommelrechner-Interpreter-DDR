# -*- coding: utf-8 -*-
"""
grafik_befehlslog_tests.py - Prueft das abschaltbare Befehlsprotokoll (--befehlsprotokoll, grafik_befehlslog.py BL-002, GRAFIK G4-035).
Version: BLT-002 (07.12.2026)

Arbeitet nur im Temp-Ordner (Trommel/trommel.txt bleibt unveraendert). Sollzeilen von Hand hergeleitet.

Prueft:
  1. Mit und ohne Protokoll sind vt, Zugriffe, BZ und AC gleich; die Befehlszeilen stimmen Zeichen fuer Zeichen.
  2. Ereigniszeilen PULTTASTE H, G, R stehen in dieser Reihenfolge vor der ersten Befehlszeile.
  3. --befehle-max: Ende nach N Befehlszeilen mit '# ABGEBROCHEN', der Rechner laeuft unveraendert weiter.
  4. Stanzer: je gestanztem Zeichen eine Zeile '# STANZER <oktal>' beim stanzenden Befehl.
  5. K0: abgelehnt ausserhalb des Eingabebefehls; angenommen und uebernommen im Eingabebefehl; Taste im Lauf 'vorgemerkt'.
  6. Kommandozeile: Datei, '-' (Standardausgabe), ohne Schalter nichts, zusammen mit --taktprotokoll; Fehlerfaelle Rueckkehrcode 16.
  7. Pult-Fenster (thread_modus): pult_taste meldet 'vorgemerkt (Pult-Fenster)'; ohne Fenster genau eine Zeile je Taste.
Aufruf (von ueberall):  python3 testscripte/grafik_befehlslog_tests.py     Ende: 'grafik_befehlslog_tests: N Pruefungen, M Fehler', Rueckkehrcode 0 = in Ordnung.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HIER, os.path.join(HIER, 'grafik-interpreter-module'), os.path.join(HIER, 'c-module', 'python')]
import c8205_grafik as G                       # noqa: E402
import grafik_befehlslog as BL                 # noqa: E402
import grafik_trommel as GT                    # noqa: E402

# Sprung nach 0003; laden 0001; speichern 0002; Diagnose; Halt (wie grafik_takt_tests)
MINI = {0o0000: 0o3000, 0o0001: 0o17, 0o0003: 0o1211, 0o0004: 0o2240, 0o0005: 0o1164, 0o0006: 0o20}
MINI_ZEILEN = ['0000: 0000 0003 000', '0003: 0000 0001 211', '0004: 0000 0002 240', '0005: 0000 0001 164', '0006: 0000 0000 020']
# Programm aus Tests/bsp_seite_42_025_stanzer.test: Anwahl K1, drei Zeichen stanzen (00110001, 00110010, 00100011), Halt
STANZEN = {
    0o0000: 0o2000000, 0o2000: 0o4600030, 0o2001: 0o2014211, 0o2002: 0o2020240, 0o2003: 0o2017025,
    0o2004: 0o2015211, 0o2005: 0o2020240, 0o2006: 0o2017025, 0o2007: 0o2016211, 0o2010: 0o2020240,
    0o2011: 0o2017025, 0o2012: 0o1164, 0o2013: 0o20, 0o2014: 0o610030, 0o2015: 0o620030,
    0o2016: 0o430030, 0o2017: 0o2021240, 0o2022: 0o777,
}
EINGABE = {0o0000: 0o2000000, 0o2000: 0o3000011, 0o2001: 0o20}     # Sprung 2000; ein Zeichen eingeben (011 3000); Halt

FEHLER = []
ANZAHL = 0


def pruefe(bedingung, text):
    global ANZAHL
    ANZAHL += 1
    if not bedingung:
        FEHLER.append(text)
        print('FEHLER:', text)


def schreibe_trommel(pfad, programm):
    with open(pfad, 'w', newline='\n') as f:
        for a in range(4096):
            f.write('%04o: %011o\n' % (a, programm.get(a, 0)))


def lies(pfad):
    with open(pfad, encoding='utf-8') as f:
        return f.read().split('\n')[:-1]


def befehlszeilen(zeilen):
    return [z for z in zeilen if not z.startswith('#')]


def warte_bis(bedingung, sek=10.0):
    ende = time.time() + sek
    while time.time() < ende:
        if bedingung():
            return True
        time.sleep(0.005)
    return False


class Aufbau:
    """Rechner auf einer eigenen Trommel; in derselben Reihenfolge eingehaengt wie in c8205_grafik (Protokoll, Geraete, Stanzer)."""

    def __init__(self, ordner, name, programm, protokoll=True, maximum=BL.STANDARD_MAX, stanzer=None):
        kopie = os.path.join(ordner, name + '.txt')
        schreibe_trommel(kopie, programm)
        self.t = GT.GrafikTrommel(kopie, basp='000000', start_index=5, zeitmodell='schnell')
        self.r = G.Rechner(G.lade_graph(os.path.join(HIER, 'markdown-dateien')), self.t, pult_modus=True)
        self.pfad = os.path.join(ordner, name + '.log')
        self.prot = BL.BefehlsLog(self.pfad, maximum=maximum) if protokoll else None
        if self.prot:
            self.r.befehlslog_einhaengen(self.prot)
        G.richte_geraete_ein(self.r, None, None, stanzer)
        if self.prot:
            self.r.befehlslog_geraete_einhaengen(self.prot)

    def tasten(self, folge):
        for taste in folge.split():
            self.r.taste(taste)
            self.r.lauf_wenn_gewuenscht()

    def ende(self):
        erg = dict(vt=self.t.vt, zugriffe=self.t.zugriffe, BZ=self.r.m.BZ, AC=self.r.m.AC)
        if self.prot:
            self.prot.schliessen()
        self.t.schliessen()
        return erg


def pruefe_mini(d):
    a = Aufbau(d, 'ohne', MINI, protokoll=False)
    a.tasten('H G R')
    ohne = a.ende()
    a = Aufbau(d, 'mit', MINI)
    a.tasten('H G R')
    mit = a.ende()
    z = lies(a.pfad)
    pruefe(ohne == mit, f'1: Lauf mit Protokoll veraendert: {ohne} / {mit}')
    pruefe(mit['AC'] == 0o17 and mit['BZ'] == 0o7, f'1: AC/BZ falsch: {mit}')
    pruefe(befehlszeilen(z) == MINI_ZEILEN, f'1: Befehlszeilen: {befehlszeilen(z)}')
    pruefe(z[0].startswith('# C8205 Befehlsprotokoll BL-002') and z[-1] == '# Ende: 5 Befehle', '1: Kopf oder Endzeile')
    tasten = [x.split()[2] for x in z if x.startswith('# PULTTASTE ')]
    pruefe(tasten == ['H', 'G', 'R'], f'2: PULTTASTE-Folge: {tasten}')
    erste = z.index(MINI_ZEILEN[0])
    pruefe(all(x.startswith('#') for x in z[:erste]) and sum(x.startswith('# PULTTASTE') for x in z[:erste]) == 3,
           '2: die drei Tasten stehen nicht vor der ersten Befehlszeile')

    a = Aufbau(d, 'max', MINI, maximum=2)
    a.tasten('H G R')
    kurz = a.ende()
    z = lies(a.pfad)
    pruefe(kurz == ohne, f'3: Lauf mit --befehle-max veraendert: {kurz}')
    pruefe(befehlszeilen(z) == MINI_ZEILEN[:2], f'3: Zeilen: {befehlszeilen(z)}')
    pruefe(z[-1].startswith('# ABGEBROCHEN nach 2 Zeilen'), f'3: Schlusszeile: {z[-1]}')


def pruefe_stanzer(d):
    ordner = os.path.join(d, 'Stanzer1')
    a = Aufbau(d, 'stanz', STANZEN, stanzer=ordner)
    a.tasten('H G R')
    a.ende()
    z = [x for x in lies(a.pfad) if x.startswith('# STANZER')]
    # Die Ausgabeworte aus 2014 bis 2016 werden nacheinander nach 2020 gelegt und dort ausgefuehrt; Lochbilder oktal 061, 062, 043
    soll = ['# STANZER 061 (Befehl 2020)', '# STANZER 062 (Befehl 2020)', '# STANZER 043 (Befehl 2020)']
    pruefe(z == soll, f'4: Stanzerzeilen: {z}')
    pruefe(lies(os.path.join(ordner, 'stanzer.ls')) == ['00110001', '00110010', '00100011'], '4: Stanzerdatei veraendert')


def pruefe_k0(d):
    a = Aufbau(d, 'k0', EINGABE)
    r = a.r
    pruefe(r.m.k0.annehmen('T', '1') is False, '5: Zeichen ausserhalb der Eingabe angenommen')
    a.tasten('H G')
    erg = {}

    def lauf():
        r.taste('R')
        erg['r'] = r.lauf_wenn_gewuenscht()
    t = threading.Thread(target=lauf, daemon=True)
    t.start()
    wartet = warte_bis(lambda: r.m.k0.erwartet('T'))
    pruefe(wartet, '5: Rechner wartet nicht im Eingabebefehl')
    if wartet:
        pruefe(r.taste('M-') is None, '5: Taste im Lauf nicht vorgemerkt')
        pruefe(r.m.k0.annehmen('T', '1') is True, '5: Zeichen im Eingabebefehl abgelehnt')
    else:
        r.m.k0.abbrechen()
    t.join(10)
    pruefe(not t.is_alive(), '5: Lauf endet nicht')
    a.ende()
    z = lies(a.pfad)

    def hat(anfang):
        return any(x.startswith(anfang) for x in z)
    pruefe(hat("# K0 annehmen T '1' -> abgelehnt"), '5: Zeile abgelehnt fehlt')
    pruefe("# K0 annehmen T '1' -> angenommen (Befehl 2000)" in z, "5: Zeile angenommen fehlt")
    pruefe("# K0 uebernommen '1' (Quelle T) (Befehl 2000)" in z, '5: Zeile uebernommen fehlt')
    pruefe(hat('# PULTTASTE M- -> vorgemerkt (Rechner laeuft)'), '5: Zeile vorgemerkt fehlt')
    pruefe(befehlszeilen(z)[-2:] == ['2000: 0000 3000 011', '2001: 0000 0000 020'], f'5: Befehlszeilen: {befehlszeilen(z)}')


def pruefe_fenster(d):
    a = Aufbau(d, 'fenster', MINI)
    a.r.thread_modus = True                             # wie im Betrieb mit Pult-Fenster und --PULTPORT
    pruefe(a.r.pult_taste('H') is None, '7: pult_taste im thread_modus nicht vorgemerkt')
    a.r.pult_taste('M-')
    a.ende()
    z = [x for x in lies(a.pfad) if x.startswith('# PULTTASTE')]
    pruefe(z == ['# PULTTASTE H -> vorgemerkt (Pult-Fenster)', '# PULTTASTE M- -> vorgemerkt (Pult-Fenster)'], f'7: mit Fenster: {z}')
    a = Aufbau(d, 'ohnefenster', MINI)
    a.r.pult_taste('H')
    a.ende()
    z = [x for x in lies(a.pfad) if x.startswith('# PULTTASTE')]
    pruefe(len(z) == 1 and z[0].startswith('# PULTTASTE H -> H'), f'7: ohne Fenster nicht genau eine Zeile: {z}')


def cli(d, name, *zusatz):
    kopie = os.path.join(d, name + '.txt')
    schreibe_trommel(kopie, MINI)
    sys.path.insert(0, os.path.join(HIER, 'testscripte'))
    from papierkorb_sauber import papierkorb_sauber       # Aufgabe 025 A6: die Papierdatei des Laufs wieder entfernen
    with papierkorb_sauber(HIER):
        return subprocess.run([sys.executable, os.path.join(HIER, 'c8205_grafik.py'), '--STUMM', '--ohne-fenster', '--trommel', kopie,
                               '--entwickler-tasten', 'H G R', *zusatz], cwd=d, capture_output=True, text=True, encoding='utf-8', timeout=60)


def pruefe_kommandozeile(d):
    datei = os.path.join(d, 'cli.log')
    p = cli(d, 'c1', '--befehlsprotokoll', datei)
    pruefe(p.returncode == 0 and befehlszeilen(lies(datei)) == MINI_ZEILEN, f'6: Datei, rc={p.returncode} {p.stderr[-300:]}')
    pruefe('Befehlsprotokoll:' in p.stdout, '6: Zusammenfassung fehlt')
    p = cli(d, 'c2', '--befehlsprotokoll', '-')
    pruefe(p.returncode == 0 and all(x in p.stdout.split('\n') for x in MINI_ZEILEN), f"6: '-', rc={p.returncode}")
    p = cli(d, 'c3')
    pruefe(p.returncode == 0 and 'efehlsprotokoll' not in p.stdout + p.stderr and not os.path.exists(os.path.join(d, 'c8205_befehle.txt')),
           '6: ohne Schalter erscheint ein Protokoll')
    datei, takt = os.path.join(d, 'beides.log'), os.path.join(d, 'beides.takt')
    p = cli(d, 'c4', '--trommelzeit', 'schnell', '--befehlsprotokoll', datei, '--taktprotokoll', takt)
    pruefe(p.returncode == 0 and os.path.isfile(takt) and befehlszeilen(lies(datei)) == MINI_ZEILEN, f'6: mit Taktprotokoll, rc={p.returncode}')
    datei = os.path.join(d, 'neg.log')
    p = cli(d, 'c5', '--befehlsprotokoll', datei, '--befehle-max', '-1')
    pruefe(p.returncode == 16 and not os.path.exists(datei), f'6: negativer Wert, rc={p.returncode}')
    sperre = os.path.join(d, 'keinordner')
    open(sperre, 'w').close()                           # eine Datei, wo ein Ordner sein muesste
    p = cli(d, 'c6', '--befehlsprotokoll', os.path.join(sperre, 'x.log'))
    pruefe(p.returncode == 16, f'6: nicht schreibbarer Pfad, rc={p.returncode} {p.stderr[-300:]}')


def main():
    d = tempfile.mkdtemp(prefix='befehlslog_')
    try:
        pruefe_mini(d)
        pruefe_stanzer(d)
        pruefe_k0(d)
        pruefe_fenster(d)
        pruefe_kommandozeile(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f'grafik_befehlslog_tests: {ANZAHL} Pruefungen, {len(FEHLER)} Fehler')
    return 1 if FEHLER else 0


if __name__ == '__main__':
    sys.exit(main())
