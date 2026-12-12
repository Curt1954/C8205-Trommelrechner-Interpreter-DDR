#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lochstreifen_regeln_pruefen.py - prueft die Dateien unter Lochstreifen/ gegen die Regeln des Inhabers (06.12.2026, ergaenzt 09.12.2026).
Version: LR-003

Regeln (Programmierhandbuch, Abschnitt 3, "Regeln fuer die Lochstreifen im Ordner Lochstreifen/"):
  Test-Baender = alle Dateien im Unterordner Testbaender/ (Festlegung 06.12.2026; der Ordner ist die Kennzeichnung)
  Baustein = Name bst* oder Ordner BIS-Bausteine/ (auch der Bausteinersatz BIS-Anschlusstest); Selbststartprogramm = Ordner Selbststartprogramme/
  POSTCOMMAND-Vermerk (Festlegung 09.12.2026): die .readme traegt am Zeilenanfang
      POSTCOMMAND: Pflicht (Initialisierungszweig)      (Baustein: der Initialisierungszweig startet immer so)
      POSTCOMMAND: Pflicht (Definition)                 (Selbststartprogramm: startet sich per Definition am Bandende)
  R1  kein PRECOMMAND mit Ladeadresse (erstes Wort 21...), ausser Test-Baender und B 2.5 (bst2_5)           (.obj)
  R2  Startbefehl (POSTCOMMAND, letztes Wort vor dem /: Sofortbefehl 1k...) nur bei Baustein, Bausteinersatz,
      Selbststartprogramm, Test-Band oder mit gueltigem Vermerk in der .readme                              (.obj)
  R2b Baustein, Selbststartprogramm (je ausser Test-Band) und jedes Band mit gueltigem Vermerk MUSS ein POSTCOMMAND tragen (.obj)
  R2c Ein Vermerk ohne zulaessigen Grund (Initialisierungszweig oder Definition) ist unwirksam und wird gemeldet  (.obj)
  R4  jede Datei unter Lochstreifen/ (.obj, .kep, .ls, .test, ...) hat eine <name>.readme, ausser Test-Baender
  R5  kein Testhauptprogramm: nur ein Hinweis, wenn die .readme "Testhauptprogramm" nennt (nicht mechanisch pruefbar) (.obj)
Nicht geprueft (Handarbeit): BASP 111111 je Band (Regel 3), Testablauf im Commander (Regel 6).

