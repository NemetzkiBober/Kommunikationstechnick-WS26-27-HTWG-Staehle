"""Aufgabe 4: Test der Implementierung mit dem Kanal mit fester Fehlerzahl."""
from itertools import product

import numpy as np

from blockcode import BlockCode, FixedErrorChannel

# (7,4)-Hamming-Code aus der Vorlesung (Kap. 3, Folie 29: G = [P | I_4])
P_HAMMING_7_4 = [[1, 1, 0],
                 [0, 1, 1],
                 [1, 1, 1],
                 [1, 0, 1]]

P_8_2 = [[1, 1, 1, 1, 0, 0],
         [0, 0, 1, 1, 1, 1]]

P_10_3 = [[1, 1, 1, 1, 0, 0, 0],
          [0, 0, 1, 1, 1, 1, 0],
          [1, 0, 1, 0, 1, 0, 1]]

TESTS = [("(7,4)-Hamming", P_HAMMING_7_4, 1),
         ("(8,2)-Code", P_8_2, 2),
         ("(10,3)-Code", P_10_3, 2)]

TRIALS = 2000


def min_distance(code):
    words = [code.encode(m) for m in product([0, 1], repeat=code.k)]
    return min(int(w.sum()) for w in words if w.any())


def run():
    np.random.seed(1)
    for name, P, t in TESTS:
        code = BlockCode(P, max_corr_bits=t)
        print("=" * 64)
        print(f"{name}: {code}")
        print("G =\n", code.G)
        print("H =\n", code.H)
        print(f"d_min = {min_distance(code)}, Einträge Syndrom-Tabelle = {sum(e is not None for e in code.S) - 1} "
              f"von {2**code.p - 1} möglichen Syndromen")
        print(f"{'Fehler':>6} | {'korrekt dekodiert':>17} | {'nicht korrigierbar':>18} | {'falsch dekodiert':>16}")
        for e in range(0, t + 3):
            ch = FixedErrorChannel(e)
            ok = none = wrong = 0
            for _ in range(TRIALS):
                m = np.random.randint(0, 2, code.k)
                m_hat, _ = code.decode(ch(code.encode(m)))
                if m_hat is None:
                    none += 1
                elif np.array_equal(m_hat, m):
                    ok += 1
                else:
                    wrong += 1
            print(f"{e:>6} | {ok/TRIALS:>17.1%} | {none/TRIALS:>18.1%} | {wrong/TRIALS:>16.1%}")
            if e <= t:
                assert ok == TRIALS, f"{name}: {e} Fehler wurden nicht immer korrigiert!"
    print("=" * 64)
    print("Alle Tests bestanden: bis max_corr_bits Fehler werden immer korrigiert.")


if __name__ == "__main__":
    run()
