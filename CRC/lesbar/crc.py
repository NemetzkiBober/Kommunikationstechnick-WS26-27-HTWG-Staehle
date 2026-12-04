# Labor Kommunikationstechnik - Cyclic Redundancy Check (Python)
# LESBARE VERSION: gleiche Logik wie ../crc.py, aber mit sprechenden Namen.
#
# Namen im Vergleich zur Vorlesung:
#
#   Vorlesung    hier                     Bedeutung
#   ---------    ----------------------   -------------------------------------------
#   u            nachricht                Liste der Nachrichten-Bytes
#   g            generator_bits           Generatorpolynom als Text, z.B. "1011"
#   pbits        anzahl_crc_bits          Grad von g = Laenge der Pruefsumme
#   bits2byte    anzahl_fuellbits         fehlende Bits bis zu einem vollen Byte
#   gen_poly     generator_im_register    g als Zahl, linksbuendig ins Register geschoben
#   bitmask      ueberlauf_bit            Bit direkt ueber dem Register ("vorne")
#   crc          rest                     aktueller Rest der Polynomdivision
#   b            aktuelles_byte           das Byte, das gerade verarbeitet wird
#   j            schritt                  Nummer des Divisionsschritts (0..7)

import random

# Generatorpolynome (aus https://reveng.sourceforge.io/crc-catalogue/all.htm)
CRC4 = "10011"                     # D^4 + D + 1
CRC5 = "100101"                    # D^5 + D^2 + 1          (USB Token-Pakete)
CRC6 = "1000011"                   # D^6 + D + 1
CRC8 = "100000111"                 # D^8 + D^2 + D + 1
CRC16 = "10001000000000101"        # D^16 + D^12 + D^2 + 1  (Aufgabenblatt)
CRC16_CCITT = "10001000000100001"  # D^16 + D^12 + D^5 + 1  (Vorlesung)


def bits_anzeigen(zahl, anzahl_bits):
    # Zahl als Bitfolge mit fester Laenge, in 3er-Bloecken von rechts.
    # Beispiel: (256, 9) -> "100 000 000",  (2, 8) -> "00 000 010"
    bits = format(zahl, "0" + str(anzahl_bits) + "b")
    bloecke = []
    while len(bits) > 3:
        bloecke.insert(0, bits[-3:])
        bits = bits[:-3]
    bloecke.insert(0, bits)
    return " ".join(bloecke)



