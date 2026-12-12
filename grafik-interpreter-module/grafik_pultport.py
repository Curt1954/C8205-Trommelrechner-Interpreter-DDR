# -*- coding: utf-8 -*-
"""
grafik_pultport.py - Signalschnittstelle des GRAFIK-Pults fuer den Bedien-Commander (Port). Reine Standardbibliothek, KEIN Tkinter.
Quelle: Bedien-Commander/Dokumentation/C8205_Bedien-Commander_Beschreibung.md, Abschnitt 11.5 (Protokolltabelle); alte Nummern wie 9.2 und 9.8 in den Kommentaren: Umrechnungstabelle am Anfang von Abschnitt 11 dieser Datei.

Aufbau
  * PultPort            Transport: lokaler TCP-Port auf 127.0.0.1 (Server), genau ein Commander, eine JSON-Zeile je Signal (UTF-8, LF),
                        beide Richtungen gleich. Jedes Signal vom Pult traegt folge (aufsteigend), zeit (monotone Uhr, Sekunden) und signal.
                        Kein Signal geht verloren: unbegrenzte Warteschlange und eigener Schreib-Thread; der Absender (Pult, Rechner) wartet nie
                        auf den Empfaenger (AL-03). Ohne verbundenen Commander wird nichts aufgehoben (AL-08); beim Verbinden sendet das Pult
                        von selbst den Gesamtzustand (AF-03).
  * PultSchnittstelle   Logik: meldet Aktions- und Zustandssignale (AS-01 bis AS-03, ZS-01 bis ZS-06), beantwortet Abfragen (AF-01, AF-02)
                        und fuehrt Schaltsignale aus (EI-01, EI-02, EI-06). Alle Bedienungen laufen durch PultSteuerung.klick und loslassen;
                        die Sperren prueft allein das Pult (EI-03).
  * MeldeFlags          dict fuer m.fl, das nur bei geoeffnetem Port eingesetzt wird und jeden Wechsel einer Flag-Lampe meldet (ZS-06).
                        Ohne Port bleibt m.fl ein einfaches dict: kein Mehraufwand in der Befehlsschleife (AL-02).

Sperrenreihenfolge (Verklemmungen vermeiden): PultSteuerung._lock -> PultSchnittstelle._zl -> PultPort._lock. Die Haken des Rechners
(lauf_beginnt, lauf_endet, ea_halt, ea_weiter, schritt_ende) nehmen NIE die Pult-Sperre; gesamtzustand() liest ohne Sperre.
"""
import json
import os
import socket
import threading
import time
import queue

VERSION_PULTPORT = 'PP-007'              # PP-007 (10.12.2026): messung_scharf mit ohne_frist=true (ausdrueckliches MESSUNG:SCHARF des Ablaufs vor dem Laden eines Bandes, dessen POSTCOMMAND das Programm startet): die Messung verfaellt nicht, bis PX kommt. PP-006 (10.12.2026, Aufgabe 158): Geschwindigkeitsmessung eines vom Commander ausdruecklich gestarteten Programms (Signal messung_scharf, Meldung messung; Haken an Anweisung 005 nur waehrend einer Messung). PP-005 (08.12.2026, Aufgabe 066): Schaltsignal sw_tippen (Text am Schreibwerk SWx tippen) und Quittung sw_getippt; sw_anbinden(), sw_takt(). PP-004 (08.12.2026): Abfrage der HW-Check-Register BZ und BR samt Halt (frage_hwcheck, hwcheck_beobachten)
PORT_STANDARD = 8205                   # 9.2: --PULTPORT allein oeffnet Port 8205 (die Nummer der Maschine)
HOST = '127.0.0.1'                     # AL-07: nur vom eigenen Rechner erreichbar

AUS, HOCHLAUF, BETRIEB, AUSLAUF, ENDE = 'aus', 'hochlauf', 'betrieb', 'auslauf', 'ende'      # wie grafik_pult

KANAL = ('K0', 'K1', 'K2', 'K3')
SELEKTOREN = ('SP', 'BS', 'LS', 'SW_umschalt')
# Elemente mit Zustand ohne den Netzschalter (Reihenfolge wie in 9.1) und mit ihm (13 Elemente, ZS-04)
ZUSTANDSELEMENTE = KANAL + SELEKTOREN + ('H', 'R', 'T', 'SW')
ELEMENTE_MIT_ZUSTAND = ('NETZ',) + ZUSTANDSELEMENTE
# Klick-Tasten (9.7): nur senden, nie melden
EINGABETASTEN = ('0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'B', 'D', 'PLUS', 'MINUS', 'KOMMA', 'PUNKT', 'DOPPELPUNKT',
                 'ZR', 'WM', 'IS', 'IB')
