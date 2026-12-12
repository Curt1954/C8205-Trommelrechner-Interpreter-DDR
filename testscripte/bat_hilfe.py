#!/usr/bin/env python3
"""bat_hilfe.py - Version 0.01-004 - kleine Hilfen fuer die .bat-Gegenstuecke der Test-.sh (Windows hat kein tail, kein
timeout mit Abbruch, kein grep -q, kein cmp, kein sed -i). Laeuft auch unter Linux (dort gleich pruefbar).
Aufruf (python3 testscripte/bat_hilfe.py <Befehl> ...):
  ende <datei> [n]              letzte n Zeilen der Datei ausgeben (Vorgabe 10), wie tail -n
  anfang <datei> [n]            erste n Zeilen (Vorgabe 10), wie head -n
  zeitgrenze <sek> <programm> [argumente ...]
                                Programm starten, nach <sek> Sekunden abbrechen (Rueckgabecode 124); Eingabe leer
                                (wie </dev/null); sonst der Rueckgabecode des Programms
  enthaelt <datei> <muster>     Rueckgabecode 0, wenn der regulaere Ausdruck <muster> in einer Zeile vorkommt (Gross und
                                Klein egal), sonst 1, Datei fehlt 2; wie grep -q -E
  enthaeltfest <datei> <text>   wie enthaelt, aber <text> woertlich (kein regulaerer Ausdruck, Gross und Klein zaehlt); wie grep -q -F
  basp_bahn1 <ziel>             Probe bahn1.test fuer basp_tests schreiben ((0050) := 017, Bahn 1; UTF-8, LF)
  gleich <datei1> <datei2>      Rueckgabecode 0, wenn beide Dateien Byte fuer Byte gleich sind, sonst 1; wie cmp -s
  nulltrommel <datei>           Trommeldatei mit 4096 Zellen 0000 bis 7777, alle auf 00000000000, schreiben (LF)
  zelle0 <trommel> <oktal>      in der Trommeldatei Zelle 0000 := <oktal> * 01000 setzen (Wort 000 SPRUNG)
  trommel_aus_test <test> <ziel>
                                Abschnitt "Trommeldatei:" einer .test auf eine leere Trommel laden (wie op09_eingabeklang.sh)
  schreibe <ziel> <text>        <text> ohne Zeilenende in die Datei schreiben (UTF-8), die Zeichenfolge \\n wird zum Zeilenwechsel; wie printf
  ohne_ende <datei> <zeile> <ziel>
                                Datei nach <ziel> kopieren, ohne die letzte Zeile, wenn sie gleich <zeile> ist (wie head -n -1 nach tail -n 1)
  bandstart_test <ziel> <ordner> <bz|-> [AAAA=WERT ...]
                                Lader-Testdatei fuer bis_band_laden_und_starten schreiben (UTF-8, LF)
  starter_zurueck <minimal> <geladen> <ziel> <sta>
                                Trommel nach dem Laden: die drei Starterzellen ab <sta> (oktal) auf den Stand der MP-Trommel
                                zuruecksetzen und nach <ziel> schreiben (bst4_4_test_trommel)
  lader_test <ziel> <band> <bz|-> <tasten> [AAAA=WERT ...]
                                Lader-Testdatei fuer lochstreifen_basp_pruefen schreiben (Lader bei 1000, Band <band>, Tastenfolge <tasten>)
  basp_auswertung <name> <basp> <rc> <protokoll>
                                Protokollzeile gesperrte_schreibzugriffe auswerten und ausgeben; Rueckgabecode: rc, wenn nicht 0,
                                sonst 10 bei gesperrtem Schreibzugriff oder fehlender Zeile, sonst 0
  trommel_pruefen <name>        Trommel\\trommel.txt (im Projektstamm aufrufen): belegte Zellen zaehlen, Minimalprogramm 0000, 0040, 0262 pruefen
  oktal_plus <oktal> <n>        <oktal> + <n> (dezimal) vierstellig oktal ausgeben (fuer Adressen in den .bat)
  d2_test_schreiben <ziel> <n> <ordner> <sta> <kanal> <band> [pruefzeile ...]
                                Testdatei eines Schrittes von bst2_5_d2_test schreiben (Starter bei <sta>, Kanal 1 oder 2)
  d2_band_ohne_ende <soll> <ziel>
                                Soll-Band ohne das letzte / plus Startbefehl 110000000./ nach <ziel> (bst2_5_d2_test)
Rueckgabecode 2: Aufruf falsch.
"""
import os
import re
import subprocess
import sys


