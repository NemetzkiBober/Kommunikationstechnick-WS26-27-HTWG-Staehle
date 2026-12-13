# Software-Test des Stop-and-Wait-Protokolls auf dem PC (Tipp aus 4.4).
# Benutzt protokoll.py und config.py der Picos, nur UART, Mega und Uhr sind simuliert.
# Aufruf im Ordner pc/:  python3 sim_stop_and_wait.py

import os
import random
import sys

PICO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pico")
sys.path.insert(0, PICO)

import config
import protokoll
from protokoll import Sender, Empfaenger

BYTE_MS = 10 * 1000 / config.BAUD       # Dauer eines Bytes auf der Leitung
uhr = 0.0                               # simulierte Zeit in ms

protokoll.jetzt = lambda: uhr
protokoll.diff = lambda a, b: a - b


class SimUART:
    # verhaelt sich fuer protokoll.py wie machine.UART

    def __init__(self, ber, rng):
        self.ber = ber
        self.rng = rng
        self.eingang = []               # (Ankunftszeit, Byte)
        self.frei_ab = 0.0              # bis dann sendet dieser UART noch
        self.gegenstelle = None

    def write(self, daten):
        t = max(uhr, self.frei_ab)
        for b in daten:
            t += BYTE_MS
            for i in range(8):          # wie kippen() auf dem Mega
                if self.rng.random() < self.ber:
                    b ^= 1 << i
            # der Mega leitet mit einem Byte Verzoegerung weiter
            self.gegenstelle.eingang.append((t + BYTE_MS, b))
        self.frei_ab = t

    def any(self):
        return sum(1 for t, b in self.eingang if t <= uhr)

    def read(self, n):
        daten = bytes(b for t, b in self.eingang[:n])
        del self.eingang[:n]
        return daten


def versuch(daten, ber, seed=10):
    global uhr
    uhr = 0.0
    rng = random.Random(seed)
    uart_a = SimUART(ber, rng)
    uart_b = SimUART(ber, rng)
    uart_a.gegenstelle = uart_b
    uart_b.gegenstelle = uart_a

    sender = Sender(uart_a, daten)
    empf = Empfaenger(uart_b, daten)
    while not empf.fertig:
        sender.poll()
        empf.poll()
        uhr += BYTE_MS / 4
    return empf


with open(os.path.join(PICO, config.DATEI), "rb") as f:
    daten = f.read()[:config.MAX_BYTES]

print("%d Byte, k = %d Bit, CRC = %s\n" % (len(daten), config.K_BITS, config.G_DATEN))
print("    BER  gesamt korrekt erkannt unerkannt wiederholt seq_falsch  Dauer[s]")
for ber in [0, 1e-4, 1e-3, 5e-3, 1e-2]:
    e = versuch(daten, ber)
    print("%7g %7d %7d %7d %9d %10d %10d %9.1f" % (
        ber, e.gesamt, e.korrekt, e.erkannt, e.unerkannt,
        e.wiederholt, e.seq_falsch, e.dauer_ms() / 1000))