KLICKTASTEN = ('E', 'M', 'G', 'UE', 'ST') + EINGABETASTEN
ALLE_ELEMENTE = ELEMENTE_MIT_ZUSTAND + KLICKTASTEN
FLAG_LAMPEN = ('E', 'A', 'T', 'SW', 'K1', 'K2', 'K3', 'FE', 'FUE', 'BS', 'US', 'H')       # ZS-06
GEGENSTELLUNG = {'H': 'R', 'R': 'H', 'T': 'SW', 'SW': 'T'}                                # Wippen: die andere Stellung
# PP-006: Geschwindigkeitsmessung. Der Commander macht die Messung scharf, bevor er einen Sofortbefehl tippt (MKLICK "1...."); das BIS fuehrt den
# Sofortbefehl auf PX aus. Ist er ein Sprung, beginnt die Messung mit dem ersten Befehl am Sprungziel und endet mit dem Ende des Laufs (Halt).
MESS_PX, MESS_PX1 = 0o7755, 0o7756     # BIS: Ausfuehrungszelle des Sofortbefehls und die Stoppzelle dahinter (kein Sprung)
MESS_FRIST = 20000                     # so viele Befehle nach dem Scharfmachen darf es bis PX dauern, sonst verfaellt die Messung still
TICK_S_STANDARD = 104e-6               # eine Wortzeit (grafik_trommel.TICK_S)


def art_aus_grund(grund):
    """ZS-03: Halt-Art aus dem Haltgrund des Interpreters (m.halt_grund) oder aus dem Ende eines Laufs. Taste H und alles Uebrige: 'sonstig'."""
    g = grund or ''
    if g.startswith('Unbedingter Stop'):
        return 'us'
    if g.startswith('Bedingter Stop'):
        return 'bs'
    if g.startswith('Halt wegen Ueberlauf'):
        return 'ueberlauf'
    if g.startswith('Fehler bei Eingabe (FE)'):
        return 'fehler_eingabe'
    if g.startswith('Lochbandleser') or g.startswith('EINGABE_ENDE'):
        return 'eingabe_halt'
    return 'sonstig'


class MeldeFlags(dict):
    """m.fl mit Meldung jedes Wechsels einer Flag-Lampe (ZS-06). Nur bei geoeffnetem Port eingesetzt."""

    def __init__(self, inhalt, bei_wechsel):
        super().__init__(inhalt)
        self._bei_wechsel = bei_wechsel

    def __setitem__(self, schluessel, wert):
        alt = self.get(schluessel)
        dict.__setitem__(self, schluessel, wert)
        if schluessel in FLAG_LAMPEN and bool(alt) != bool(wert):
            self._bei_wechsel(schluessel, bool(wert))


