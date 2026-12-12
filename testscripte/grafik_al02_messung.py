# -*- coding: utf-8 -*-
"""Messung zu AL-02 (C8205_Bedien-Commander_Beschreibung.md, Abschnitt 11.4): Der Interpreter wird durch die Signalschnittstelle nicht langsamer.
Gemessen wird die Knotenschleife von Rechner.lauf() (c8205_grafik.py) mit einem Schleifenprogramm und der virtuellen Trommelzeit
'schnell' (keine Wartezeiten nach der Wanduhr, also reine Rechenzeit), in drei Zustaenden, abwechselnd (Reihum, damit eine Drift
der Sitzung alle drei gleich trifft):
  aus        = ohne --PULTPORT (rechner.schnittstelle = None; pult_modus in allen drei Zustaenden gleich)
  offen      = Port offen, kein Commander verbunden
  verbunden  = Port offen, ein Commander verbunden (liest alle Signale mit)
Ein Stand VOR dem Bau der Schnittstelle liegt nicht vor (die hochgeladenen Zips enthalten sie schon); verglichen wird deshalb 'aus' mit
'offen' und 'verbunden'. Ohne Tkinter, ohne den Ordner pult/ (Ersatz-Manifest im Temp-Ordner, wie in grafik_pultport_tests.py).
Kein Pruefurteil im Sinn eines Tests: das Skript meldet Zahlen und die Streuung; Rueckgabecode 0, ausser bei Fehlern im Aufbau (1).
Aufruf: python3 -I testscripte/grafik_al02_messung.py [--knoten N] [--wiederholungen K]     (Standard 200000 und 5; Python 3.11 genuegt)"""
import argparse, os, shutil, socket, statistics, sys, tempfile, threading, time
HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
sys.path.insert(0, PROJ); sys.path.insert(0, os.path.join(PROJ, 'grafik-interpreter-module'))
import c8205_grafik as G
from grafik_trommel import GrafikTrommel
from grafik_pult import PultSteuerung
from grafik_pultport import PultSchnittstelle, HOST


def _z(adr, op):
    return (adr << 9) | op


# Schleife: Transport 0100 -> AC, Transport 0101 -> AC, Sprung 0003, AC -> 0100, Sprung 0000 (wie in grafik_pultport_tests.py)
SCHLEIFE = {0o0000: _z(0o0100, 0o211), 0o0001: _z(0o0101, 0o211), 0o0002: _z(0o0003, 0o000), 0o0003: _z(0o0100, 0o240),
            0o0004: _z(0o0000, 0o000), 0o0100: 0o1234, 0o0101: 0o4321}
ZUSTAENDE = ('aus', 'offen', 'verbunden')


def _lies(sock):
    try:
        while sock.recv(65536):
            pass
    except OSError:
        pass


def einmal(zustand, knoten, graph):
    """Ein Lauf von rechner.lauf() mit dem Knotenlimit knoten; Rueckgabe (Knoten, Sekunden)."""
    td = tempfile.mkdtemp()
    schn = sock = None
    tr = None
    try:
        tp = os.path.join(td, 'trommel.txt')
        with open(tp, 'w', encoding='utf-8', newline='') as f:
            f.write(''.join(f'{a:04o}: {SCHLEIFE.get(a, 0):011o}\n' for a in range(4096)))
        tr = GrafikTrommel(tp, zeitmodell='schnell')
        r = G.Rechner(graph, tr, pult_modus=True)               # in allen drei Zustaenden gleich, damit nur die Schnittstelle den Unterschied macht
        r.max_knoten = knoten
        if zustand != 'aus':
            with open(os.path.join(td, 'pult_manifest.json'), 'w', encoding='utf-8') as f:
                f.write('{}')
            st = PultSteuerung(td, r, hochlauf_s=0.0, auslauf_s=0.0, tastenzeit_s=0.0)
            schn = PultSchnittstelle(st, r, 0)
            schn.oeffnen(); schn.einhaengen()
            if zustand == 'verbunden':
                sock = socket.create_connection((HOST, schn.port.port), timeout=5.0)
                threading.Thread(target=_lies, args=(sock,), daemon=True).start()
                time.sleep(0.2)                                  # Gesamtzustand beim Verbinden abwarten, nicht mitmessen
        t0 = time.perf_counter()
        erg = r.lauf()
        dt = time.perf_counter() - t0
        return erg['knoten'], dt
    finally:
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass
        if schn is not None:
            schn.schliessen()
        if tr is not None:
            tr.schliessen()
        shutil.rmtree(td, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description='AL-02: Knotenschleife mit und ohne Signalschnittstelle messen')
    ap.add_argument('--knoten', type=int, default=200000, help='Knotenlimit je Lauf (Standard 200000)')
    ap.add_argument('--wiederholungen', type=int, default=5, help='Laeufe je Zustand (Standard 5)')
    a = ap.parse_args()
    graph = G.lade_graph(os.path.join(PROJ, 'markdown-dateien'))
    einmal('aus', 20000, graph)                                  # Aufwaermen (Import, Plan), nicht gewertet
    werte = {z: [] for z in ZUSTAENDE}
    for _ in range(a.wiederholungen):
        for z in ZUSTAENDE:                                      # Reihum
            n, dt = einmal(z, a.knoten, graph)
            werte[z].append(n / dt)
    print(f'AL-02-Messung: {a.knoten} Knoten je Lauf, {a.wiederholungen} Laeufe je Zustand, Knoten je Sekunde (virtuelle Trommelzeit schnell)')
    med = {}
    for z in ZUSTAENDE:
        w = werte[z]
        med[z] = statistics.median(w)
        streu = (max(w) - min(w)) / med[z] * 100
        print(f'  {z:10s} Median {med[z]:12.0f}   kleinster {min(w):12.0f}   groesster {max(w):12.0f}   Streubreite {streu:5.1f} %')
    streu_aus = (max(werte['aus']) - min(werte['aus'])) / med['aus'] * 100
    top3 = {z: statistics.mean(sorted(werte[z])[-3:]) for z in ZUSTAENDE}
    for z in ('offen', 'verbunden'):
        diff = (med[z] - med['aus']) / med['aus'] * 100
        best = (top3[z] - top3['aus']) / top3['aus'] * 100       # Mittel der drei schnellsten Laeufe: von Stoerungen der Sitzung am wenigsten verfaelscht, ein Ausreisser allein zaehlt nicht
        urteil = 'im Rahmen der Streuung' if abs(diff) <= streu_aus else 'ausserhalb der Streuung von aus'
        print(f'  {z:10s} gegen aus: Median {diff:+6.2f} % (Streubreite aus {streu_aus:.1f} %): {urteil}; drei schnellste Laeufe {best:+6.2f} %')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:                                       # Aufbaufehler melden, nicht als Messergebnis ausgeben
        print(f'FEHLER im Aufbau der Messung: {type(e).__name__}: {e}', file=sys.stderr)
        sys.exit(1)
