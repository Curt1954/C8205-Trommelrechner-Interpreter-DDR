# bedienfolgen.inc - gemeinsame Makros der Commander-Ablaeufe: wiederkehrende Bedienfolgen am Pult, einmal festgehalten; Version 0.01-002
# Erstfassung 0.01-001 (08.12.2026, Anweisung des Inhabers "2x ja mache es": die vorhandenen Ablaeufe auf das Makro umstellen; Mini-Tests bleiben unveraendert).
# Aenderung 0.01-002 (09.12.2026, Anweisung des Inhabers "mache alle fertig"): nur die Zeile "Benutzt von" nachgezogen (neue Ablaeufe bis-laden_nim21_bedienbar, sinusfunktion_zeichnen und sinusfunktion_zeichnen_ausgabe, dazu die zwei sw_klick-Tests); die Makros sind unveraendert.
# Einbinden im Ablauf vor dem ersten RUFE: in Commanderablaeufe/ mit EINBINDEN:bedienfolgen.inc, in Commanderablaeufe_fuer_Tests/ mit EINBINDEN:../bedienfolgen.inc
#   (ein relativer Pfad gilt ab dem Ordner des Ablaufs, Commander-Beschreibung 3.9). Die Datei definiert nur Makros und fuehrt selbst nichts aus.
# Jedes Makro setzt genau die Zeilen ein, die vorher einzeln im Ablauf standen (Pruefung: die Ablaeufe ergeben vor und nach der Umstellung dieselben Anweisungen).
# Benutzt von: bis-laden_namen_raten_bedienbar, bis-laden_nim21_bedienbar, anschlusszellentest-BIS, anschlusszellentest-BIS_sw_klick, gk_ausgabe_sw_klick (BIS_NEUSTART, UEBERGABE_SW),
#   sinusfunktion_zeichnen, sinusfunktion_zeichnen_ausgabe (BIS_NEUSTART), bst2_2_nach_b25_satztest (BIS_NEUSTART_K1), bst2_5_d2_test (BAND_LADEN_STOPP).
#
# BIS_NEUSTART: BIS ueber die Tastatur neu starten (H G K0 R, Stellung T, ohne SW) und auf den Eingabe-Halt warten (E EIN).
#   Danach tippt der Ablauf die Leitadresse oder den Startbefehl (MKLICK) und prueft bei Bedarf selbst, ob E wirklich EIN ist (ABBRUCH).
MAKRO:BIS_NEUSTART
KLICK:H
KLICK:G
KLICK:K0
KLICK:R
WARTENBIS:FLAGTEST:E=EIN WEILE=120 MAX=5000
MAKROENDE
#
# BIS_NEUSTART_K1: BIS mit Leser 1 neu starten (H G K1 R), fuer ein Band mit Leitadresse im Band; nichts tippen, gewartet wird im Ablauf auf Bedingungen
#   (CLAUDE.md: "Wartevorgang bei einem Band mit Leitadresse im Band: H G K1 R"). Das Band liegt schon im Leser, das BIS steht vorher im Stopp (Falle 5).
MAKRO:BIS_NEUSTART_K1
KLICK:H
KLICK:G
KLICK:K1
KLICK:R
MAKROENDE
#
# UEBERGABE_SW: Uebergabe an den Spieler oder Bediener am Ende eines Standard-Ablaufs (Regel 15): H, dann SW (nur bei H bedienbar), dann R;
#   der wartende Eingabebefehl liest danach aus dem SW-Fenster.
MAKRO:UEBERGABE_SW
KLICK:H
WARTEN:300
KLICK:K0
KLICK:SW
KLICK:R
MAKROENDE
#
# BAND_LADEN_STOPP leitadresse: ein Band, das schon in Leser 1 liegt, ueber das BIS laden, wenn es im Stopp endet (Baustein mit Hilfscode, Band mit
#   Sofortbefehl): Neustart (H G K0 R), Leitadresse tippen (Angabe mit Punkt, z. B. 210000.), Eingabe-Halt abwarten (MAX=2000), Bandpause <BANDPAUSE>
#   (Name des Ablaufs), US=AUS (der Stopp der vorigen Runde zaehlt nicht), K1, Ende im Stopp abwarten (US EIN). Das Band liegt vorher im Leser, das BIS
#   steht vorher im Stopp oder GRAFIK ist eben gestartet, K1 ist also nicht angewaehlt (Falle 5).
MAKRO:BAND_LADEN_STOPP leitadresse
KLICK:H
KLICK:G
KLICK:K0
KLICK:R
MKLICK:"<leitadresse>"
WARTENBIS:FLAGTEST:E=EIN WEILE=120 MAX=2000
WARTEN:<BANDPAUSE>
WARTENBIS:FLAGTEST:US=AUS
KLICK:K1
WARTENBIS:FLAGTEST:US=EIN WEILE=120
MAKROENDE
