"""
LESBARE KOPIE von blockcode.py – nur zum Durchgehen/Verstehen.
Die Logik ist identisch mit dem Original, nur die Namen sind ausgeschrieben.

Labor Kommunikationstechnik – Linear-systematische Blockcodes
Aufgabe 2: Klasse BlockCode
Aufgabe 3: Kanalmodelle (BSC, feste Anzahl Bitfehler)
Aufgabe 5.1: Komponenten der Übertragungsstrecke (Quelle, Encoder, Decoder)

Namens-Übersetzung (Original -> lesbare Kopie):
    k              -> anzahl_nutzbits
    n              -> anzahl_codebits
    p              -> anzahl_pruefbits
    max_corr_bits  -> max_korrigierbare_bits
    G              -> generatormatrix
    P              -> teilmatrix_p
    H              -> kontrollmatrix
    S              -> syndrom_tabelle
    s, e, y, x     -> syndrom, fehlervektor, empfangenes_codewort, codewort

Konventionen wie in der Vorlesung (Kap. 3.2.1, Folien 28-35):
    Generatormatrix  G = [P | I_K]        (K x N)  -> Nutzbits stehen an den letzten K Stellen
    Kontrollmatrix   H = [I_(N-K) | P^T]  ((N-K) x N)
    Codewort         x = u * G   (mod 2)
    Fehlersyndrom    s = y * H^T (mod 2)
    Syndrom-Tabelle: Liste, Index = Syndrom als Integer, Eintrag = Fehlervektor
"""
from itertools import combinations
import random

import numpy as np


def bitvektor_zu_integer(bitvektor):
    """Binären Vektor in eine Ganzzahl umwandeln, z.B. [0, 1, 0] -> 2 (Tipp 2 der Aufgabe)."""
    return int(''.join([f'{bit}' for bit in bitvektor]), 2)


def bits_kippen(bitvektor, positionen):
    """Gibt eine Kopie von bitvektor zurück, in der die Bits an den angegebenen Positionen gekippt sind."""
    ergebnis = np.array(bitvektor, dtype=int).copy()
    for position in positionen:
        ergebnis[position] ^= 1          # XOR mit 1 kippt das Bit: 0 -> 1, 1 -> 0
    return ergebnis


# ---------------------------------------------------------------------------
# Aufgabe 2: BlockCode
# ---------------------------------------------------------------------------
class BlockCode:
    def __init__(self, teilmatrix_p, max_korrigierbare_bits=1):
        if max_korrigierbare_bits not in (0, 1, 2):
            raise ValueError("max_korrigierbare_bits muss 0, 1 oder 2 sein")

        # Teilmatrix P hat die Form (Anzahl Nutzbits) x (Anzahl Prüfbits)
        self.teilmatrix_p = np.array(teilmatrix_p, dtype=int) % 2
        self.anzahl_nutzbits, self.anzahl_pruefbits = self.teilmatrix_p.shape
        self.anzahl_codebits = self.anzahl_nutzbits + self.anzahl_pruefbits
        self.max_korrigierbare_bits = max_korrigierbare_bits

        einheitsmatrix_nutzbits = np.eye(self.anzahl_nutzbits, dtype=int)    # I_K
        einheitsmatrix_pruefbits = np.eye(self.anzahl_pruefbits, dtype=int)  # I_(N-K)

        # Generatormatrix G = [P | I_K]
        self.generatormatrix = np.hstack([self.teilmatrix_p, einheitsmatrix_nutzbits])
        # Kontrollmatrix H = [I_(N-K) | P^T]
        self.kontrollmatrix = np.hstack([einheitsmatrix_pruefbits, self.teilmatrix_p.T])

        self.syndrom_tabelle = self._syndrom_tabelle_aufbauen()

    # -- Syndrom-Tabelle ----------------------------------------------------
    def syndrom_berechnen(self, empfangenes_codewort):
        """Fehlersyndrom s = y * H^T (mod 2)."""
        return np.matmul(np.array(empfangenes_codewort, dtype=int), self.kontrollmatrix.T) % 2

    def _syndrom_tabelle_aufbauen(self):
        """Syndrom-Tabelle als Liste der Länge 2^(Anzahl Prüfbits) (wie Folie 34/35).

        syndrom_tabelle[syndrom] ist der Fehlervektor zu diesem Syndrom (Syndrom als Integer).
        syndrom_tabelle[0] ist der Nullvektor (kein Fehler).

        Eingetragen werden Fehlermuster mit 1 ... max_korrigierbare_bits Fehlern, aber nur
        EINDEUTIGE Syndrome:
          - Ein Muster mit weniger Fehlern hat Vorrang.
          - Liefern zwei Muster mit gleich vielen Fehlern dasselbe Syndrom, bleibt der
            Eintrag None (dann ist keine eindeutige Korrektur möglich).
        """
        anzahl_moeglicher_syndrome = 2 ** self.anzahl_pruefbits
        tabelle = [None] * anzahl_moeglicher_syndrome
        tabelle[0] = np.zeros(self.anzahl_codebits, dtype=int)

        for anzahl_fehler in range(1, self.max_korrigierbare_bits + 1):
            neue_eintraege = {}            # syndrom -> fehlervektor
            mehrdeutige_syndrome = set()   # Syndrome, die mehrere Fehlermuster haben

            # alle Kombinationen von Fehlerpositionen mit genau "anzahl_fehler" Fehlern
            for fehlerpositionen in combinations(range(self.anzahl_codebits), anzahl_fehler):
                fehlervektor = bits_kippen(np.zeros(self.anzahl_codebits, dtype=int), fehlerpositionen)
                syndrom = bitvektor_zu_integer(self.syndrom_berechnen(fehlervektor))

                if tabelle[syndrom] is not None:
                    continue                           # schon durch weniger Fehler belegt
                if syndrom in neue_eintraege:
                    mehrdeutige_syndrome.add(syndrom)  # zweites Muster mit gleicher Fehleranzahl
                else:
                    neue_eintraege[syndrom] = fehlervektor

            for syndrom, fehlervektor in neue_eintraege.items():
                if syndrom not in mehrdeutige_syndrome:
                    tabelle[syndrom] = fehlervektor
        return tabelle

    # -- Codieren / Decodieren ---------------------------------------------
    def encode(self, nachricht):
        """Codewort x = u * G (mod 2)."""
        return np.matmul(np.array(nachricht, dtype=int), self.generatormatrix) % 2

    def korrigieren(self, empfangenes_codewort):
        """Korrigiert ein empfangenes Codewort (Folie 34).

        Rückgabe: (korrigiertes Codewort oder None, Anzahl korrigierter Bits)
        """
        empfangen = np.array(empfangenes_codewort, dtype=int)
        syndrom = bitvektor_zu_integer(self.syndrom_berechnen(empfangen))  # Syndrom als Integer
        fehlervektor = self.syndrom_tabelle[syndrom]                       # in Tabelle nachschlagen

        if fehlervektor is None:
            return None, 0                                 # Syndrom nicht in der Tabelle -> keine Korrektur

        korrigiertes_codewort = (empfangen + fehlervektor) % 2   # y_korr = (y + e) mod 2
        anzahl_korrigierter_bits = int(fehlervektor.sum())
        return korrigiertes_codewort, anzahl_korrigierter_bits

    def decode(self, empfangenes_codewort):
        """Rückgabe: (korrigierte Nachricht oder None, Anzahl korrigierter Fehler)."""
        korrigiertes_codewort, anzahl_korrigierter_bits = self.korrigieren(empfangenes_codewort)
        if korrigiertes_codewort is None:
            return None, 0
        # systematischer Code: die Nutzbits stehen an den letzten K Stellen
        nachricht = korrigiertes_codewort[-self.anzahl_nutzbits:]
        return nachricht, anzahl_korrigierter_bits

    def __repr__(self):
        return (f"BlockCode(codebits={self.anzahl_codebits}, nutzbits={self.anzahl_nutzbits}, "
                f"pruefbits={self.anzahl_pruefbits}, max_korrigierbare_bits={self.max_korrigierbare_bits})")