class CRC:

    def __init__(self, generator_bits):
        # Laenge der Pruefsumme = Grad des Polynoms
        # Beispiel "1011" -> 4 Zeichen -> Grad 3 -> 3 CRC-Bits
        self.anzahl_crc_bits = len(generator_bits) - 1

        # Das Register muss mindestens ein ganzes Byte fassen,
        # weil wir die Nachricht byteweise hineinlegen.
        self.register_breite = max(8, self.anzahl_crc_bits)

        # Bei weniger als 8 CRC-Bits fehlen Bits bis zum vollen Byte.
        # Beispiel: 3 CRC-Bits -> 5 Fuellbits
        self.anzahl_fuellbits = self.register_breite - self.anzahl_crc_bits

        # Polynom als Zahl und linksbuendig ins Register schieben,
        # damit seine fuehrende 1 genau ueber dem Register steht.
        # Beispiel: 1011 -> 1 0110 0000
        generator_als_zahl = int(generator_bits, 2)
        self.generator_im_register = generator_als_zahl << self.anzahl_fuellbits

        # Das Bit direkt ueber dem Register.
        # Ist es nach dem Schieben 1, "passt g hinein" und wird abgezogen.
        self.ueberlauf_bit = 1 << self.register_breite

        # Maske mit lauter Einsen in Registerbreite, z.B. 1111 1111
        self.register_maske = (1 << self.register_breite) - 1

        # Die Pruefsumme wird immer in ganzen Bytes uebertragen.
        # 3..8 Bit -> 1 Byte, 16 Bit -> 2 Bytes
        self.anzahl_crc_bytes = (self.anzahl_crc_bits + 7) // 8

    def berechne_pruefsumme(self, nachricht, schritte_anzeigen=True):
        # Rest der Polynomdivision: (Nachricht mit angehaengten Nullen) mod g
        breite = self.register_breite + 1   # fuer die Anzeige (inkl. Ueberlauf-Bit)
        rest = 0

        for byte_nummer in range(len(nachricht)):
            aktuelles_byte = nachricht[byte_nummer]

            # Das Byte in die obersten 8 Bits des Registers legen.
            # (Bei 8-Bit-Register: Verschiebung 0, bei 16-Bit-Register: 8)
            verschiebung = self.register_breite - 8
            rest = rest ^ (aktuelles_byte << verschiebung)

            if schritte_anzeigen:
                print(f"Byte {byte_nummer}: {bits_anzeigen(aktuelles_byte, 8)} hineinlegen -> Rest = {bits_anzeigen(rest, breite)}")

            # 8 Schritte der schriftlichen Division, einer pro Bit
            for schritt in range(8):
                # naechstes Bit "herunterholen": alles eine Stelle nach links
                rest = rest << 1

                # Steht jetzt vorne (im Ueberlauf-Bit) eine 1?
                vorne_steht_eins = (rest & self.ueberlauf_bit) != 0

                if vorne_steht_eins:
                    # g passt hinein -> abziehen (modulo 2 = XOR)
                    rest_vorher = rest
                    rest = rest ^ self.generator_im_register
                    if schritte_anzeigen:
                        print(f"  Schritt {schritt}: {bits_anzeigen(rest_vorher, breite)}  vorne 1 -> XOR g "
                              f"-> {bits_anzeigen(rest, breite)}")
                else:
                    if schritte_anzeigen:
                        print(f"  Schritt {schritt}: {bits_anzeigen(rest, breite)}  vorne 0 -> nichts tun")

            # alles oberhalb des Registers abschneiden
            rest = rest & self.register_maske

        # Die Fuellbits stehen unten im Register -> wieder herausschieben
        pruefsumme = rest >> self.anzahl_fuellbits

        if schritte_anzeigen:
            print(f"Fuellbits entfernen: {bits_anzeigen(rest, self.register_breite)} >> {self.anzahl_fuellbits} "
                  f"-> Pruefsumme = {bits_anzeigen(pruefsumme, self.anzahl_crc_bits)}")
        return pruefsumme

    def encode(self, nachricht):
        # Codewort = Nachricht + Pruefsumme (in ganzen Bytes, hoechstes Byte zuerst)
        pruefsumme = self.berechne_pruefsumme(nachricht)
        pruefsummen_bytes = pruefsumme.to_bytes(self.anzahl_crc_bytes, "big")
        codewort = bytes(nachricht) + pruefsummen_bytes
        return codewort

    def check(self, codewort):
        # Codewort aufteilen: vorne die Nachricht, hinten die Pruefsumme
        trennstelle = len(codewort) - self.anzahl_crc_bytes
        empfangene_nachricht = codewort[:trennstelle]
        empfangene_pruefsumme = int.from_bytes(codewort[trennstelle:], "big")

        # Pruefsumme selbst nachrechnen und vergleichen
        nachgerechnete_pruefsumme = self.berechne_pruefsumme(empfangene_nachricht)
        ist_fehlerfrei = nachgerechnete_pruefsumme == empfangene_pruefsumme
        return ist_fehlerfrei


# ---------------------------------------------------------------------------
# Hilfsfunktionen: Umrechnen zwischen Bitliste, Zahl und Bytes

def bitliste_zu_zahl(bitliste):
    # [1, 0, 1, 1] -> 0b1011 = 11
    zahl = 0
    for bit in bitliste:
        zahl = zahl * 2 + bit
    return zahl


