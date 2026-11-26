"""
LESBARE KOPIE von aufgabe4_test.py – nur zum Durchgehen/Verstehen.

Aufgabe 4: Test der Implementierung mit dem Kanal mit fester Fehlerzahl.
Idee: Wenn ein Code bis zu t Fehler korrigieren kann, muss jede Nachricht mit
0 ... t Bitfehlern IMMER korrekt dekodiert werden.
"""
from itertools import product

import numpy as np

from blockcode import BlockCode, KanalMitFesterFehlerzahl

# (7,4)-Hamming-Code aus der Vorlesung (Kap. 3, Folie 29: G = [P | I_4])
P_HAMMING_7_4 = [[1, 1, 0],
                 [0, 1, 1],
                 [1, 1, 1],
                 [1, 0, 1]]

# (8,2)-Code: 2 Nutzbits, 6 Prüfbits
P_CODE_8_2 = [[1, 1, 1, 1, 0, 0],
              [0, 0, 1, 1, 1, 1]]

# (10,3)-Code: 3 Nutzbits, 7 Prüfbits
P_CODE_10_3 = [[1, 1, 1, 1, 0, 0, 0],
               [0, 0, 1, 1, 1, 1, 0],
               [1, 0, 1, 0, 1, 0, 1]]

# (Name, Teilmatrix P, max. korrigierbare Bits)
TESTFAELLE = [("(7,4)-Hamming", P_HAMMING_7_4, 1),
              ("(8,2)-Code", P_CODE_8_2, 2),
              ("(10,3)-Code", P_CODE_10_3, 2)]

ANZAHL_VERSUCHE = 2000


def minimale_hamming_distanz(blockcode):
    """Kleinstes Gewicht aller Codewörter ungleich Null (= minimale Hamming-Distanz bei linearen Codes)."""
    alle_nachrichten = product([0, 1], repeat=blockcode.anzahl_nutzbits)
    alle_codewoerter = [blockcode.encode(nachricht) for nachricht in alle_nachrichten]
    return min(int(codewort.sum()) for codewort in alle_codewoerter if codewort.any())


def tests_ausfuehren():
    np.random.seed(1)
    for name, teilmatrix_p, max_korrigierbar in TESTFAELLE:
        blockcode = BlockCode(teilmatrix_p, max_korrigierbare_bits=max_korrigierbar)
        print("=" * 64)
        print(f"{name}: {blockcode}")
        print("Generatormatrix G =\n", blockcode.generatormatrix)
        print("Kontrollmatrix H =\n", blockcode.kontrollmatrix)

        belegte_syndrome = sum(eintrag is not None for eintrag in blockcode.syndrom_tabelle) - 1  # ohne Syndrom 0
        moegliche_syndrome = 2 ** blockcode.anzahl_pruefbits - 1
        print(f"minimale Hamming-Distanz = {minimale_hamming_distanz(blockcode)}, "
              f"Einträge Syndrom-Tabelle = {belegte_syndrome} von {moegliche_syndrome} möglichen Syndromen")

        print(f"{'Fehler':>6} | {'korrekt dekodiert':>17} | {'nicht korrigierbar':>18} | {'falsch dekodiert':>16}")
        for anzahl_fehler in range(0, max_korrigierbar + 3):
            kanal = KanalMitFesterFehlerzahl(anzahl_fehler)
            anzahl_korrekt = anzahl_nicht_korrigierbar = anzahl_falsch = 0

            for _ in range(ANZAHL_VERSUCHE):
                gesendete_nachricht = np.random.randint(0, 2, blockcode.anzahl_nutzbits)
                empfangenes_codewort = kanal(blockcode.encode(gesendete_nachricht))
                dekodierte_nachricht, _ = blockcode.decode(empfangenes_codewort)

                if dekodierte_nachricht is None:
                    anzahl_nicht_korrigierbar += 1
                elif np.array_equal(dekodierte_nachricht, gesendete_nachricht):
                    anzahl_korrekt += 1
                else:
                    anzahl_falsch += 1

            print(f"{anzahl_fehler:>6} | {anzahl_korrekt/ANZAHL_VERSUCHE:>17.1%} | "
                  f"{anzahl_nicht_korrigierbar/ANZAHL_VERSUCHE:>18.1%} | {anzahl_falsch/ANZAHL_VERSUCHE:>16.1%}")

            if anzahl_fehler <= max_korrigierbar:
                assert anzahl_korrekt == ANZAHL_VERSUCHE, \
                    f"{name}: {anzahl_fehler} Fehler wurden nicht immer korrigiert!"
    print("=" * 64)
    print("Alle Tests bestanden: bis max_korrigierbare_bits Fehler werden immer korrigiert.")


if __name__ == "__main__":
    tests_ausfuehren()
