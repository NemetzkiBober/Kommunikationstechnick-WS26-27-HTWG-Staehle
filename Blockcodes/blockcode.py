"""
Labor Kommunikationstechnik – Linear-systematische Blockcodes
Aufgabe 2: Klasse BlockCode
Aufgabe 3: Kanalmodelle (BSC, feste Anzahl Bitfehler)
Aufgabe 5.1: Komponenten der Übertragungsstrecke (Source, Encoder, Decoder)

Konventionen wie in der Vorlesung (Kap. 3.2.1, Folien 28-35):
    G = [P | I_K]        (K x N)   -> Nutzbits stehen an den letzten K Stellen
    H = [I_(N-K) | P^T]  ((N-K) x N)
    x = u * G  (mod 2),  Fehlersyndrom s = y * H^T  (mod 2)
    Syndrom-Tabelle: Array, Index = Syndrom als Integer, Eintrag = Fehlervektor
"""
from itertools import combinations
import random

import numpy as np


def vec2int(v):
    """Binären Vektor in Integer umwandeln (Tipp 2 aus der Aufgabenstellung)."""
    return int(''.join([f'{b}' for b in v]), 2)


def flipbits(bit_vector, position_list):
    """Gibt eine Kopie von bit_vector zurück, in der die Bits an position_list gekippt sind."""
    y = np.array(bit_vector, dtype=int).copy()
    for pos in position_list:
        y[pos] ^= 1
    return y


# ---------------------------------------------------------------------------
# Aufgabe 2: BlockCode
# ---------------------------------------------------------------------------
class BlockCode:
    def __init__(self, P, max_corr_bits=1):
        if max_corr_bits not in (0, 1, 2):
            raise ValueError("max_corr_bits muss 0, 1 oder 2 sein")
        self.P = np.array(P, dtype=int) % 2
        self.k, self.p = self.P.shape          # Nutzbits, Prüfbits
        self.n = self.k + self.p               # Codebits
        self.max_corr_bits = max_corr_bits
        self.G = np.hstack([self.P, np.eye(self.k, dtype=int)])        # Generatormatrix  G = [P | I_K]
        self.H = np.hstack([np.eye(self.p, dtype=int), self.P.T])      # Kontrollmatrix   H = [I_(N-K) | P^T]
        self.S = self._build_syndrome_table()                          # Syndrom-Tabelle

    # -- Syndrom-Tabelle ----------------------------------------------------
    def syndrome(self, r):
        return np.matmul(np.array(r, dtype=int), self.H.T) % 2

    def _build_syndrome_table(self):
        """Syndrom-Tabelle als Array der Länge 2^(N-K) (wie Folie 34/35).

        S[s] ist der Fehlervektor zum Syndrom s (als Integer), S[0] der Nullvektor.
        Eingetragen werden Fehlermuster mit 1 ... max_corr_bits Fehlern, aber nur
        eindeutige Syndrome: Ein Muster mit weniger Fehlern hat Vorrang;
        kollidieren zwei Muster gleicher Fehleranzahl, bleibt der Eintrag None
        (keine Korrektur möglich).
        """
        table = [None] * (2 ** self.p)
        table[0] = np.zeros(self.n, dtype=int)
        for w in range(1, self.max_corr_bits + 1):
            new, ambiguous = {}, set()
            for pos in combinations(range(self.n), w):
                e = flipbits(np.zeros(self.n, dtype=int), pos)
                s = vec2int(self.syndrome(e))
                if table[s] is not None:
                    continue            # bereits durch weniger Fehler belegt
                if s in new:
                    ambiguous.add(s)    # zwei Muster gleicher Fehleranzahl
                else:
                    new[s] = e
            for s, e in new.items():
                if s not in ambiguous:
                    table[s] = e
        return table

    # -- Codieren / Decodieren ---------------------------------------------
    def encode(self, message):
        return np.matmul(np.array(message, dtype=int), self.G) % 2

    def correct(self, codeword):
        """Korrigiert ein empfangenes Codewort (Folie 34).

        Rückgabe: (korrigiertes Codewort oder None, Anzahl korrigierter Bits)
        """
        y = np.array(codeword, dtype=int)
        s = vec2int(self.syndrome(y))          # Fehlersyndrom als Integer
        e = self.S[s]                          # Fehlervektor aus Syndrom-Tabelle
        if e is None:
            return None, 0                     # Syndrom nicht in der Tabelle
        return (y + e) % 2, int(e.sum())       # y_korr = (y + e) mod 2

    def decode(self, codeword):
        """Rückgabe: (korrigierte Nachricht oder None, Anzahl korrigierter Fehler)."""
        x, corrected = self.correct(codeword)
        if x is None:
            return None, 0
        return x[-self.k:], corrected  # systematisch: Nutzbits = letzte K Stellen

    def __repr__(self):
        return f"BlockCode(n={self.n}, k={self.k}, p={self.p}, max_corr_bits={self.max_corr_bits})"


# ---------------------------------------------------------------------------
# Aufgabe 3: Kanalmodelle
# ---------------------------------------------------------------------------
class BSC:
    """Binär-symmetrischer Kanal: jedes Bit kippt unabhängig mit Wahrscheinlichkeit p."""

    def __init__(self, p):
        self.p = p

    def __call__(self, x):
        x = np.array(x, dtype=int)
        flips = (np.random.rand(len(x)) < self.p).astype(int)
        return (x + flips) % 2


class FixedErrorChannel:
    """Kanal mit fester Anzahl Bitfehler pro Codewort an zufälligen Stellen."""

    def __init__(self, num_errors):
        self.num_errors = num_errors

    def __call__(self, x):
        positions = random.sample(range(len(x)), self.num_errors)
        return flipbits(x, positions)


# ---------------------------------------------------------------------------
# Aufgabe 5.1: Komponenten der Übertragungsstrecke
# ---------------------------------------------------------------------------
class Source:
    """Erzeugt zufällige binäre Nachrichten mit k Bits."""

    def __init__(self, k):
        self.k = k

    def __call__(self):
        return np.random.randint(0, 2, self.k)


class Encoder:
    def __init__(self, code):
        self.code = code

    def __call__(self, message):
        return self.code.encode(message)


class Decoder:
    """Decoder; merkt sich zusätzlich das korrigierte Codewort für die Auswertung."""

    def __init__(self, code):
        self.code = code
        self.last_codeword = None
        self.last_corrected = False

    def __call__(self, received):
        c, n_corr = self.code.correct(received)
        self.last_corrected = c is not None and n_corr > 0
        # Bei nicht korrigierbarem Syndrom bleibt das Empfangswort unverändert
        self.last_codeword = np.array(received, dtype=int) if c is None else c
        if c is None:
            return None, 0
        return c[-self.code.k:], n_corr