class PultPort:
    """Transport: ein Commander, JSON-Zeilen, Echtzeit, kein Verlust, kein Warten des Absenders."""

    def __init__(self, port, sperre, zustand_fn, bei_befehl):
        self.port = port
        self.sperre = sperre                  # Sperre des Pults: beim Verbinden zuerst nehmen (Reihenfolge Pult -> Port)
        self.zustand_fn = zustand_fn          # liefert die Felder von 'gesamtzustand' (ohne Sperre)
        self.bei_befehl = bei_befehl          # Funktion(dict): eine Zeile vom Commander
        self._lock = threading.Lock()
        self._srv = None
        self._client = None
        self._ausgang = None
        self._folge = 0
        self._t0 = time.monotonic()
        self.gesendet = 0                     # Zaehler fuer Tests
        self.abgewiesen = 0                   # zweite Verbindungen

    def oeffnen(self):
        """Port oeffnen. OSError, wenn belegt oder nicht erlaubt (Aufrufer meldet und endet mit RC_START)."""
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            if os.name != 'nt':                # unter Windows erlaubt SO_REUSEADDR das Mitbenutzen eines belegten Ports: dort nicht setzen
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((HOST, self.port))
            s.listen(1)
        except OSError:
            s.close()
            raise
        self._srv = s
        if self.port == 0:
            self.port = s.getsockname()[1]    # fuer Tests: freien Port waehlen lassen
        threading.Thread(target=self._annehmen, name='pultport-accept', daemon=True).start()

    def schliessen(self):
        s, self._srv = self._srv, None
        if s is not None:
            try:
                s.close()
            except OSError:
                pass
        with self._lock:
            c = self._client
        if c is not None:
            self._trennen(c)

    def verbunden(self):
        return self._client is not None

    def melde(self, signal, **felder):
        """Ein Signal in die Warteschlange (Echtzeit, ohne Warten). Ohne verbundenen Commander geschieht nichts (AL-08)."""
        with self._lock:
            if self._client is None:
                return
            self._roh(signal, felder)

    def _roh(self, signal, felder):
        self._folge += 1
        z = {'folge': self._folge, 'zeit': round(time.monotonic() - self._t0, 4), 'signal': signal}
        z.update(felder)
        self._ausgang.put(json.dumps(z, ensure_ascii=False, separators=(',', ':')))

    # ---------------------------------------------------------------- Threads
    def _annehmen(self):
        srv = self._srv
        while srv is not None and self._srv is srv:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            try:
                c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError:
                pass
            with self.sperre:                  # Reihenfolge Pult -> Port: der Gesamtzustand ist die erste Zeile
                with self._lock:
                    if self._client is not None:
                        self.abgewiesen += 1
                        try:
                            c.close()          # genau ein Commander: die zweite Verbindung wird abgewiesen
                        except OSError:
                            pass
                        continue
                    q = queue.SimpleQueue()
                    self._client, self._ausgang = c, q
                    threading.Thread(target=self._schreiben, args=(c, q), name='pultport-out', daemon=True).start()
                    threading.Thread(target=self._lesen, args=(c,), name='pultport-in', daemon=True).start()
                    self._roh('gesamtzustand', self.zustand_fn())      # AF-03

    def _schreiben(self, c, q):
        while True:
            zeile = q.get()
            if zeile is None:
                return
            try:
                c.sendall((zeile + '\n').encode('utf-8'))
                self.gesendet += 1
            except OSError:
                self._trennen(c)
                return

    def _lesen(self, c):
        try:
            with c.makefile('rb') as f:
                for roh in f:
                    try:
                        d = json.loads(roh.decode('utf-8'))
                    except (ValueError, UnicodeDecodeError):
                        continue               # keine Abweisung, keine Antwort (AL-08)
                    if isinstance(d, dict):
                        try:
                            self.bei_befehl(d)
                        except Exception:      # ein Fehler in einem Befehl darf die Verbindung nicht beenden
                            pass
        except OSError:
            pass
        self._trennen(c)

    def _trennen(self, c):
        with self._lock:
            if self._client is c:
                self._client = None
                q, self._ausgang = self._ausgang, None
                if q is not None:
                    q.put(None)
        for f in (lambda: c.shutdown(socket.SHUT_RDWR), c.close):   # shutdown zuerst: der Lese-Thread haelt ein makefile, close() allein
            try:                                                    # gibt die Verbindung nicht frei, der Commander saehe kein EOF (AL-08)
                f()
            except OSError:
                pass


