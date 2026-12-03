#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ohne_versionshinweise.py -- Version 0.01-003
#
# Erzeugt aus einer Dokumentation (Assemblerdokumentation, Standardmakros, ZT-Makros, BIS, BIS-Bausteine) eine Kopie ohne Versionshinweise ("ab c82ass 1.04-010", "seit ...",
# "bis ... galt ...", "umgesetzt in c82ass ...") und ohne Lieferungsnummern ("Lieferung 030", "ergaenzt in Lieferung 007"),
# gedacht als Eingabe fuer das PDF. Die .md selbst wird NIE geaendert.
# Unveraendert bleiben: Codebloecke, die Kopfzeile "Version:" und die Zeile "C8205 Assembler C82aas Version x"
# (Titel/Stand des Dokuments), Dateinamen mit Versionsnummer.
#
# Regeln (je Absatz, in dieser Reihenfolge):
#   1. Saetze, die mit "Bis/Vor/Bei ... c82ass V" einen frueheren Stand beschreiben, entfallen ganz.
#   2. Klammern, in denen nur Versionsangaben stehen, entfallen; stehen noch andere Angaben darin, entfallen
#      nur die Versionsteile.
#   3. Wendungen "ab/seit [c82ass|Version] V" im Satz entfallen; am Satzanfang bleibt der Rest, gross geschrieben.
#   4. Uebrig gebliebene Versionsnummern werden gemeldet (Rueckgabecode 1 mit --pruefen), nicht geraten.
#   5. Lieferungsnummern (Festlegung des Inhabers 23.11.2026: "damit kann ich nichts anfangen"): Klammern, in denen nur
#      "Lieferung N" steht (auch "ergaenzt in", "seit", "Stand"), entfallen samt Leerraum davor; stehen noch andere Angaben
#      darin, entfallen nur die Lieferungsteile; "in/seit/ab/bis Lieferung N" im Satz entfaellt (mit "ergaenzt"/"eingefuehrt"
#      davor). Einzelfaelle (Kopfzeile "Stand der kat5-Abschnitte") stehen in SONDER_RE. Nicht betroffen: "Festlegung 030",
#      "Auslieferungsstand", "Endlieferung" (nur "Lieferung" mit Zahl). Codebloecke bleiben unveraendert.
#      Uebrig gebliebene Lieferungsangaben meldet --rest wie uebrig gebliebene Versionsnummern.
#   Zeilenaufbau: Zeilen eines Absatzes werden einzeln bereinigt (Stand:/Art:-Kopfzeilen, Aufzaehlungen und Umbrueche
#   bleiben). Nur wenn ein Muster ueber eine Zeilengrenze geht, wird der Absatz zusammengezogen (wie in 0.01-001).
#
# Aufruf: python3 ohne_versionshinweise.py [--rest] [-o <Ausgabe.md>] <Eingabe.md>  (oder: import ohne_versionshinweise; ohne_versionshinweise.verarbeite(text))
# Eingebunden in erzeuge_assemblerdokumentation_pdf.py, erzeuge_standardmakros_pdf.py, erzeuge_zt_makros_pdf.py,
# erzeuge_bis_pdf.py und erzeuge_bis_bausteine_pdf.py (Schalter --mit-versionen schaltet es ab).
#   ohne -o: <Eingabe>_ohne_versionen.md neben der Eingabe;  --rest: zeigt nur die uebrig gebliebenen Stellen
import re, sys, os

V = r'\d\.\d\d-\d\d\d'
VW = r'(?:c82ass |c82aas |Version |dem Stand |Stand )?'
LF = r'Lieferung(?:en)?\s+\d{2,3}(?:\s*(?:,|/|und|bis)\s*\d{2,3}(?!\d))*'   # "Lieferung 030", "Lieferungen 030 und 031", "Lieferung 007/011"
LFVOR = r'(?:(?:ergänzt|eingeführt|geändert|neu|abgelöst|Stand)\s+)?(?:(?:in|seit|ab|bis|mit)\s+)?'  # Wort(e) vor der Lieferung, die mit ihr entfallen
LFSATZ = r'(?:(?:ergänzt|eingeführt|geändert|neu|abgelöst)\s+)?(?:in|seit|ab|bis|mit)\s+'              # im Satz nur mit Verhältniswort: "bis Lieferung 019"
HINW = re.compile(V + '|' + LF)   # irgendein Hinweis, den der Filter entfernt (Version oder Lieferung)
ZAUN = re.compile(r'^\s*```\s*\w*\s*$')   # nur eine reine Zaunzeile; ```-Text in Zeilen davor/danach ist Inhalt
KOPF = re.compile(r'^(Version:|C8205 Assembler C82aas Version)')

