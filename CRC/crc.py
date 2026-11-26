"""
Labor Kommunikationstechnik - Cyclic Redundancy Check (Python)

Klasse CRC (Codierung + Fehlererkennung) und Simulationsfunktion simulate_crc().
Bewusst ohne externe Bibliotheken geschrieben, damit der Code spaeter auch
unter MicroPython auf dem Raspberry Pi Pico laeuft.
"""
import random

# Bekannte Generatorpolynome aus dem CRC-Katalog
# (https://reveng.sourceforge.io/crc-catalogue/all.htm)
# Angabe als Binaerstring inkl. fuehrender 1 (hoechste Potenz D^r).
POLYNOMIALS = {
    "CRC-4/G-704":    "10011",              # D^4 + D + 1
    "CRC-5/USB":      "100101",             # D^5 + D^2 + 1         (USB Token-Pakete)
    "CRC-6/G-704":    "1000011",            # D^6 + D + 1
    "CRC-8/SMBUS":    "100000111",          # D^8 + D^2 + D + 1
    "CRC-16/CCITT":   "10001000000100001",  # D^16 + D^12 + D^5 + 1  (X.25, Bluetooth, ...)
    "CRC-16/ARC":     "11000000000000101",  # D^16 + D^15 + D^2 + 1  (CRC-16-ANSI, USB-Daten)
    # Polynom wie im Aufgabenblatt (Abschnitt 1.3) angegeben:
    "CRC-16/BLATT":   "10001000000000101",  # D^16 + D^12 + D^2 + 1
}


class CRC:
    """CRC-Codierer/-Pruefer nach dem byteweisen Algorithmus aus der Vorlesung."""

    def __init__(self, g):
        """g: Generatorpolynom als Binaerstring (z.B. '100101') oder Name aus POLYNOMIALS."""
        if g in POLYNOMIALS:
            g = POLYNOMIALS[g]
        if len(g) < 2 or g[0] != "1":
            raise ValueError("Generatorpolynom muss mit 1 beginnen und Grad >= 1 haben")
        self.g = g
        self.pbits = len(g) - 1                 # Anzahl Paritaetsbits r = grad(g)
        self.nbytes = (self.pbits + 7) // 8     # CRC wird immer in ganzen Bytes uebertragen
        # Vorbereitung wie in der Vorlesung
        self.bits2byte = max(0, 8 - self.pbits)            # Auffuellen auf 8 Bit
        self.gen_poly = int(g, 2) << self.bits2byte        # Polynom linksbuendig im Register
        self.width = max(8, self.pbits)                     # Registerbreite
        self.bitmask = 1 << self.width                      # Bit, das "herausfaellt"
        self.regmask = (1 << self.width) - 1

    def crc(self, u):
        """Berechnet p(D) = D^r * u(D) mod g(D) fuer eine Folge von Bytes u."""
        crc = 0
        for b in u:                                   # Byte fuer Byte
            crc ^= b << max(0, self.pbits - 8)        # Byte in die oberen Registerbits XOR-en
            for _ in range(8):                        # 8 Schritte Polynomdivision
                crc <<= 1                             # naechstes Bit "herunterholen"
                if crc & self.bitmask:                # fuehrendes Bit 1 -> g abziehen (XOR)
                    crc ^= self.gen_poly
            crc &= self.regmask                       # fuehrende (Null-)Bits abschneiden
        return crc >> self.bits2byte                  # Rest in die niederwertigen Bits

    def encode(self, u):
        """Haengt die CRC-Pruefsumme (in ganzen Bytes, big endian) an die Nachricht an."""
        u = bytes(u)
        return u + self.crc(u).to_bytes(self.nbytes, "big")

    def check(self, x):
        """True, wenn das empfangene Codewort x (Bytes) fehlerfrei erscheint."""
        x = bytes(x)
        if len(x) < self.nbytes:
            return False
        u, p = x[:-self.nbytes], x[-self.nbytes:]
        # Syndrom s(D) = p_neu(D) + p_empfangen(D)  ->  fehlerfrei genau dann, wenn s = 0
        return self.crc(u) == int.from_bytes(p, "big")


# ---------------------------------------------------------------- Hilfsfunktionen
def bits_to_int(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v


def int_to_bits(v, n):
    return [(v >> (n - 1 - i)) & 1 for i in range(n)]


def bits_to_bytes(bits):
    """Bitliste (MSB zuerst) -> Bytes. Vorne wird mit Nullen auf ganze Bytes aufgefuellt;
    fuehrende Nullen aendern den CRC-Rest nicht (Initialwert 0)."""
    nbytes = (len(bits) + 7) // 8
    return bits_to_int(bits).to_bytes(nbytes, "big")


# ---------------------------------------------------------------- Simulation
def simulate_crc(crc, k, M, f, s):
    """Simuliert M Uebertragungen von k-Bit-Nachrichten mit je f Bitfehlern.

    Rueckgabe: Anzahl der Nachrichten, die von check() als korrekt erkannt wurden.
    Da jede Nachricht f >= 1 Fehler enthaelt, sind das genau die UNERKANNTEN Fehler.
    """
    random.seed(s)                                         # 1. Seed setzen
    n = k + crc.pbits                                      # tatsaechlich uebertragene Bits
    if f > n:
        raise ValueError("f darf nicht groesser als die Codewortlaenge n sein")
    msgs = [random.choices([0, 1], k=k) for _ in range(M)]  # 2. M Nachrichten a k Bit

    accepted = 0
    for u in msgs:
        # 3. codieren: Nachricht (als Bytes) + CRC (ganze Bytes)
        x = crc.encode(bits_to_bytes(u))
        p = int.from_bytes(x[-crc.nbytes:], "big")
        # Codewort als Bitfolge der wirklich uebertragenen n = k + r Bits
        y = u + int_to_bits(p, crc.pbits)
        # 4. f zufaellige, verschiedene Fehlerpositionen -> Bits kippen
        for pos in random.sample(range(n), f):
            y[pos] ^= 1
        # 5. Fehlererkennung: Empfangsbits wieder in Bytes packen und pruefen
        rx = bits_to_bytes(y[:k]) + bits_to_int(y[k:]).to_bytes(crc.nbytes, "big")
        if crc.check(rx):
            accepted += 1
    return accepted                                        # 6. als korrekt erkannt


if __name__ == "__main__":
    # Selbsttests mit den Beispielen aus der Vorlesung
    c = CRC("1011")                                        # g(D) = D^3 + D + 1
    assert c.crc(bytes([0b0110])) == 0b001                 # Folie 42: u=0110 -> p=001
    assert c.crc(bytes([0b10, 0b01110001])) == 0b011       # Folie 56: u=10 0111 0001 -> 011
    c = CRC("1101")                                        # g(D) = D^3 + D^2 + 1
    assert c.crc(bytes([0b0011])) == 0b010                 # Folie 45
    assert c.crc(bytes([0b1001])) == 0b011
    # Pruefwerte ("check") aus dem CRC-Katalog: CRC ueber ASCII "123456789"
    # (nur fuer Varianten ohne Init/Reflect/XorOut, die exakt dem Vorlesungsalgorithmus entsprechen)
    assert CRC("CRC-8/SMBUS").crc(b"123456789") == 0xF4
    assert CRC("CRC-16/CCITT").crc(b"123456789") == 0x31C3   # CRC-16/XMODEM
    # encode/check
    for name in POLYNOMIALS:
        c = CRC(name)
        x = c.encode(b"Hallo HTWG")
        assert c.check(x)
        bad = bytearray(x); bad[0] ^= 0x01
        assert not c.check(bad)
    print("Alle Selbsttests bestanden.")
