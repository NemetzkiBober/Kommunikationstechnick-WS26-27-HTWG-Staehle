# Stop-and-Wait mit CRC - laeuft auf den Picos und in der PC-Simulation.
#
#   Datenframe:  | Seq | Nutzdaten (K_BITS/8 Byte) | CRC |
#   ACK:         | Seq | CRC |
#
# Alle Frames haben eine feste Laenge, der letzte wird mit Nullen aufgefuellt.

import time
import config
from crc import CRC

# Uhr in ms (die PC-Simulation ersetzt diese beiden Funktionen)
jetzt = getattr(time, "ticks_ms", None)
diff = getattr(time, "ticks_diff", None)

crc_daten = CRC(config.G_DATEN)
crc_ack = CRC(config.G_ACK)

HEADER = (config.SEQ_BITS + 7) // 8
NUTZ = config.K_BITS // 8
SEQ_ANZAHL = 2 ** config.SEQ_BITS
LAENGE_DATEN = HEADER + NUTZ + crc_daten.crc_bytes
LAENGE_ACK = HEADER + crc_ack.crc_bytes


def anzahl_frames(daten):
    return (len(daten) + NUTZ - 1) // NUTZ


def block(daten, i):
    b = daten[i * NUTZ:(i + 1) * NUTZ]
    return b + bytes(NUTZ - len(b))


def seq_bytes(seq):
    return seq.to_bytes(HEADER, "big")


def seq_aus(frame):
    return int.from_bytes(frame[:HEADER], "big")


class Puffer:
    # setzt die empfangenen Bytes zu Frames fester Laenge zusammen

    def __init__(self, uart, laenge):
        self.uart = uart
        self.laenge = laenge
        self.buf = b""
        self.t_erstes = None
        self.t_letztes = None

    def frames(self):
        n = self.uart.any()
        if n:
            t = jetzt()
            # nach einer Pause gehoeren alte Reste zu keinem Frame mehr
            # (passiert nur, wenn Bytes verloren gingen)
            if self.buf and diff(t, self.t_letztes) > config.LUECKE_MS:
                self.buf = b""
            self.buf += self.uart.read(n)
            self.t_letztes = t
            if self.t_erstes is None:
                self.t_erstes = t

        fertig = []
        while len(self.buf) >= self.laenge:
            fertig.append(self.buf[:self.laenge])
            self.buf = self.buf[self.laenge:]
        return fertig


class Sender:

    def __init__(self, uart, daten):
        self.uart = uart
        self.daten = daten
        self.puffer = Puffer(uart, LAENGE_ACK)
        self.i = 0                  # aktueller Frame
        self.gesendet = 0
        self.acks_verworfen = 0
        self.fertig = False
        self.senden()

    def senden(self):
        seq = self.i % SEQ_ANZAHL
        self.uart.write(crc_daten.encode(seq_bytes(seq) + block(self.daten, self.i)))
        self.t_gesendet = jetzt()
        self.gesendet += 1

    def poll(self):
        if self.fertig:
            return
        for ack in self.puffer.frames():
            if crc_ack.check(ack) and seq_aus(ack) == self.i % SEQ_ANZAHL:
                self.i += 1
                if self.i == anzahl_frames(self.daten):
                    self.fertig = True
                else:
                    self.senden()
                return
            self.acks_verworfen += 1    # CRC-Fehler oder altes ACK

        if diff(jetzt(), self.t_gesendet) > config.TIMEOUT_MS:
            self.puffer.buf = b""
            self.senden()               # Wiederholung


class Empfaenger:

    def __init__(self, uart, original):
        self.uart = uart
        self.original = original    # zum Erkennen unerkannter Fehler
        self.puffer = Puffer(uart, LAENGE_DATEN)
        self.n = anzahl_frames(original)
        self.i = 0                  # naechster erwarteter Frame
        self.fertig = False
        self.gesamt = 0
        self.korrekt = 0
        self.erkannt = 0
        self.unerkannt = 0
        self.wiederholt = 0
        self.seq_falsch = 0

    def ack(self, seq):
        self.uart.write(crc_ack.encode(seq_bytes(seq)))

    def poll(self):
        for frame in self.puffer.frames():
            self.verarbeiten(frame)

        # nach dem letzten Frame warten, ob er wiederholt wird (ACK verloren)
        if self.i == self.n and diff(jetzt(), self.puffer.t_letztes) > config.NACHLAUF_MS:
            self.fertig = True

    def verarbeiten(self, frame):
        self.gesamt += 1
        seq = seq_aus(frame)

        if not crc_daten.check(frame):
            self.erkannt += 1               # kein ACK -> A wiederholt

        elif self.i < self.n and seq == self.i % SEQ_ANZAHL:
            if frame[HEADER:HEADER + NUTZ] == block(self.original, self.i):
                self.korrekt += 1
            else:
                self.unerkannt += 1         # CRC hat den Fehler nicht bemerkt
            self.ack(seq)
            self.i += 1

        elif self.i > 0 and seq == (self.i - 1) % SEQ_ANZAHL:
            self.wiederholt += 1            # unser ACK ging verloren
            self.ack(seq)

        else:
            self.seq_falsch += 1            # unerkannter Fehler in der Seq

    def dauer_ms(self):
        return diff(self.puffer.t_letztes, self.puffer.t_erstes)

    def ausgeben(self):
        print("Frames noetig:          ", self.n)
        print("Uebertragungen gesamt:  ", self.gesamt)
        print("korrekt:                ", self.korrekt)
        print("Fehler erkannt:         ", self.erkannt)
        print("Fehler unerkannt:       ", self.unerkannt)
        print("Wiederholung letzter Fr.", self.wiederholt)
        print("falsche Seq:            ", self.seq_falsch)
        print("Dauer [ms]:             ", self.dauer_ms())
        print("Overhead pro Frame:     ", LAENGE_DATEN - NUTZ, "von", LAENGE_DATEN, "Byte")