Aufruf (Projektstamm): python3 testscripte/lochstreifen_regeln_pruefen.py [ordner]     (Vorgabe: Lochstreifen)
Ausgabe: je Datei eine Zeile OK oder die verletzten Regeln. Rueckgabecode 0 = keine Verletzung, 1 = Verletzungen, 2 = Aufruf/Umwandlung falsch.
Liest die .obj mit Hilfsprogramme/c8205_lochstreifen_umwandlung.py (--in-txt), schreibt nur in ein temporaeres Verzeichnis.
"""
import os, re, subprocess, sys, tempfile

TESTORDNER = 'Testbaender'                 # Test-Baender: Unterordner (Festlegung des Inhabers 06.12.2026; derzeit nicht vorhanden)
BAUSTEINORDNER = 'BIS-Bausteine'           # Baender dort gelten als Baustein (auch der Bausteinersatz BIS-Anschlusstest)
SELBSTSTARTORDNER = 'Selbststartprogramme' # Baender dort starten sich am Bandende selbst (POSTCOMMAND per Definition)
BAUSTEINERSATZ = set()                     # als Bausteinersatz programmierte Baender ausserhalb von BIS-Bausteine/ (derzeit keine)
PRECOMMAND_AUSNAHME = {'bst2_5'}           # B 2.5 liegt immer ab 0400
VERMERK = re.compile(r'POSTCOMMAND:\s+Pflicht\b')                                          # Zeile ist ein Vermerk (Grund noch offen)
VERMERK_GRUND = re.compile(r'POSTCOMMAND:\s+Pflicht\s*\((Initialisierungszweig|Definition)\)')  # Vermerk mit zulaessigem Grund

def vermerk(rm):
    """Liest den POSTCOMMAND-Vermerk der .readme (Zeilenanfang). Rueckgabe: (gueltig, ungueltig):
    gueltig = eine Zeile mit zulaessigem Grund steht da; ungueltig = eine Vermerkzeile ohne zulaessigen Grund steht da."""
    gueltig = ungueltig = False
    if os.path.exists(rm):
        for z in open(rm, encoding='utf-8', errors='replace').read().splitlines():
            if VERMERK.match(z):
                if VERMERK_GRUND.match(z): gueltig = True
                else: ungueltig = True
    return gueltig, ungueltig

def worte(obj, tmp):
    """Band als Text umwandeln; Rueckgabe: Liste der Woerter (am Punkt oder Doppelpunkt getrennt), Endekennzeichen / abgetrennt."""
    ziel = os.path.join(tmp, os.path.basename(obj) + '.txt')
    stamm = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, '-I', os.path.join(stamm, 'Hilfsprogramme', 'c8205_lochstreifen_umwandlung.py'),
                        '--ls-leser', obj, '--ls-stanzer', ziel, '--in-txt'], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(ziel):
        raise RuntimeError('Umwandlung fehlgeschlagen: ' + obj)
    text = re.sub(r'\s+', '', open(ziel, encoding='utf-8', errors='replace').read())
    ende = text.endswith('/')
    return [w + '.' for w in re.split(r'[.:]', text.rstrip('/')) if w], ende

def main():
    wurzel = sys.argv[1] if len(sys.argv) > 1 else 'Lochstreifen'
    if not os.path.isdir(wurzel):
        print('Ordner fehlt:', wurzel, file=sys.stderr); return 2
    verletzt = 0
    with tempfile.TemporaryDirectory() as tmp:
        for d, _, fs in sorted(os.walk(wurzel)):
            for f in sorted(fs):
                if f.endswith('.readme'): continue
                pfad = os.path.join(d, f); name, ext = os.path.splitext(f)
                teile = os.path.relpath(d, wurzel).split(os.sep)
                test = TESTORDNER in teile
                baustein = name.startswith('bst') or BAUSTEINORDNER in teile or name in BAUSTEINERSATZ
                selbststart = SELBSTSTARTORDNER in teile
                rm = os.path.join(d, name + '.readme')
                fehler = []
                if ext == '.obj':
                    try: w, ende = worte(pfad, tmp)
                    except RuntimeError as e:
                        print(e, file=sys.stderr); return 2
                    vm_ok, vm_falsch = vermerk(rm)
                    if w and w[0].startswith('21') and not test and name not in PRECOMMAND_AUSNAHME:
                        fehler.append('R1 PRECOMMAND ' + w[0])
                    letzt = w[-1] if w else ''
                    hat_post = bool(re.fullmatch(r'1[01]\d{7}\.|11"?\w*"?\d*\.', letzt) or letzt in ('11.',))
                    if hat_post and not (baustein or selbststart or test or vm_ok):
                        fehler.append('R2 POSTCOMMAND ' + letzt)
                    # R2b: wer ein POSTCOMMAND tragen muss, traegt eines (Baustein und Selbststartprogramm: Ordner/Name; sonst: Vermerk)
                    grund = 'Baustein' if (baustein and not test) else 'Selbststartprogramm' if (selbststart and not test) else 'Vermerk' if vm_ok else ''
                    if grund and not hat_post:
                        fehler.append('R2b POSTCOMMAND fehlt (' + grund + ')')
                    if vm_falsch:
                        fehler.append('R2c Vermerk ohne zulaessigen Grund (unwirksam)')
                if not test and not os.path.exists(rm):
                    fehler.append('R4 keine .readme')
                elif ext == '.obj' and not test and os.path.exists(rm) and 'testhauptprogramm' in open(rm, encoding='utf-8', errors='replace').read().lower():
                    fehler.append('R5 Testhauptprogramm laut readme')
                print(('FEHLER ' if fehler else 'OK     ') + os.path.relpath(pfad, wurzel) + ('  [Test-Band]' if test else '') + ('  ' + '; '.join(fehler) if fehler else ''))
                verletzt += bool(fehler)
    print('lochstreifen_regeln_pruefen: %d Datei(en) mit Verletzung' % verletzt)
    return 1 if verletzt else 0

if __name__ == '__main__':
    sys.exit(main())
