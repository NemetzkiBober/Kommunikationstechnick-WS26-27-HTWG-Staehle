# Labor Kommunikationstechnik - Cyclic Redundancy Check (Python)
#
# Grundlage ist die Funktion encode(u, g) aus der Vorlesung (Kapitel 3, Folie 55).
# Wir haben sie in eine Klasse gepackt: die Vorbereitung (pbits, gen_poly, ...)
# passiert einmal im Konstruktor, die eigentliche Polynomdivision in encode().

import random

# Generatorpolynome (aus https://reveng.sourceforge.io/crc-catalogue/all.htm)
CRC4  = "10011"               # D^4 + D + 1           (CRC-4/G-704)
CRC5  = "100101"              # D^5 + D^2 + 1         (CRC-5/USB)
CRC6  = "1000011"             # D^6 + D + 1           (CRC-6/G-704)
CRC8  = "100000111"           # D^8 + D^2 + D + 1     (CRC-8/SMBUS)
CRC16 = "10001000000000101"   # D^16 + D^12 + D^2 + 1 (Polynom vom Aufgabenblatt)
CRC16_CCITT = "10001000000100001"  # D^16 + D^12 + D^5 + 1 (aus der Vorlesung)


class CRC:

    def __init__(self, g):
        # g: Generatorpolynom als Binaerstring, z.B. "100101"
        self.pbits = len(g) - 1                 # number of parity bits
        self.gen_poly = int(g, 2)               # binary string to integer
        self.bits2byte = max(0, 8 - self.pbits) # bits to pad parity bits to byte
        self.gen_poly <<= self.bits2byte
        self.bitmask = 1 << max(8, self.pbits)  # 1 with (at least 8) zeros
        # die Pruefsumme wird immer in ganzen Bytes uebertragen
        self.crc_bytes = (self.pbits + 7) // 8

    def calc_crc(self, u):
        # Algorithmus aus der Vorlesung, u: Liste von Bytes
        crc = 0                                     # initialize crc with 0
        for b in u:                                 # run through the bytes
            crc ^= b << max(0, self.pbits - 8)      # xor MSGByte of CRC with byte
            for j in range(8):                      # run through the bits
                crc <<= 1                           # append 0
                if crc & self.bitmask:              # if first crc bit is 1,
                    crc ^= self.gen_poly            # xor with gen_poly
            crc &= (1 << max(8, self.pbits)) - 1    # truncate leading zeros
        crc >>= self.bits2byte                      # shift crc to the lowest bits
        return crc

    def encode(self, u):
        # Nachricht + CRC (als ganze Bytes) = Codewort
        crc = self.calc_crc(u)
        return bytes(u) + crc.to_bytes(self.crc_bytes, "big")

    def check(self, x):
        # Codewort wieder in Nachricht und empfangene CRC aufteilen
        u = x[:-self.crc_bytes]
        crc_received = int.from_bytes(x[-self.crc_bytes:], "big")
        # CRC neu berechnen und vergleichen (entspricht Syndrom s(D) == 0)
        return self.calc_crc(u) == crc_received


# Hilfsfunktionen: Bitliste <-> Zahl / Bytes

def bits_to_int(bits):
    zahl = 0
    for bit in bits:
        zahl = (zahl << 1) | bit
    return zahl


def int_to_bits(zahl, laenge):
    return [(zahl >> (laenge - 1 - i)) & 1 for i in range(laenge)]


def bits_to_bytes(bits):
    # vorne mit Nullen auf ganze Bytes auffuellen (aendert den CRC nicht)
    anzahl_bytes = (len(bits) + 7) // 8
    return bits_to_int(bits).to_bytes(anzahl_bytes, "big")


def simulate_crc(crc, k, M, f, s):
    # 1. Zufallszahlengenerator initialisieren
    random.seed(s)

    # 2. M zufaellige Nachrichten mit k Bits erzeugen
    nachrichten = [random.choices([0, 1], k=k) for i in range(M)]

    n = k + crc.pbits   # Bits, die wirklich uebertragen werden
    korrekt = 0

    for u in nachrichten:
        # 3. Nachricht codieren (CRC anhaengen)
        x = crc.encode(bits_to_bytes(u))
        crc_wert = int.from_bytes(x[-crc.crc_bytes:], "big")
        codewort = u + int_to_bits(crc_wert, crc.pbits)

        # 4. f zufaellige Bitfehler erzeugen
        for pos in random.sample(range(n), f):
            codewort[pos] ^= 1

        # 5. Fehlererkennung durchfuehren
        empfangen = bits_to_bytes(codewort[:k]) + \
            bits_to_int(codewort[k:]).to_bytes(crc.crc_bytes, "big")
        if crc.check(empfangen):
            korrekt += 1

    # 6. Anzahl der als korrekt erkannten Nachrichten
    #    (jede Nachricht hat Fehler -> das sind die unerkannten Fehler)
    return korrekt


if __name__ == "__main__":
    # Test mit den Beispielen aus der Vorlesung
    print("g=1011, u=0110         ->", bin(CRC("1011").calc_crc([0b0110])), "(erwartet 0b1)")
    print("g=1011, u=10 0111 0001 ->", bin(CRC("1011").calc_crc([0b10, 0b01110001])), "(erwartet 0b11)")
    print("g=1101, u=0011         ->", bin(CRC("1101").calc_crc([0b0011])), "(erwartet 0b10)")
    print("g=1101, u=1001         ->", bin(CRC("1101").calc_crc([0b1001])), "(erwartet 0b11)")

    # encode / check
    crc = CRC(CRC5)
    x = crc.encode([0x12, 0x34])
    print("Codewort:", x.hex(), "check:", crc.check(x))
    fehler = bytes([x[0] ^ 0x01]) + x[1:]
    print("mit Bitfehler:", fehler.hex(), "check:", crc.check(fehler))
