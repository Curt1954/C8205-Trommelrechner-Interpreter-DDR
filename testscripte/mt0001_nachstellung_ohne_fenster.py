#!/usr/bin/env python3
# mt0001_nachstellung_ohne_fenster.py - Nachstellung des Ablaufs von mt-0001 ohne Pult-Fenster (Cloud, kein Tkinter).
# Rechner, Trommel, Leser, Stanzer, Befehlsprotokoll sind die echten Klassen aus c8205_grafik.py; die Klicks gehen wie vom Pult
# ueber Rechner.pult_taste, Zeichen ueber K0Warteschlange.annehmen('T', zeichen) (nur, wenn der Rechner im Eingabebefehl wartet).
# Aufruf: python3 -I testscripte/mt0001_nachstellung_ohne_fenster.py <Projektstamm> <Arbeitsordner> [--ac-null]
#   --ac-spur: schreibt je Befehlsgrenze 'BZ AC adr OR' (oktal) nach <Arbeitsordner>/acspur.txt (BZ = zuletzt ausgefuehrter Befehl)
#   --trommel-dump: schreibt am Ende die Trommelzellen 2000 bis 2077 und 3000 bis 3011 (oktal) nach <Arbeitsordner>/trommel_dump.txt (Vergleich mit der Meldung des Inhabers)
#   --sw-lage=KB|GB: erzwingt die Zeichenlage des Schreibwerks beim Start (ohne die Option: zufaellig wie am Geraet, Machine.sw_lage); GB ist der Fehlerfall,
#      in dem Ziffern als Sonderzeichen erscheinen, wenn das Programm nicht selbst auf KB umschaltet (dz $inkb)
#   --ac-null: vor jedem BIS-Neustart (H G K0 R) wird der AC auf 0 gesetzt (nur zur Gegenprobe der Ursache, KEINE Loesung)
import os, sys, time, shutil, subprocess, threading

ROOT = os.path.abspath(sys.argv[1])
ARB = os.path.abspath(sys.argv[2])
AC_NULL = '--ac-null' in sys.argv
AC_SPUR = '--ac-spur' in sys.argv
# --band-spaet: PRG0001b wird erst nach dem Tippen der Leitadressen und vor K1 in den Leserordner gelegt (Reihenfolge des Ablaufs seit Checkpoint J)
BAND_SPAET = '--band-spaet' in sys.argv
# --pause-nach-leser=N: wartet N Sekunden zwischen dem Ablegen von PRG0001b im Leserordner und dem BIS-Neustart (wie die Denkpause des Inhabers am PAUSE des Ablaufs)
PAUSE_LESER = 0.0
for _a in sys.argv:
    if _a.startswith('--pause-nach-leser='):
        PAUSE_LESER = float(_a.split('=', 1)[1])
SW_LAGE = None
for _a in sys.argv:
    if _a.startswith('--sw-lage='):
        SW_LAGE = _a.split('=', 1)[1].upper()
        if SW_LAGE not in ('KB', 'GB'):
            print('FEHLER --sw-lage nur KB oder GB'); sys.exit(2)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'grafik-interpreter-module'))
os.chdir(ROOT)
import c8205_grafik as G
import grafik_befehlslog as BL

MT = os.path.join(ROOT, 'Bedien-Commander', 'Mini-Tests', 'mt-0001_leitadressen_1_2')
ASMDIR = os.path.join(MT, 'asm')
LESER1 = os.path.join(ROOT, 'virtuelle_Geraete', 'Leser1')
STANZER = os.path.join(ROOT, 'virtuelle_Geraete', 'Stanzer1')
BAUST = os.path.join(ROOT, 'Lochstreifen', 'im_BIS-Format', 'BIS-Bausteine')


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        print('FEHLER', cmd, r.stdout[-500:], r.stderr[-500:])
        sys.exit(16)


