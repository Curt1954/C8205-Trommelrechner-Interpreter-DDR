; precom_datei.asm - leeres Programm (nur start und end): der Lochstreifen .obj enthaelt allein die Werte der Datei precom_datei.precom
; Zweck: Test der Dateiform ;#PRECOMMAND <Datei> (c82ass ab 1.03-021, Doku 3.1e) ueber das BIS: die zehn Werte sind Kennzeichen 20 bis 29 (Adresseneingabe),
;   fuehrt ein BIS mit Ausfuehrung der Kennzeichen 20 bis 29 beim Laden aus. Das BIS-Minimalprogramm (Claude/BIS-Minimalprogramm) kann das nicht; der fruehere Test ueber v7 ist mit v7 entfallen, es bleibt der Streifen aus dem Assembler.
; Der Streifen lautet 201000.211100.221200.231300.241400.251500.261600.271700.281100.291101./ (das Programm selbst hat kein Wort).
;#PRECOMMAND precom_datei.precom
                start                        ; Zaehlung beginnt bei 0000
ende:           end