def lies_zeilen(pfad):
    with open(pfad, encoding='utf-8', errors='replace') as f:
        return f.read().splitlines()


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    befehl = a[1]
    if befehl in ('ende', 'anfang') and len(a) >= 3:
        n = int(a[3]) if len(a) > 3 else 10
        try:
            z = lies_zeilen(a[2])
        except OSError as e:
            print(e, file=sys.stderr)
            return 2
        for s in (z[-n:] if befehl == 'ende' else z[:n]):
            print(s)
        return 0
    if befehl == 'zeitgrenze' and len(a) >= 4:
        try:
            sek = float(a[2])
        except ValueError:
            return 2
        sys.stdout.flush()
        try:
            p = subprocess.Popen(a[3:], stdin=subprocess.DEVNULL)
        except OSError as e:
            print('zeitgrenze: Programm nicht startbar: %s' % e, file=sys.stderr)
            return 2
        try:
            return p.wait(timeout=sek)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            print('zeitgrenze: nach %g s abgebrochen' % sek, file=sys.stderr)
            return 124
    if befehl == 'enthaelt' and len(a) == 4:
        try:
            z = lies_zeilen(a[2])
        except OSError:
            return 2
        muster = re.compile(a[3], re.I)
        return 0 if any(muster.search(s) for s in z) else 1
    if befehl == 'enthaeltfest' and len(a) == 4:
        try:
            z = lies_zeilen(a[2])
        except OSError:
            return 2
        return 0 if any(a[3] in s for s in z) else 1
    if befehl == 'basp_bahn1' and len(a) == 3:
        zeilen = ['Trommeldatei:', '#TROMMEL=LEER', '#PROT STUFE=2',
                  '0000: 00000003000 # 000 0003 ; Sprung zum Hauptprogramm',
                  '0001: 00000000017 # Konstante 017',
                  '0003: 00000001211 # 211 0001 ; AC := (0001)',
                  '0004: 00000050240 # 240 0050 ; (0050) := AC   (Bahn 1)',
                  '0005: 00000000020 # 020 0 ; Halt',
                  'Tastenfolge:', 'H G R',
                  'Pr\u00fcfungen:', 'BZ=0006 AC=00000000017 US=1',
                  '0050: 00000000017   # Ergebnis in Bahn 1']
        with open(a[2], 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(zeilen) + '\n')
        return 0
    if befehl == 'gleich' and len(a) == 4:
        try:
            with open(a[2], 'rb') as f1, open(a[3], 'rb') as f2:
                return 0 if f1.read() == f2.read() else 1
        except OSError:
            return 2
    if befehl == 'nulltrommel' and len(a) == 3:
        with open(a[2], 'w', encoding='utf-8', newline='\n') as f:
            for adr in range(4096):
                f.write('%04o: 00000000000\n' % adr)
        return 0
    if befehl == 'zelle0' and len(a) == 4:
        wort = '%011o' % (int(a[3], 8) * 0o1000)
        z = lies_zeilen(a[2])
        z = [('0000: ' + wort) if s.startswith('0000: ') else s for s in z]
        with open(a[2], 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(z) + '\n')
        return 0
    if befehl == 'trommel_aus_test' and len(a) == 4:
        test, ziel = a[2], a[3]
        zellen = {}
        innen = False
        for z in lies_zeilen(test):
            if z.strip() == 'Trommeldatei:':
                innen = True
                continue
            if not innen:
                continue
            m = re.match(r'^([0-7]{4}):\s*([0-7]{11})\b', z)
            if m:
                zellen[int(m.group(1), 8)] = m.group(2)
        if not zellen:
            print('FEHLER: keine Zellen im Abschnitt "Trommeldatei:" von ' + test, file=sys.stderr)
            return 2
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            for adr in range(4096):
                f.write('%04o: %s\n' % (adr, zellen.get(adr, '0' * 11)))
        print('%s: %d Zellen auf leere Trommel geladen -> %s' % (test, len(zellen), ziel))
        return 0
    if befehl == 'schreibe' and len(a) == 4:
        with open(a[2], 'w', encoding='utf-8', newline='') as f:
            f.write(a[3].replace('\\n', '\n'))
        return 0
    if befehl == 'ohne_ende' and len(a) == 5:
        try:
            z = lies_zeilen(a[2])
        except OSError:
            return 2
        if z and z[-1] == a[3]:
            z = z[:-1]
        with open(a[4], 'w', encoding='utf-8', newline='\n') as f:
            f.write(''.join(s + '\n' for s in z))
        return 0
    if befehl == 'bandstart_test' and len(a) >= 5:
        ziel, ordner, bz = a[2], a[3], a[4]
        zeilen = ['Trommeldatei:', '#TROMMEL=KEEP',
                  '#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R z\u00e4hlt BZ um 1 weiter',
                  '--leser1 ' + os.path.join(ordner, 'band.txt'),
                  '1000: 00004600030 # 030 04600 ; K1 anw\u00e4hlen',
                  '1001: 00000263025 # 025 kz_eingabe ; BIS: W\u00f6rter bis zum / lesen, der Startbefehl verl\u00e4sst das BIS',
                  '1002: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte',
                  'Tastenfolge:', 'H M+ E M- R', 'Pr\u00fcfungen:',
                  ('' if bz == '-' else 'BZ=' + bz + ' ') + 'US=1']
        for zz in a[5:]:
            adr, _, wert = zz.partition('=')
            zeilen.append('%s: %s   # erwartet' % (adr, wert))
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(zeilen) + '\n')
        return 0
    if befehl == 'starter_zurueck' and len(a) == 6:
        mini, geladen, ziel, sta = a[2], a[3], a[4], int(a[5], 8)
        m, g = lies_zeilen(mini), lies_zeilen(geladen)
        if not (len(m) == len(g) == 4096):
            print('Trommeldatei nicht 4096 Zeilen', file=sys.stderr)
            return 3
        for adr in range(sta, sta + 3):
            if not (g[adr].startswith('%04o: ' % adr) and m[adr].startswith('%04o: ' % adr)):
                print('Zelle %04o nicht an ihrer Stelle' % adr, file=sys.stderr)
                return 3
            g[adr] = m[adr]
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(g) + '\n')
        print('bst4_4_test_trommel: Trommel geschrieben: ' + ziel)
        return 0
    if befehl == 'lader_test' and len(a) >= 6:
        ziel, band, bz, tasten = a[2], a[3], a[4], a[5]
        zeilen = ['Trommeldatei:', '#TROMMEL=KEEP',
                  '#BZ=0777                      # Start bei 1000: die Tastenfolge H M+ E M- R z\u00e4hlt BZ um 1 weiter',
                  '--leser1 ' + band,
                  '1000: 00004600030 # 030 04600 ; K1 anw\u00e4hlen',
                  '1001: 00000263025 # 025 kz_eingabe ; BIS: W\u00f6rter bis zum / lesen, der Startbefehl verl\u00e4sst das BIS',
                  '1002: 00000000020 # 020 0 ; Halt, falls kein Start erfolgte',
                  'Tastenfolge:', tasten, 'Pr\u00fcfungen:',
                  ('BZ=' + bz + ' US=1') if bz not in ('', '-') else 'US=1']
        for zz in a[6:]:
            adr, _, wert = zz.partition('=')
            zeilen.append('%s: %s   # erwartet' % (adr, wert))
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(zeilen) + '\n')
        return 0
    if befehl == 'basp_auswertung' and len(a) == 6:
        name, basp, rc, prot = a[2], a[3], int(a[4]), a[5]
        try:
            z = lies_zeilen(prot)
        except OSError:
            z = []
        n = ''
        for s in z:
            m = re.search(r'gesperrte_schreibzugriffe: *([0-9]*)', s)
            if m:
                n = m.group(1)
        print('%s: --BASP=%s, Interpreter rc=%d, gesperrte_schreibzugriffe: %s' % (name, basp, rc, n or 'FEHLT'))
        if rc != 0 or (n or 'x') != '0':
            gez = [s[:240] for s in z if re.search(r'Bahnsperre|^Ende:|Test (wahr|falsch)|Pruefung|Pr\u00fcfung|abweich', s)]
            for s in gez[:8]:
                print(s)
        if rc != 0:
            return rc
        return 0 if (n or 'x') == '0' else 10
    if befehl == 'trommel_pruefen' and len(a) == 3:
        zz = {}
        for l in lies_zeilen(os.path.join('Trommel', 'trommel.txt')):
            ad, _, w = l.partition(':')
            zz[ad.strip()] = w.strip()
        n = sum(1 for w in zz.values() if w and set(w) != {'0'})
        ok = all(zz.get(ad, '0') and set(zz.get(ad, '0')) != {'0'} for ad in ('0000', '0040', '0262'))
        print('Trommel nach %s: %d belegte Zellen, Minimalprogramm (0000, 0040, 0262) %s' % (a[2], n, 'vorhanden' if ok else 'FEHLT'))
        return 0 if ok else 1
    if befehl == 'oktal_plus' and len(a) == 4:
        print('%04o' % (int(a[2], 8) + int(a[3])))
        return 0
    if befehl == 'd2_test_schreiben' and len(a) >= 8:
        ziel, n, ordner, sta, kan, band = a[2], a[3], a[4], int(a[5], 8), a[6], a[7]
        sel, lsr = ('4500', '--leser2') if kan == '2' else ('4600', '--leser1')
        zeilen = ['Trommeldatei:', '#DOK-0001 B 2.5 / B 4.4 D2-Ablauf, Schritt ' + n, '#PROT STUFE=2', '#TROMMEL=KEEP',
                  '#STARTE %04o' % sta, lsr + ' ' + band,
                  '--stanzer1 ' + os.path.join(ordner, 'stanzer1_%s.txt' % n),
                  '--sw-ausgabe ' + os.path.join(ordner, 'sw_%s.txt' % n),
                  '%04o: 0000%s030 # 030 0%s ; Kanal %s anw\u00e4hlen (Starter)' % (sta, sel, sel, kan),
                  '%04o: 00000263025 # 025 0263 ; B 1.1: Band laden' % (sta + 1),
                  '%04o: 00000000020 # 020 0 ; Stopp' % (sta + 2),
                  '', 'Pr\u00fcfungen:'] + [z for z in a[8:] if z]
        alt = os.path.join(ordner, 'stanzer1_%s.txt' % n)
        if os.path.exists(alt):
            os.remove(alt)
        with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(zeilen) + '\n')
        return 0
    if befehl == 'd2_band_ohne_ende' and len(a) == 4:
        t = open(a[2], encoding='utf-8').read().strip()
        if not t.endswith('/'):
            print('Soll-Band endet nicht mit /', file=sys.stderr)
            return 3
        with open(a[3], 'w', encoding='utf-8', newline='') as f:
            f.write(t[:-1] + '110000000./')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