def p(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


os.makedirs(ARB, exist_ok=True)
for n in ('PRG0001a', 'PRG0001b'):
    sh(f'cd "{ROOT}/Assembler" && ./_Linux/c82ass -p "{ASMDIR}" -s {n}.asm -WARN=ALLE --no-color')
shutil.copy(os.path.join(ROOT, 'Trommel', 'Trommelvorlagen', 'MP.txt'), os.path.join(ARB, 'trommel.txt'))
shutil.copy(os.path.join(ROOT, 'Trommel', 'Trommelvorlagen', 'MP.basp'), os.path.join(ARB, 'trommel.basp'))
os.makedirs(LESER1, exist_ok=True)
os.makedirs(STANZER, exist_ok=True)
for f in os.listdir(STANZER):
    if f.endswith('.ls'):
        os.remove(os.path.join(STANZER, f))


def _baender_im_leser():
    return [f for f in sorted(os.listdir(LESER1))
            if os.path.isfile(os.path.join(LESER1, f)) and f.rsplit('.', 1)[-1] in ('obj', 'kep', 'bin', 'txt')]


def leser_neu(quelle, name, raeumen=True):
    # raeumen=True: wie das rm am Anfang des Ablaufs (Reste eines frueheren Laufs). raeumen=False: wie der Ablauf seit Checkpoint M
    # zwischen den Baendern: KEIN rm, der Leser hat das gelesene Band am Bandende selbst in den LOCHSTREIFENKORB gelegt; die Nachstellung
    # meldet, ob der Leserordner vor dem Ablegen wirklich leer ist (Inhaber 07.12.2026: "das macht doch der leser allein").
    if raeumen:
        for f in _baender_im_leser():
            os.remove(os.path.join(LESER1, f))
    else:
        rest = _baender_im_leser()
        print('Leserordner vor dem Ablegen von %s: %s' % (name, 'leer (der Leser hat das alte Band selbst in den Korb gelegt)' if not rest else 'NICHT leer: ' + ', '.join(rest)))
    shutil.copy(quelle, os.path.join(LESER1, name))


leser_neu(os.path.join(BAUST, 'bst4_4.obj'), 'mt0001_1_bst4_4.bin')

graph = G.lade_graph(os.path.join(ROOT, 'markdown-dateien'))
trommel = G.GrafikTrommel(os.path.join(ARB, 'trommel.txt'), basp='100000', zeitmodell='schnell')
r = G.Rechner(graph, trommel, pult_modus=True)
befpfad = os.path.join(ARB, 'befprod.log')
befehle = BL.BefehlsLog(befpfad, maximum=20000000)
r.befehlslog_einhaengen(befehle)
G.richte_geraete_ein(r, LESER1, None, STANZER)
r.befehlslog_geraete_einhaengen(befehle)
m = r.m
if SW_LAGE:
    m.sw_lage = SW_LAGE   # Zeichenlage des Schreibwerks erzwingen (sonst zufaellig, wie am Geraet)
    print('Zeichenlage des Schreibwerks erzwungen:', SW_LAGE)
if AC_SPUR:
    spur = open(os.path.join(ARB, 'acspur.txt'), 'w', buffering=1)

    def _beob(rr):
        mm = rr.m
        spur.write('%04o %011o %04o %03o\n' % (mm.BZ, mm.AC, mm.adr, mm.OR))
    r.beobachter_befehl = _beob

r.taste('H')
r.taste('SW=0')
r.thread_modus = True
stop = threading.Event()
threading.Thread(target=G.rechner_schleife, args=(r, stop), name='rechner', daemon=True).start()


def flag(n):
    return m.fl[n]


def warte(bedingung, text, max_s):
    t0 = time.monotonic()
    while not bedingung():
        if time.monotonic() - t0 > max_s:
            p('ABBRUCH Zeitueberschreitung:', text)
            ende(16)
        time.sleep(0.02)
    return time.monotonic() - t0


K1T = [0.0]   # Zeit des letzten K1-Klicks (monotonic)
E_VERLAUF = []  # (Zeit, E) bei jedem Wechsel des Flags E, vom Abtaster aufgezeichnet (2 ms)


def _abtaster():
    alt = None
    while not stop.is_set():
        v = bool(m.fl['E'])
        if v != alt:
            E_VERLAUF.append((time.monotonic(), v))
            alt = v
        time.sleep(0.002)


threading.Thread(target=_abtaster, name='eabtaster', daemon=True).start()


def klick(t):
    if t == 'K1':
        K1T[0] = time.monotonic()
    r.pult_taste(t)
    time.sleep(0.12)


def tippe(s):
    for ch in s:
        warte(lambda: m.k0.erwartet('T'), f'Eingabe erwartet fuer {ch!r}', 20)
        m.k0.annehmen('T', ch)
        time.sleep(0.12)


def notiere(text):
    befehle.notiz('TREIBER ' + text)
    p(text, '| AC=%011o BZ=%04o' % (m.AC, m.BZ))


def neustart():
    """H G K0 R wie im Ablauf."""
    klick('H')
    notiere('vor G')
    if AC_NULL:
        m.AC = 0
        notiere('AC auf 0 gesetzt (Gegenprobe)')
    klick('G')
    notiere('nach G')
    klick('K0')
    klick('R')
    warte(lambda: flag('E'), 'E=EIN nach R', 10)


def band(leitadr_texte, ende_text):
    for t in leitadr_texte:
        tippe(t)
    time.sleep(1.0)
    warte(lambda: not flag('US'), 'US=AUS', 10)
    klick('K1')
    return


def ende(rc):
    if '--trommel-dump' in sys.argv:
        try:
            zeilen = []
            for a in list(range(0o2000, 0o2100)) + list(range(0o3000, 0o3014)):
                zeilen.append('%04o: %011o' % (a, trommel.einblick(a)))
            open(os.path.join(ARB, 'trommel_dump.txt'), 'w', encoding='utf-8').write('\n'.join(zeilen) + '\n')
        except Exception as e:
            print('Trommel-Dump nicht moeglich:', e)
    # Schreibwerk-Ausgabe (K2) des Laufs: Text der SwSenke, zur Kontrolle gegen die Stanzerausgabe (Checkpoint I)
    try:
        sw = r.sw.alles()
        open(os.path.join(ARB, 'sw_ausgabe.txt'), 'w', encoding='utf-8').write(sw)
        print('Schreibwerk-Ausgabe: %d Zeichen, %d Zeilen (Datei sw_ausgabe.txt)' % (len(sw), sw.count('\n')))
    except Exception as e:
        print('Schreibwerk-Ausgabe nicht lesbar:', e)
    befehle.schliessen()
    stop.set()
    try:
        trommel.schliessen()
    except Exception:
        pass
    sys.exit(rc)


def bis_wartet(text, weile=5.0, max_s=60.0):
    # Bandende wie im Ablauf (Commander-Beschreibung Abschnitt 7, Band ohne Sofortbefehl):
    # erst E AUS (der Streifen laeuft), dann E EIN ununterbrochen 'weile' Sekunden (WEILE=5000), US bleibt AUS.
    # Das / kehrt nach 0000 zurueck (001 lpr), das BIS wartet auf Eingabe (E an, kein Stopp).
    t0 = time.monotonic()
    while not any((t >= K1T[0]) and (not v) for t, v in E_VERLAUF):
        if time.monotonic() - t0 > 20:
            p('ABBRUCH Zeitueberschreitung:', text, ': E wurde nach K1 nie AUS')
            ende(16)
        time.sleep(0.02)
    t_aus = [t for t, v in E_VERLAUF if t >= K1T[0] and not v][0]
    while True:
        if time.monotonic() - t0 > max_s:
            p('ABBRUCH Zeitueberschreitung:', text, ': E nicht', weile, 's ununterbrochen EIN')
            ende(16)
        if flag('E') and E_VERLAUF and E_VERLAUF[-1][1] and time.monotonic() - E_VERLAUF[-1][0] >= weile:
            break
        time.sleep(0.02)
    wechsel = [(t, v) for t, v in E_VERLAUF if t >= K1T[0]]
    t_ende = E_VERLAUF[-1][0]
    if flag('US'):
        p('ABBRUCH:', text, ': das BIS steht im Stopp (US) statt in der Eingabe')
        ende(16)
    p('%s: E AUS nach %.2f s, E-Wechsel seit K1: %d, E dauerhaft EIN seit %.2f s nach K1, danach %.1f s ruhig, US AUS'
      % (text, t_aus - K1T[0], len(wechsel), t_ende - K1T[0], weile))


# Schritt 3: B 4.4 laden
p('Schritt 3: B 4.4 laden')
neustart()
tippe('210400.')
time.sleep(1.0)
warte(lambda: not flag('US'), 'US=AUS', 10)
klick('K1')
warte(lambda: flag('US'), 'US=EIN nach B 4.4', 180)
notiere('B 4.4 geladen, Stopp')
sh(f'cd "{ROOT}" && python3 -I Hilfsprogramme/c8205_basp_setzen.py --BASP=111111 --TROMMEL="{ARB}/trommel.txt"')
time.sleep(1.0)

# Schritt 5: PRG0001a (Feld) laden
p('Schritt 5: PRG0001a laden')
leser_neu(os.path.join(ASMDIR, 'PRG0001a.obj'), 'mt0001_2_prg0001a.bin', raeumen=False)
neustart()
tippe('213000.')
time.sleep(1.0)
warte(lambda: not flag('US'), 'US=AUS', 10)
klick('K1')
bis_wartet('BIS wartet nach PRG0001a')
notiere('PRG0001a geladen, BIS wartet auf Eingabe (E)')

# Schritt 6: PRG0001b laden
p('Schritt 6: PRG0001b laden')
if not BAND_SPAET:
    leser_neu(os.path.join(ASMDIR, 'PRG0001b.obj'), 'mt0001_3_prg0001b.bin', raeumen=False)
if PAUSE_LESER:
    p('Pause %.0f s %s (BIS wartet noch auf K1)' % (PAUSE_LESER, 'vor dem Neustart' if BAND_SPAET else 'nach dem Ablegen von PRG0001b'))
    time.sleep(PAUSE_LESER)
neustart()
tippe('212000.')
tippe('223000.')
time.sleep(1.0)
if BAND_SPAET:
    leser_neu(os.path.join(ASMDIR, 'PRG0001b.obj'), 'mt0001_3_prg0001b.bin', raeumen=False)
warte(lambda: not flag('US'), 'US=AUS', 10)
klick('K1')
bis_wartet('BIS wartet nach PRG0001b')
notiere('PRG0001b geladen, BIS wartet auf Eingabe (E)')

# Schritt 7: Start mit 11.
p('Schritt 7: Start 11.')
neustart()
tippe('11.')
# Pruefung wie im Ablauf (Checkpoint H): nimmt das BIS den Sofortbefehl an, geht E aus (das Programm laeuft)
warte(lambda: not flag('E'), 'E=AUS nach 11.', 5)
notiere('11. angenommen: E AUS, Programm laeuft')
time.sleep(4.0)
warte(lambda: flag('US'), 'US=EIN nach Programmlauf', 60)
notiere('Programmlauf zu Ende, Stopp')
time.sleep(1.0)
ende(0)