class PultSchnittstelle:
    """Logik der Signalschnittstelle. pult: PultSteuerung, rechner: c8205_grafik.Rechner (oder None)."""

    def __init__(self, pult, rechner, port=PORT_STANDARD):
        self.p = pult
        self.r = rechner
        self.port = PultPort(port, pult._lock, self.gesamtzustand, self.befehl)
        self._zl = threading.RLock()          # Zustand lauf/halt und Meldungsreihenfolge des Rechner-Threads
        self.laeuft = False
        self.halt = {'art': 'sonstig'} if pult.netz == BETRIEB else None
        self._puffer = None                   # Meldungen der Zustandssignale, die erst nach dem Aktionssignal gehen (innerhalb von klick)
        self._stellung = self._stellung_jetzt()
        self._bedienbar = self._bedienbar_jetzt()
        self._hw_beobachtet = False
        self.sw = None                        # PP-005: SwEingabe des Schreibwerks 1 (die des SW-Fensters oder die fensterlose), vom Aufrufer mit sw_anbinden gesetzt
        self._sw_auftraege = []               # PP-005: Auftraege [text, naechste Stelle, Zeichen schon gesendet]; der Lese-Thread legt nur ab, sw_takt() spielt zu
        self._sw_lock = threading.Lock()
        self._mess = None                     # PP-006: laufende Messung (dict) oder None
        self._mess_orig = None                # PP-006: exec_node des Rechners vor dem Haken (nur waehrend einer Messung umhuellt)

    def oeffnen(self):
        self.port.oeffnen()

    def schliessen(self):
        self.port.schliessen()

    def einhaengen(self):
        """Haken setzen: Pult und Rechner melden an diese Schnittstelle; m.fl meldet jeden Wechsel einer Flag-Lampe (ZS-06)."""
        self.p.schnittstelle = self
        if self.r is not None:
            self.r.schnittstelle = self
            self.r.m.fl = MeldeFlags(self.r.m.fl, self._lampe_gewechselt)

    # ---------------------------------------------------------------- Zustand
    def _stellung_jetzt(self):
        return {n: (n in self.p.rastet) for n in ZUSTANDSELEMENTE}

    def _bedienbar_jetzt(self):
        n = self.p.netz
        if n in (AUS, HOCHLAUF):
            return {e: e == 'NETZ' for e in ELEMENTE_MIT_ZUSTAND}
        if n != BETRIEB:                      # Auslauf (und Ende): keines
            return {e: False for e in ELEMENTE_MIT_ZUSTAND}
        r = 'R' in self.p.rastet
        return {e: not (r and e in ('T', 'SW')) for e in ELEMENTE_MIT_ZUSTAND}

    def _lampen_jetzt(self):
        fl = self.r.m.fl if self.r is not None else {}
        return {n: bool(fl.get(n, 0)) for n in FLAG_LAMPEN}

    def gesamtzustand(self):
        """AF-01 / AF-03: die Felder des Signals 'gesamtzustand'. Ohne Sperre (siehe Kopf)."""
        halt = self.halt
        return dict(netz=self.p.netz, lauf=self.laeuft,
                    halt=(dict(halt) if (halt and self.p.netz == BETRIEB and not self.laeuft) else None),
                    bedienbar=self._bedienbar_jetzt(), stellung=self._stellung_jetzt(), lampen=self._lampen_jetzt())

    # ---------------------------------------------------------------- Meldungen des Pults
    def _zs(self, signal, **felder):
        if self._puffer is not None:
            self._puffer.append((signal, felder))
        else:
            self.port.melde(signal, **felder)

    def netz_geaendert(self, neu):
        """Haken im Setter von PultSteuerung.netz (ZS-01), unter der Pult-Sperre."""
        with self._zl:
            if neu == BETRIEB:
                self.laeuft = False
                self.halt = {'art': 'sonstig'}          # nicht festgelegt (9.1): kein Signal 'halt'; gesamtzustand nennt 'sonstig'
            elif neu != BETRIEB:
                self.halt = None
            if neu != ENDE:
                self._zs('netz', zustand=neu)
        self._bedienbar_pruefen()

    def _bedienbar_pruefen(self):
        neu = self._bedienbar_jetzt()
        if neu != self._bedienbar:
            self._bedienbar = neu
            self._zs('bedienbar', elemente=neu)

    def _stellung_pruefen(self):
        """ZS-05: jeder Wechsel eines Elements ein eigenes Signal; zuerst das geloeste (ein false), dann das eingerastete (ein true)."""
        neu = self._stellung_jetzt()
        wechsel = [(n, neu[n]) for n in ZUSTANDSELEMENTE if neu[n] != self._stellung[n]]
        self._stellung = neu
        for n, ein in sorted(wechsel, key=lambda x: x[1]):
            self._zs('stellung', element=n, ein=ein)

    def pruefe(self):
        """Nach einer Aenderung am Pult ausserhalb von klick (zum Beispiel in einem Test)."""
        self._stellung_pruefen()
        self._bedienbar_pruefen()

    def vor_klick(self, taste):
        """Vor PultSteuerung._klick (unter der Pult-Sperre): Zustand merken, Grund einer moeglichen Abweisung bestimmen (Reihenfolge der Tabelle 9.1)."""
        self._puffer = []
        if taste == 'NETZ':
            return {'netz': self.p.netz}
        if taste not in ZUSTANDSELEMENTE:
            return None
        n, grund = self.p.netz, None
        if n == AUS:
            grund = 'rechner_aus'
        elif n == HOCHLAUF:
            grund = 'hochlauf'
        elif n != BETRIEB:
            grund = 'auslauf'
        else:
            if taste == 'R' and self.p.halter:
                grund = 'R_bei_M_gehalten'         # auch bei Halter E (Umschalt+Klick am Pult): dieselbe Sperre
            elif taste in ('T', 'SW') and 'R' in self.p.rastet:
                grund = 'bei_R_gesperrt'
            elif (taste in ('H', 'R', 'T', 'SW') or taste in KANAL) and taste in self.p.rastet:
                grund = 'schon_in_stellung'
        return {'grund': grund}

    def nach_klick(self, taste, ok, ctx):
        """Nach PultSteuerung._klick (unter der Pult-Sperre): zuerst das Aktionssignal, dann die Zustandssignale."""
        puffer, self._puffer = self._puffer or [], None
        if ctx is not None and taste == 'NETZ':
            vor = ctx['netz']
            name = 'netz_aus' if vor in (HOCHLAUF, BETRIEB) else 'netz_ein'
            if ok:
                self.port.melde(name, wirkt=True)
            else:
                self.port.melde(name, wirkt=False, grund='auslauf')
        elif ctx is not None:
            grund = ctx['grund']
            wirkt = bool(ok) and grund is None
            d = dict(element=taste, wirkt=wirkt)
            if not wirkt:
                d['grund'] = grund or 'schon_in_stellung'
            self.port.melde('taste_gedrueckt', **d)
        for signal, felder in puffer:
            self.port.melde(signal, **felder)
        if ctx is not None and taste != 'NETZ':
            self._stellung_pruefen_direkt()
            self._bedienbar_pruefen_direkt()

    def _stellung_pruefen_direkt(self):
        puffer, self._puffer = self._puffer, None
        self._stellung_pruefen()
        self._puffer = puffer

    def _bedienbar_pruefen_direkt(self):
        self._bedienbar_pruefen()

    # ---------------------------------------------------------------- Meldungen des Rechners (aus dem Rechner-Thread, nie mit der Pult-Sperre)
    def _lampe_gewechselt(self, name, ein):
        self.port.melde('lampen', lampe=name, ein=ein)

    def _adresse(self):
        """Adresse des wartenden Befehls: BZ steht nach dem Holen auf Adresse + 1 (Annahme, im Test mit einem Programm geprueft)."""
        return '%04o' % (((self.r.m.BZ - 1) if self.r is not None else 0) & 0o7777)

    def _halt_setzen(self, neu):
        """Halt-Art setzen und melden, wenn sie sich aendert (nur im Betrieb)."""
        if neu != self.halt:
            self.halt = neu
            if self.p.netz == BETRIEB:
                self.port.melde('halt', **neu)

    def lauf_beginnt(self):
        with self._zl:
            if not self.laeuft:
                self.laeuft = True
                self.halt = None
                self.port.melde('lauf', laeuft=True)

    def lauf_endet(self, grund):
        """Ende von Rechner.lauf: der Rechner haelt (zuerst lauf false, dann halt, 9.1)."""
        self._messung_ende(grund)
        with self._zl:
            if self.laeuft:
                self.laeuft = False
                self.port.melde('lauf', laeuft=False)
            art = art_aus_grund(grund)
            neu = {'art': art}
            if art == 'eingabe_halt':
                neu['adresse'] = self._adresse()
            self._halt_setzen(neu)

    def ea_halt(self, eingabe=True):
        """Der Rechner wartet an einem Ein- oder Ausgabebefehl (Eingabe-Halt mit Adresse; ein Ausgabe-Halt zaehlt als sonstiger Halt)."""
        with self._zl:
            if self.laeuft:
                self.laeuft = False
                self.port.melde('lauf', laeuft=False)
            self._halt_setzen({'art': 'eingabe_halt', 'adresse': self._adresse()} if eingabe else {'art': 'sonstig'})

    def ea_weiter(self):
        """Der Rechner rechnet nach einem E/A-Halt weiter (nur innerhalb eines Laufs; im Einzelschritt endet der Halt mit schritt_ende)."""
        with self._zl:
            if self.r is not None and getattr(self.r, 'laeuft', False) and not self.laeuft:
                self.laeuft = True
                self.halt = None
                self.port.melde('lauf', laeuft=True)

    def schritt_ende(self, grund=''):
        """Ein Einzelschritt (Taste E) ist zu Ende: Halt, sonstig oder die Art aus dem Haltgrund (US, BS, Ueberlauf, FE)."""
        with self._zl:
            art = art_aus_grund(grund)
            neu = {'art': art if art != 'eingabe_halt' else 'sonstig'}
            self._halt_setzen(neu)

    # ---------------------------------------------------------------- Text am Schreibwerk (PP-005, Aufgabe 066)
    def sw_anbinden(self, eingabe):
        """Die SwEingabe des Schreibwerks 1 anbinden (Fensterbetrieb: sw_fenster.eingabe; --VIRTUELLPULT: eine SwEingabe ohne Fenster)."""
        self.sw = eingabe

    def _sw_annehmen(self, d):
        """Signal sw_tippen {sw, text} (Lese-Thread, ohne Pult-Sperre): der Text wird nur abgelegt, sw_takt() spielt ihn zu. Z. Z. gibt es nur SW1:
        jede andere Nummer weist GRAFIK mit der Quittung sw_getippt (ok false, grund kein_sw) ab. Ein Eintrag ohne Text oder ohne ganze Nummer bleibt ohne Antwort (AL-08)."""
        sw, text = d.get('sw'), d.get('text')
        if not isinstance(text, str) or isinstance(sw, bool) or not isinstance(sw, int):
            return
        if sw != 1 or self.sw is None:
            self.port.melde('sw_getippt', sw=sw, ok=False, grund='kein_sw')
            return
        with self._sw_lock:
            self._sw_auftraege.append([text, 0, False])

    def sw_takt(self):
        """Im Takt (SW-Fenster: 40 ms im Tk-Thread; --VIRTUELLPULT: fensterloser Takt): den vordersten Auftrag Zeichen fuer Zeichen an die SwEingabe geben
        (tippen mit abstand 0: ein Zeichen in der anderen Lage geht als Paar Umschaltzeichen und Zeichen ohne Wartezeit) und, wenn der Rechner das letzte
        Zeichen angenommen hat (nichts mehr im Puffer der SwEingabe), die Quittung sw_getippt {sw, ok true} melden. Zeichen, die im R300-Code nicht
        vorkommen, werden kommentarlos uebergangen. Kann der Text nicht ankommen, meldet die Quittung ok false mit grund: nicht_k0_sw (K0 mit Wippe SW
        nicht angewaehlt), angehalten (Halt ohne Eingabebefehl 011), kanal_gewechselt (der Puffer wurde bei Kanalwechsel verworfen). Ist der Puffer
        voll, geht es im naechsten Takt weiter. Ohne verbundenen Commander werden die Auftraege verworfen."""
        e = self.sw
        if e is None:
            return
        try:
            erg = e.liefern()                           # Puffer weitergeben; bei Kanalwechsel verwerfen ('verworfen')
            with self._sw_lock:
                if not self._sw_auftraege:
                    return
                if not self.port.verbunden():
                    del self._sw_auftraege[:]
                    return
                auftrag = self._sw_auftraege[0]
            text = auftrag[0]
            ende = None                                 # None = weiter; sonst (ok, grund)
            if erg == 'verworfen' and auftrag[2]:
                ende = (False, 'kanal_gewechselt')
            elif auftrag[1] < len(text):
                ergebnis = e.tippen(text[auftrag[1]], abstand=0.0)
                if ergebnis in ('geliefert', 'folgt', 'vorgemerkt', 'verworfen'):
                    auftrag[1] += 1
                    auftrag[2] = auftrag[2] or ergebnis != 'verworfen'
                elif ergebnis == 'blockiert':
                    ende = (False, 'nicht_k0_sw')
                elif ergebnis == 'angehalten':
                    ende = (False, 'angehalten')
                # 'voll': dasselbe Zeichen im naechsten Takt noch einmal
            if ende is None and auftrag[1] >= len(text) and e.ausstehend() == 0:
                ende = (True, None)
            if ende is not None:
                with self._sw_lock:
                    if self._sw_auftraege and self._sw_auftraege[0] is auftrag:
                        del self._sw_auftraege[0]
                self.port.melde('sw_getippt', sw=1, ok=ende[0], grund=ende[1])
        except Exception:
            import traceback
            traceback.print_exc()

    # ---------------------------------------------------------------- Abfragen (AF-01, AF-02)
    def _antwort_gesamt(self):
        self.port.melde('gesamtzustand', **self.gesamtzustand())

    def _antwort_element(self, d):
        el, la = d.get('element'), d.get('lampe')
        if (el is None) == (la is None):
            return                                     # genau eines von beiden
        if la is not None:
            if la in FLAG_LAMPEN:
                self.port.melde('elementzustand', lampe=la, ein=self._lampen_jetzt()[la])
            return
        if el == 'NETZ':
            self.port.melde('elementzustand', element='NETZ', zustand=self.p.netz, bedienbar=self._bedienbar_jetzt()['NETZ'])
        elif el in ZUSTANDSELEMENTE:
            self.port.melde('elementzustand', element=el, ein=self._stellung_jetzt()[el], bedienbar=self._bedienbar_jetzt()[el])
        # ohne Zustand (Klick-Taste, unbekannter Name): keine Antwort, keine Abweisung (9.1, 9.7)

    # ---------------------------------------------------------------- Geschwindigkeitsmessung (PP-006, Aufgabe 158)
    def _messung_scharf(self, ohne_frist=False):
        """Signal messung_scharf: die naechste Ausfuehrung von PX (7755) beobachten. Haken an Anweisung 005 (Befehl holen), nur bis die Messung endet
        oder verfaellt; ohne Messung kein Mehraufwand in der Befehlsschleife (AL-02)."""
        r = self.r
        if r is None:
            return
        self._mess = {'zustand': 'scharf', 'frist': None if ohne_frist else MESS_FRIST}     # PP-007: ohne_frist = bis PX warten, so lange es dauert
        if self._mess_orig is not None:
            return
        holen = {nr for nr, n in r.graph.items() if n['typ'] == 'Anweisung' and n['anw'] == 5}
        orig = r.exec_node
        m = r.m

        def exec_node_mess(node):
            if node in holen:
                self._messung_holen(m)
            return orig(node)
        self._mess_orig = (orig, exec_node_mess)
        r.exec_node = exec_node_mess

    def _messung_haken_weg(self):
        if self._mess_orig is not None and self.r is not None:
            orig, haken = self._mess_orig
            if self.r.exec_node is haken:
                self.r.exec_node = orig
            self._mess_orig = None

    def _messung_holen(self, m):
        """Vor jeder Anweisung 005 (Rechner-Thread): Adresse wie a005 (Sektorvariation beachtet)."""
        z = self._mess
        if z is None:
            return
        if z['zustand'] == 'laeuft':
            z['n'] += 1
            return
        adr = (((m.AR & ~0o37) | m.x_sek) if getattr(m, 'x_fetch', False) else m.AR) & 0o7777
        if z['zustand'] == 'scharf':
            if adr == MESS_PX:
                z['zustand'] = 'px'
            elif z['frist'] is not None:
                z['frist'] -= 1
                if z['frist'] <= 0:              # kein Sofortbefehl ausgefuehrt (z. B. Eingabe fuer ein laufendes Programm): still verwerfen
                    self._mess = None
            return
        if adr == MESS_PX1:                      # der Sofortbefehl war kein Sprung: kein Programmstart, keine Messung
            self._mess = None
            return
        t = self.r.trommel
        z.update(zustand='laeuft', ab=adr, n=1, w0=time.monotonic(),
                 vt0=getattr(t, 'vt', None) if getattr(t, 'zeitmodell', 'alt') != 'alt' else None)

    def _messung_ende(self, grund):
        """Ende des Laufs: Ergebnis melden (Signal messung), Haken entfernen. Im Zustand scharf bleibt die Messung bestehen (Halt beim Tippen)."""
        z = self._mess
        if z is None or z['zustand'] != 'laeuft':
            return
        self._mess = None
        self._messung_haken_weg()
        t = self.r.trommel
        wand = time.monotonic() - z['w0']
        tz = None
        if z['vt0'] is not None:
            import sys
            tick = getattr(sys.modules.get(type(t).__module__), 'TICK_S', TICK_S_STANDARD)
            tz = (t.vt - z['vt0']) * tick
        self.port.melde('messung', ab='%04o' % z['ab'], befehle=z['n'], trommelzeit_s=tz, wanduhr_s=wand,
                        zeitmodell=getattr(t, 'zeitmodell', 'alt'), ende=art_aus_grund(grund), grund=grund or '')

    # ---------------------------------------------------------------- HW-Check-Register (BZ, BR) und Halt
    def _hw_beobachten(self):
        """Der Commander kuendigt an, dass er die Register liest: Stand an jeder Befehlsgrenze veroeffentlichen wie bei --HWCHECK. Erst dann
        entsteht Mehraufwand in der Befehlsschleife (AL-02); mit offenem HW-Check-Fenster haengt der Beobachter schon (r.m.hw_stand)."""
        r = self.r
        if r is None or self._hw_beobachtet:
            return
        self._hw_beobachtet = True
        if getattr(r.m, 'hw_stand', None) is None:
            alt = r.beobachter_befehl
            r.beobachter_befehl = lambda rr, _a=alt: (_a(rr) if _a else None, rr.hw_befehlsgrenze(rr))[0]

    def _antwort_hwcheck(self):
        """Signal 'hwcheck': BZ und BR wie in den Zeilen des HW-Check-Fensters (Rechner.hw_stand), dazu lauf und halt wie im Gesamtzustand.
        Keine Haltpruefung: stimmig sind die Werte nur im Halt. Ausserhalb des Betriebs sind bz und br None."""
        r = self.r
        satz = None
        if r is not None and self.p.netz == BETRIEB:
            ende = time.monotonic() + 0.5           # eben geklickte Tasten (zum Beispiel E) erst abarbeiten lassen
            while time.monotonic() < ende and (r._ereignisse or (r._schritt and (self.halt or {}).get('art') != 'eingabe_halt')):
                time.sleep(0.002)
            frei = r._sperre.acquire(timeout=0.2)   # im Halt sicher den frischen Stand bilden (hw_stand nimmt die Sperre nur ohne Warten)
            try:
                satz = r.hw_stand() or r._hw_bilden(False)
            finally:
                if frei:
                    r._sperre.release()
        z = self.gesamtzustand()
        self.port.melde('hwcheck', bz=None if satz is None else '%04o' % satz[0],
                        br=None if satz is None else '%04o%03o' % (satz[1], satz[2]), lauf=z['lauf'], halt=z['halt'])

    # ---------------------------------------------------------------- Eingang (EI-01, EI-02, EI-06)
    def befehl(self, d):
        """Eine Zeile vom Commander (Reader-Thread). Unbekanntes bleibt ohne Antwort (AL-08)."""
        sig = d.get('signal')
        el = d.get('element')
        jetzt = time.monotonic()
        if sig == 'hwcheck_beobachten':            # ohne Pult-Sperre: beruehrt nur den Rechner
            self._hw_beobachten()
            return
        if sig == 'messung_scharf':                # PP-006: ohne Pult-Sperre, beruehrt nur den Rechner
            self._messung_scharf(bool(d.get('ohne_frist')))
            return
        if sig == 'sw_tippen':                     # PP-005: ohne Pult-Sperre, der Text wird nur abgelegt
            self._sw_annehmen(d)
            return
        if sig == 'frage_hwcheck':                 # ohne Pult-Sperre: das Warten auf den Rechner darf das Pult nicht anhalten
            self._antwort_hwcheck()
            return
        with self.p._lock:
            if sig == 'frage_gesamt':
                self._antwort_gesamt()
            elif sig == 'frage_element':
                self._antwort_element(d)
            elif sig == 'klicken' and el in ALLE_ELEMENTE:
                self._klicken(el, jetzt)
            elif sig == 'druecken' and el == 'M':
                if 'M' not in self.p.halter:
                    self.p.klick('M', jetzt, umschalt=True)       # M+: gehalten wie mit Umschalt+Klick (dieselbe Sperre fuer R)
            elif sig == 'loslassen' and el == 'M':
                if 'M' in self.p.halter:
                    self.p.klick('M', jetzt, umschalt=True)       # M-
            elif sig == 'netz_schalten' and isinstance(d.get('ein'), bool):
                self._netz_schalten(d['ein'], jetzt)
            elif sig == 'setze' and el in ELEMENTE_MIT_ZUSTAND and isinstance(d.get('ein'), bool):
                self._setze(el, d['ein'], jetzt)

    def _klicken(self, el, jetzt):
        self.p.klick(el, jetzt)
        if el in ('E', 'M'):                               # ein Anschlag: Druecken (E+/M+) und gleich Loslassen (E-/M-), kein Haltezustand
            self.p.loslassen(el, jetzt)

    def _netz_schalten(self, ein, jetzt):
        n = self.p.netz
        name = 'netz_ein' if ein else 'netz_aus'
        if n == AUSLAUF:
            self.port.melde(name, wirkt=False, grund='auslauf')
        elif n == ENDE:
            return
        elif (n in (HOCHLAUF, BETRIEB)) == ein:
            self.port.melde(name, wirkt=False, grund='schon_in_stellung')
        else:
            self.p.klick('NETZ', jetzt)

    def _setze(self, el, ein, jetzt):
        """EI-06: wie ein klicken, das den Zielzustand herbeifuehrt; steht das Element schon so, geschieht nichts."""
        p = self.p
        if el == 'NETZ':
            n = p.netz
            if n == AUSLAUF and ein:
                p.klick('NETZ', jetzt)                     # Abweisung 'auslauf' meldet klick
            elif n in (AUS, HOCHLAUF, BETRIEB) and (n in (HOCHLAUF, BETRIEB)) != ein:
                p.klick('NETZ', jetzt)
        elif el in SELEKTOREN:
            if (el in p.rastet) != ein:
                p.klick(el, jetzt)
        elif el in KANAL:
            if ein and el not in p.rastet:
                p.klick(el, jetzt)                          # wechselseitig: ein Kanal laesst sich nur anwaehlen, nicht loesen
        else:                                               # Wippen H-R und T-SW: ein false = die andere Stellung
            ziel = el if ein else GEGENSTELLUNG[el]
            if ziel not in p.rastet:
                p.klick(ziel, jetzt)