SONDER = [   # Einzelfaelle, in denen die Version den Satzbau bestimmt: (Text mit Version, Ersatz)
    ('Ab 1.03-019 setzt die .qlst diese Marke', 'Die .qlst setzt diese Marke'),
    (' und war bis c82ass 1.01-007 der einzige, weil ein $IF im Quelltext damals ohne Meldung übergangen wurde und seine Zeilen immer entstanden', ''),
]
SONDER_RE = [
    (r'- Gilt seit c82ass ' + V + r'; ein älteres Binary meldet `[^`]*`\.', ''),
    (r'\(ab 1\.00-041 auch Befehle, ab 1\.02-002 alle Anweisungen, die Speicher belegen\) und ab 1\.01-030 die Schlüsselwörter', '(auch Befehle und alle Anweisungen, die Speicher belegen) und die Schlüsselwörter'),
    (r'Ab 1\.02-003 zählt der Assembler auch', 'Der Assembler zählt auch'),
    (r'; diese Meldung gibt es ab c82ass 1\.01-013, vorher kam hier irreführend „Der zweite Symbolname fehlt“', ''),
    (r'Bis c82ass 1\.04-006 meldete.*?nie betroffen\.\s*', ''),
    (r'\s+in c82ass 1\.03-003 :', ':'),   # Einzelfaelle als regulaere Ausdruecke: (Muster, Ersatz)
    (r'Mit c82ass bis ' + V + r' scheitert das Programm.*?der Test greift also\.\s*', ''),
    (r'\s*\(bis 1\.01-004 blieb \$V\(i\) dort wörtlich stehen\)', ''),
    (r'\s*\(der frühere Abschnitt 4\.32 ist mit 1\.03-003 entfernt\)', ''),
    (r'\s*\(ab c82ass 1\.01-031; bis 1\.01-030 endete.*?war der Kommentar schon vorher erlaubt\.', '.'),
    (r'Am Stand 1\.01-031 kommen', 'Es kommen'),
    (r'\s*c82ass 1\.04-014 und früher lehnten einen Werteausdruck ab \([^)]*\)\.', ''),
    (r'; c82ass 1\.04-015 meldete dort einen Fehler', ''),
    (r', c82ass ab ' + V + r'\)', ')'),                                   # Standardmakros: "(Einfachspeicherung, ..., c82ass ab V)"
    (r'\s*Braucht c82ass ab ' + V + r'\.', ''),
    (r'eingetragen, seit c82ass ' + V + r' ausgewertet', 'eingetragen und ausgewertet'),
    (r'; Assembler c82ass ' + V + r'\)', ')'),                              # Kopfzeile "Stand: ... (...; Assembler c82ass V)"
    (r'^- \*\*Version der Makrodatei:\*\*.*$', ''),                          # ZT-Makros: Aufzaehlungspunkt nur ueber den Versionsstand
    (r'; c82ass wertet sie seit ' + V + r' aus, `TYP=E` seit ' + V + r'\)', ')'),
    (r', Version ' + V + r'\)', ')'),                                      # BIS-Bausteine: "(`C8205-Interpreter-BIS.md`, Version V)"
    (r'Makrodokumentation ' + V, 'Makrodokumentation'),
    (r'\(c82ass ' + V + r', ', '('),
    (r'\s+mit ' + V, ''),
    # Lieferungsnummern: Standardmakros, Kopfzeile "Stand: ... ; Stand der kat5-Abschnitte: Lieferung 030, `KAT5SORT` ergänzt in Lieferung 007, ..."
    (r'\s*;\s*Stand der kat5-Abschnitte:\s*' + LF + r'(?:,\s*`[^`]+`\s+ergänzt in\s+' + LF + r')*', ''),
]
VERBEN = ('sind', 'ist', 'gilt', 'gelten', 'setzt', 'kennt', 'gibt', 'kommt', 'werden', 'wird', 'steht', 'stehen', 'bleibt', 'läuft')
BEHALTEN = ('Versionszeile „C8205 Assembler C82aas Version',)   # Beschreibt die Ausgabe von --version: bleibt