def zahl_zu_bitliste(zahl, anzahl_bits):
    # (11, 4) -> [1, 0, 1, 1]
    bitliste = []
    for position in range(anzahl_bits - 1, -1, -1):
        bit = (zahl >> position) & 1
        bitliste.append(bit)
    return bitliste


def bitliste_zu_bytes(bitliste):
    # Vorne mit Nullen auf ganze Bytes auffuellen.
    # Fuehrende Nullen aendern die Pruefsumme nicht (Rest startet bei 0).
    anzahl_bytes = (len(bitliste) + 7) // 8
    return bitliste_zu_zahl(bitliste).to_bytes(anzahl_bytes, "big")


# ---------------------------------------------------------------------------
# Aufgabe 1.2: Simulation

def simulate_crc(crc, k, M, f, s):
    # crc: CRC-Objekt, k: Bits pro Nachricht, M: Anzahl Nachrichten,
    # f: Bitfehler pro Nachricht, s: Seed

    # 1. Zufallszahlengenerator initialisieren
    random.seed(s)

    # 2. M zufaellige Nachrichten mit je k Bits erzeugen
    alle_nachrichten = []
    for nummer in range(M):
        nachricht_bits = random.choices([0, 1], k=k)
        alle_nachrichten.append(nachricht_bits)

    # nur diese Bits werden wirklich uebertragen (ohne Fuellbits)
    codewort_laenge = k + crc.anzahl_crc_bits
    anzahl_akzeptiert = 0

    for nachricht_bits in alle_nachrichten:
        # 3. Codieren: Pruefsumme berechnen und anhaengen
        codewort_bytes = crc.encode(bitliste_zu_bytes(nachricht_bits))
        pruefsumme = int.from_bytes(codewort_bytes[-crc.anzahl_crc_bytes:], "big")
        gesendete_bits = nachricht_bits + zahl_zu_bitliste(pruefsumme, crc.anzahl_crc_bits)

        # 4. f Bitfehler an zufaelligen, verschiedenen Stellen
        empfangene_bits = gesendete_bits.copy()
        fehler_positionen = random.sample(range(codewort_laenge), f)
        for position in fehler_positionen:
            empfangene_bits[position] = 1 - empfangene_bits[position]   # Bit kippen

        # 5. Fehlererkennung beim Empfaenger
        empfangene_nachricht = bitliste_zu_bytes(empfangene_bits[:k])
        empfangene_pruefsumme = bitliste_zu_zahl(empfangene_bits[k:])
        empfangenes_codewort = empfangene_nachricht + \
            empfangene_pruefsumme.to_bytes(crc.anzahl_crc_bytes, "big")

        if crc.check(empfangenes_codewort):
            anzahl_akzeptiert += 1

    # 6. Anzahl der als korrekt erkannten Nachrichten.
    #    Jede Nachricht hat Fehler -> das sind genau die UNERKANNTEN Fehler.
    return anzahl_akzeptiert


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    
    print("=== Beispiel Folie 56: g = 1011, u = 10 0111 0001 (erwartet 011) ===")
    CRC("1011").berechne_pruefsumme([0b00000010, 0b01110001], schritte_anzeigen=True)

    print()
    print("=== Beispiel Folie 42: g = 1011, u = 0110 (erwartet 001) ===")
    CRC("1011").berechne_pruefsumme([0b0110], schritte_anzeigen=True)

    print()
    print("=== encode / check mit CRC-5 ===")
    crc5 = CRC(CRC5)
    codewort = crc5.encode([0x12, 0x34])
    print("Codewort:              ", codewort.hex(), "-> check:", crc5.check(codewort))
    verfaelscht = bytes([codewort[0] ^ 0b00000001]) + codewort[1:]
    print("mit gekipptem Bit:     ", verfaelscht.hex(), "-> check:", crc5.check(verfaelscht))
