; bst4_4_test.asm - Test des BIS-Bausteins B 4.4 (Fk-Ausgabe Variante I, Externbefehl +44VN, Ansprungzelle 7557); Testprogramm nach Handbuch 3, T1 bis T6
; Eigenes Testprogramm (T2), BIS-Objektcode ab Leitadresse 02000 (T5), kein Teil des Bausteinbandes. Der Baustein steht vorher auf der MP-Trommel (T3, T4: Leitadresse 0400).
;#MACRODATEI1=../../BIS-Bausteine/macro_bis_bausteine.macro
;#TESTBASIS 02000 haupt
;#TROMMELDATEI Assembler/Claude/bst4_4_test/trommel_mp_b44.txt
;#POSTCOMMAND=11"haupt"000.
;--stanzer1 Assembler/Claude/bst4_4_test/bst4_4_test_stanzer_ist.txt
; Die Trommel mit B 4.4 (MP + Baustein auf 0400) baut bash Assembler/BIS-Bausteine/Bst4.4/bst4_4_test_trommel.sh; Soll der Stanzerausgabe: bst4_4_test_stanzer_soll.txt
; Ablauf: Kanal K1 (Stanzer 1) anwaehlen, 23 Faelle: R1 := Zahl (Wort = 2 * Z), Aufruf +44VN mit V und N, danach WRZL; am Ende Stopp.
; Soll je Fall (x = Leerschritt), von Hand aus den Ziffern d9 bis d0 hergeleitet; die Stanzerzeilen daraus nach Kodetabelle 1 (Ausgabe-Adresse):
; Fall 01: Z = -34715000, V = 3, N = 2  ->  xx3,47-
; Fall 02: Z = -34715000, V = 2, N = 1  ->  x0,3-
; Fall 03: Z = 241036000, V = 3, N = 4  ->  x24,1036x
; Fall 04: Z = 0, V = 1, N = 0  ->  0x
; Fall 05: Z = 0, V = 3, N = 0  ->  xx0x
; Fall 06: Z = 0, V = 3, N = 2  ->  xx0,00x
; Fall 07: Z = 0, V = 0, N = 0  ->  x
; Fall 08: Z = 7, V = 0, N = 0  ->  x
; Fall 09: Z = 1234567890, V = 0, N = 3  ->  ,123x
; Fall 10: Z = 2147483647, V = 10, N = 0  ->  2147483647x
; Fall 11: Z = -2147483647, V = 10, N = 0  ->  2147483647-
; Fall 12: Z = 2147483647, V = 5, N = 5  ->  21474,83647x
; Fall 13: Z = -5, V = 10, N = 0  ->  xxxxxxxxx5-
; Fall 14: Z = 123, V = 6, N = 6  ->  xxxxx0,012300x
; Fall 15: Z = 100200300, V = 9, N = 0  ->  x10020030x
; Fall 16: Z = -100200300, V = 4, N = 5  ->  x100,20030-
; Fall 17: Z = 5, V = 0, N = 2  ->  ,00x
; Fall 18: Z = 1000000000, V = 10, N = 0  ->  1000000000x
; Fall 19: Z = -1, V = 1, N = 1  ->  0,0-
; Fall 20: Z = 99, V = 10, N = 0  ->  xxxxxxxx99x
; Fall 21: Z = 1000001, V = 10, N = 0  ->  xxx1000001x
; Fall 22: Z = 2000000000, V = 1, N = 9  ->  2,000000000x
; Fall 23: Z = 123789000, V = 2, N = 2  ->  x1,23x
;#PRUEFE-START
; BZ=2136 US=1   # Stopp ende (Rel 0135, ab 02000): Lauf bis zum Ende
; --pruefe-stanzer1 bst4_4_test_stanzer_soll.txt
;#PRUEFE-ENDE
a_k1:     abs     04600           ; Kanalanwahl K1 (Leser 1 oder Stanzer 1)
          start