def klammern(m):
    inh = m.group(1)
    if not re.search(V, inh):
        return m.group(0)
    if re.fullmatch(r'\s*(?:c82ass )?' + V + r'\s*', inh):
        return ''
    if re.match(r'\s*(?:in c82ass|(?:bis|Bis))\s+' + VW + V, inh) or re.search(r'\bvorher\b|\bfehlte\b|\bstand end immer\b', inh):
        return ''   # Hinweis auf einen frueheren Stand: ganz weg
    teile = re.split(r'\s*;\s*', inh)
    keep = []
    for t in teile:
        t2 = re.sub(r',?\s*\b(?:ab|seit|bis|Ab|Seit|Bis)\s+' + VW + V + r'(?:\s*,?\s*(?:Abschnitt|Rückgabecode)[^;)]*)?', '', t).strip(' ,')
        if re.search(V, t2) or re.fullmatch(r'(?:ab|seit|bis|vorher|umgesetzt in|in|Befehle ab|Befehle|ab c82ass|c82ass)?\s*', t2):
            if re.search(V, t2):
                keep.append(t)   # unklar: unveraendert lassen
            continue
        if t2:
            keep.append(t2)
    if not keep:
        return ''
    return '(' + '; '.join(keep) + ')'

def lief_klammer(m):
    """Klammer mit Lieferungsangabe: je ;-Teil entfaellt der Lieferungsteil; bleibt nichts, entfaellt die Klammer samt Leerraum davor."""
    inh = m.group(1)
    if not re.search(LF, inh):
        return m.group(0)
    lead = m.group(0)[:len(m.group(0)) - len(m.group(0).lstrip())]
    keep = []
    for t in re.split(r'\s*;\s*', inh):
        t2 = re.sub(r',?\s*' + LFVOR + LF, '', t).strip(' ,')
        if t2:
            keep.append(t2)
    return (lead + '(' + '; '.join(keep) + ')') if keep else ''

def absatz(t):
    for a, b in SONDER:
        t = t.replace(a, b)
    for a, b in SONDER_RE:
        t = re.sub(a, b, t)
    # 0. Lieferungsnummern (vor den Versionsregeln, damit gemischte Klammern "(...; Lieferung 030)" danach sauber weiterlaufen);
    #    ohne Verhaeltniswort bleibt "Lieferung N" stehen und wird von --rest gemeldet (nicht geraten)
    t = re.sub(r'\s*\(([^()]*)\)', lief_klammer, t)
    t = re.sub(r',\s+' + LFSATZ + LF + r',(?=\s)', '', t)        # Einschub zwischen zwei Kommas: beide Kommas entfallen
    t = re.sub(r',?\s+' + LFSATZ + LF, '', t)
    # 1. fruehere Staende: ganze Saetze
    t = re.sub(r'(?:(?<=\. )|^)(?:Bis|Vor)\s+' + VW + V + r'[^.]*(?:\.[^\s][^.]*)*\.\s*', '', t)
    # 2. Klammern
    def klammer_ersatz(m):
        if not re.search(V, m.group(1)):
            return m.group(0)                 # keine Versionsangabe: unveraendert
        lead = m.group(0)[:len(m.group(0)) - len(m.group(0).lstrip())]
        r = klammern(m)
        return (lead + r) if r else ''
    t = re.sub(r'\s*\(([^()]*)\)', klammer_ersatz, t)
    # 2b. Satz "Status: umgesetzt in c82ass V (...)." und "Die Version ist V (...)." entfallen
    t = re.sub(r'(?:\(\d+\)\s+)?Die Version ist ' + V + r'(?:\s*\([^()]*\))?\.?\s*', '', t)
    t = re.sub(r'^Status: umgesetzt in c82ass ' + V + r'[^\n]*$', '', t)
    t = re.sub(r'\s+und die Versionsnummer ' + V, '', t)
    # 3a. Satzanfang: "Ab/Seit [c82ass] V[,|:] Rest" -> "Rest" (bei Verb als erstem Wort: "Dann Rest")
    def anfang(m):
        wort = m.group(3)
        rest = m.group(3) + m.group(4)
        if wort[:1].islower():
            return m.group(1) + 'Dann ' + rest
        return m.group(1) + rest[:1].upper() + rest[1:]
    t = re.sub(r'(^(?:[-*]\s+)?|[.:!?]\s+)(?:Ab|Seit)\s+' + VW + V + r'\s*([,:]?)\s*(\w+)(\S*)', anfang, t)
    # 3c. Wendungen mit "c82ass V" und Versionsreste in Klammern
    t = re.sub(r',\s*wie bei c82ass ' + V, '', t)
    t = re.sub(r'\s+(?:mit|bis|in)\s+c82ass ' + V, '', t)
    t = re.sub(r'\s+aus dem Quelltext ' + V, '', t)
    t = re.sub(r'[,;]\s*(?:c82ass )?' + V + r'(?:/\d{3})?(?=[;):,])', '', t)
    t = re.sub(r'\s+aus ' + V + r'/\d{3}', '', t)
    # 3b. mitten im Satz
    t = re.sub(r',?\s*\b(?:ab|seit)\s+' + VW + V + r'\b', '', t)
    t = re.sub(r'[ ]{2,}', ' ', t)
    return t