# ---------------------------------------------------------------------------
# Aufgabe 3: Kanalmodelle
# ---------------------------------------------------------------------------
class BinaerSymmetrischerKanal:
    """BSC: jedes Bit kippt unabhängig mit der Bitfehlerwahrscheinlichkeit."""

    def __init__(self, bitfehlerwahrscheinlichkeit):
        self.bitfehlerwahrscheinlichkeit = bitfehlerwahrscheinlichkeit

    def __call__(self, gesendetes_codewort):
        gesendet = np.array(gesendetes_codewort, dtype=int)
        # für jedes Bit eine Zufallszahl in [0, 1); ist sie kleiner als p, kippt das Bit
        zufallszahlen = np.random.rand(len(gesendet))
        kipp_maske = (zufallszahlen < self.bitfehlerwahrscheinlichkeit).astype(int)
        return (gesendet + kipp_maske) % 2


class KanalMitFesterFehlerzahl:
    """Kanal mit fester Anzahl Bitfehler pro Codewort an zufälligen Stellen."""

    def __init__(self, anzahl_fehler):
        self.anzahl_fehler = anzahl_fehler

    def __call__(self, gesendetes_codewort):
        fehlerpositionen = random.sample(range(len(gesendetes_codewort)), self.anzahl_fehler)
        return bits_kippen(gesendetes_codewort, fehlerpositionen)


# ---------------------------------------------------------------------------
# Aufgabe 5.1: Komponenten der Übertragungsstrecke
# ---------------------------------------------------------------------------
class Quelle:
    """Erzeugt zufällige binäre Nachrichten mit der gegebenen Anzahl Nutzbits."""

    def __init__(self, anzahl_nutzbits):
        self.anzahl_nutzbits = anzahl_nutzbits

    def __call__(self):
        return np.random.randint(0, 2, self.anzahl_nutzbits)


class Encoder:
    def __init__(self, blockcode):
        self.blockcode = blockcode

    def __call__(self, nachricht):
        return self.blockcode.encode(nachricht)


class Decoder:
    """Decoder; merkt sich zusätzlich das korrigierte Codewort für die Auswertung."""

    def __init__(self, blockcode):
        self.blockcode = blockcode
        self.letztes_codewort = None            # Codewort nach der Korrektur (für Auswertung d)
        self.letzte_korrektur_erfolgt = False   # wurde beim letzten Aufruf korrigiert? (Auswertung b)

    def __call__(self, empfangenes_codewort):
        korrigiertes_codewort, anzahl_korrigierter_bits = self.blockcode.korrigieren(empfangenes_codewort)

        self.letzte_korrektur_erfolgt = korrigiertes_codewort is not None and anzahl_korrigierter_bits > 0

        if korrigiertes_codewort is None:
            # nicht korrigierbar: das Empfangswort bleibt unverändert
            self.letztes_codewort = np.array(empfangenes_codewort, dtype=int)
            return None, 0

        self.letztes_codewort = korrigiertes_codewort
        nachricht = korrigiertes_codewort[-self.blockcode.anzahl_nutzbits:]
        return nachricht, anzahl_korrigierter_bits