; ==========================================================
;   RELATIVE START-ADRESSE DES HAUPTPROGRAMMS:  0000
;   BIS: Leitadresse 21 2000 .   Start: 11 0000 000 . (K2 = 1: das BIS addiert die Leitadresse, Sprung auf 02000)
; ==========================================================
haupt:    030     a_k1            ; Stanzer 1 anwaehlen (K1)
          BST_FK_AUS_I z01 3 2      ; Fall 01: +44VN mit V = 3, N = 2, Zahl aus z01
          dz      $wrzl           ; WRZL nach Fall 01
          BST_FK_AUS_I z02 2 1      ; Fall 02: +44VN mit V = 2, N = 1, Zahl aus z02
          dz      $wrzl           ; WRZL nach Fall 02
          BST_FK_AUS_I z03 3 4      ; Fall 03: +44VN mit V = 3, N = 4, Zahl aus z03
          dz      $wrzl           ; WRZL nach Fall 03
          BST_FK_AUS_I z04 1 0      ; Fall 04: +44VN mit V = 1, N = 0, Zahl aus z04
          dz      $wrzl           ; WRZL nach Fall 04
          BST_FK_AUS_I z05 3 0      ; Fall 05: +44VN mit V = 3, N = 0, Zahl aus z05
          dz      $wrzl           ; WRZL nach Fall 05
          BST_FK_AUS_I z06 3 2      ; Fall 06: +44VN mit V = 3, N = 2, Zahl aus z06
          dz      $wrzl           ; WRZL nach Fall 06
          BST_FK_AUS_I z07 0 0      ; Fall 07: +44VN mit V = 0, N = 0, Zahl aus z07
          dz      $wrzl           ; WRZL nach Fall 07
          BST_FK_AUS_I z08 0 0      ; Fall 08: +44VN mit V = 0, N = 0, Zahl aus z08
          dz      $wrzl           ; WRZL nach Fall 08
          BST_FK_AUS_I z09 0 3      ; Fall 09: +44VN mit V = 0, N = 3, Zahl aus z09
          dz      $wrzl           ; WRZL nach Fall 09
          BST_FK_AUS_I z10 10 0      ; Fall 10: +44VN mit V = 10, N = 0, Zahl aus z10
          dz      $wrzl           ; WRZL nach Fall 10
          BST_FK_AUS_I z11 10 0      ; Fall 11: +44VN mit V = 10, N = 0, Zahl aus z11
          dz      $wrzl           ; WRZL nach Fall 11
          BST_FK_AUS_I z12 5 5      ; Fall 12: +44VN mit V = 5, N = 5, Zahl aus z12
          dz      $wrzl           ; WRZL nach Fall 12
          BST_FK_AUS_I z13 10 0      ; Fall 13: +44VN mit V = 10, N = 0, Zahl aus z13
          dz      $wrzl           ; WRZL nach Fall 13
          BST_FK_AUS_I z14 6 6      ; Fall 14: +44VN mit V = 6, N = 6, Zahl aus z14
          dz      $wrzl           ; WRZL nach Fall 14
          BST_FK_AUS_I z15 9 0      ; Fall 15: +44VN mit V = 9, N = 0, Zahl aus z15
          dz      $wrzl           ; WRZL nach Fall 15
          BST_FK_AUS_I z16 4 5      ; Fall 16: +44VN mit V = 4, N = 5, Zahl aus z16
          dz      $wrzl           ; WRZL nach Fall 16
          BST_FK_AUS_I z17 0 2      ; Fall 17: +44VN mit V = 0, N = 2, Zahl aus z17
          dz      $wrzl           ; WRZL nach Fall 17
          BST_FK_AUS_I z18 10 0      ; Fall 18: +44VN mit V = 10, N = 0, Zahl aus z18
          dz      $wrzl           ; WRZL nach Fall 18
          BST_FK_AUS_I z19 1 1      ; Fall 19: +44VN mit V = 1, N = 1, Zahl aus z19
          dz      $wrzl           ; WRZL nach Fall 19
          BST_FK_AUS_I z20 10 0      ; Fall 20: +44VN mit V = 10, N = 0, Zahl aus z20
          dz      $wrzl           ; WRZL nach Fall 20
          BST_FK_AUS_I z21 10 0      ; Fall 21: +44VN mit V = 10, N = 0, Zahl aus z21
          dz      $wrzl           ; WRZL nach Fall 21
          BST_FK_AUS_I z22 1 9      ; Fall 22: +44VN mit V = 1, N = 9, Zahl aus z22
          dz      $wrzl           ; WRZL nach Fall 22
          BST_FK_AUS_I z23 2 2      ; Fall 23: +44VN mit V = 2, N = 2, Zahl aus z23
          dz      $wrzl           ; WRZL nach Fall 23
ende:     .STOP   0               ; Stopp (BZ = ende + 1)
z01:      dw      077367112420     ; Z = -34715000, Wort = 2 * Z
z02:      dw      077367112420     ; Z = -34715000, Wort = 2 * Z
z03:      dw      003456752700     ; Z = 241036000, Wort = 2 * Z
z04:      dw      000000000000     ; Z = 0, Wort = 2 * Z
z05:      dw      000000000000     ; Z = 0, Wort = 2 * Z
z06:      dw      000000000000     ; Z = 0, Wort = 2 * Z
z07:      dw      000000000000     ; Z = 0, Wort = 2 * Z
z08:      dw      000000000016     ; Z = 7, Wort = 2 * Z
z09:      dw      022313002644     ; Z = 1234567890, Wort = 2 * Z
z10:      dw      037777777776     ; Z = 2147483647, Wort = 2 * Z
z11:      dw      040000000002     ; Z = -2147483647, Wort = 2 * Z
z12:      dw      037777777776     ; Z = 2147483647, Wort = 2 * Z
z13:      dw      077777777766     ; Z = -5, Wort = 2 * Z
z14:      dw      000000000366     ; Z = 123, Wort = 2 * Z
z15:      dw      001374357330     ; Z = 100200300, Wort = 2 * Z
z16:      dw      076403420450     ; Z = -100200300, Wort = 2 * Z
z17:      dw      000000000012     ; Z = 5, Wort = 2 * Z
z18:      dw      016715312000     ; Z = 1000000000, Wort = 2 * Z
z19:      dw      077777777776     ; Z = -1, Wort = 2 * Z
z20:      dw      000000000306     ; Z = 99, Wort = 2 * Z
z21:      dw      000007502202     ; Z = 1000001, Wort = 2 * Z
z22:      dw      035632624000     ; Z = 2000000000, Wort = 2 * Z
z23:      dw      001660336620     ; Z = 123789000, Wort = 2 * Z