def saldo(s):
    return s.count('(') - s.count(')')

def gleich(a, b):
    """Gleicher Wortlaut (Leerraum und Leerraum an Klammern ohne Bedeutung)?"""
    def norm(z):
        return re.sub(r'\s*([()])\s*', r'\1', re.sub(r'\s+', ' ', ' '.join(z))).strip()
    return norm(a) == norm(b)

def zeilenweise(blk):
    """Jede Zeile mit Versionsangabe fuer sich bereinigen, damit der Zeilenaufbau bleibt. None, wenn das nicht sauber geht
    (Versionsnummer bleibt, leere Klammer, Klammern nicht mehr ausgeglichen). verarbeite() nimmt die Zeilenfassung nur, wenn ihr
    Wortlaut mit dem des zusammengezogenen Absatzes uebereinstimmt; sonst gilt der zusammengezogene Absatz."""
    neu = []
    for b in blk:
        if not HINW.search(b):
            neu.append(b); continue
        lead = re.match(r'\s*', b).group(0)
        trail = b[len(b.rstrip()):]
        r = absatz(b.strip())
        if HINW.search(r) or re.search(r'\(\s*\)', r) or saldo(r) != saldo(b):
            return None
        if r.strip():
            neu.append(lead + r + trail)         # sonst entfaellt die Zeile ganz
    return neu

def verarbeite(text):
    zeilen = text.split('\n')
    aus = []; i = 0; code = False
    while i < len(zeilen):
        z = zeilen[i]
        if ZAUN.match(z):
            code = not code; aus.append(z); i += 1; continue
        if code and re.search(V, z):
            # Codebloecke bleiben, nur Hinweisklammern "(ab c82ass V)" / "(ab V; ...)" entfallen
            z = re.sub(r'\s*\((?:ab|seit)\s+' + VW + V + r'\)(?=\s*[:\s]|$)', '', z)
            z = re.sub(r'\((?:ab|seit)\s+' + VW + V + r'\s*[;,]\s*', '(', z)
            aus.append(z); i += 1; continue
        if code or not z.strip() or KOPF.match(z) or z.lstrip().startswith(('|', '#', '>', '    ')):
            if not code and z.strip() and HINW.search(z):
                lead = z[:len(z) - len(z.lstrip())]   # Tabellen, Ueberschriften, eingerueckte Zeilen: je Zeile
                z = lead + absatz(z.strip())
            aus.append(z); i += 1; continue
        j = i; blk = []
        while j < len(zeilen) and zeilen[j].strip() and not ZAUN.match(zeilen[j]) and not zeilen[j].lstrip().startswith(('|', '#')) and not KOPF.match(zeilen[j]):
            if j > i and re.match(r'\s*(?:[-*]|\d+\.)\s', zeilen[j]):
                break
            blk.append(zeilen[j]); j += 1
        if blk and HINW.search('\n'.join(blk)):
            ein = re.match(r'\s*', blk[0]).group(0)
            r = absatz(' '.join(b.strip() for b in blk))     # Absatz zusammengezogen (Fassung 0.01-001, maßgeblich fuer den Wortlaut)
            fassung = [ein + r] if r.strip() else []
            zeilen_neu = zeilenweise(blk)                    # dieselbe Bereinigung je Zeile (Zeilenaufbau bleibt)
            if zeilen_neu is not None and gleich(zeilen_neu, fassung):
                fassung = zeilen_neu
            blk = fassung
        aus.extend(blk); i = j
    return '\n'.join(aus)

def main():
    a = sys.argv[1:]; rest = '--rest' in a
    o = None
    if '-o' in a:
        k = a.index('-o'); o = a[k+1]; del a[k:k+2]
    a = [x for x in a if not x.startswith('--')]
    ein = a[0] if a else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assembler', 'Dokumentation', 'C8205_Assembler_Dokumentation.md')
    t = open(ein, encoding='utf-8').read()
    n = verarbeite(t)
    zeilen = n.split('\n'); code = False; r = []
    for k, z in enumerate(zeilen, 1):
        if ZAUN.match(z): code = not code; continue
        if code or KOPF.match(z): continue
        if HINW.search(z) and not any(b in z for b in BEHALTEN): r.append((k, z))
    if rest:
        for k, z in r: print(k, z[:300])
        return 1 if r else 0
    o = o or ein[:-3] + '_ohne_versionen.md'
    open(o, 'w', encoding='utf-8', newline='\n').write(n)
    print('geschrieben:', o, '; uebrig gebliebene Versionsnummern und Lieferungsangaben:', len(r))
    return 1 if r else 0

if __name__ == "__main__":
    sys.exit(main())
