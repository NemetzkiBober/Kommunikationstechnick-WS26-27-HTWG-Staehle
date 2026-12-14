# Schritt 1+2 auf Device B: Datei empfangen, mit dem Original vergleichen
# und die Bitfehlerwahrscheinlichkeit messen.

import time
from machine import UART, Pin
import config

uart = UART(0, baudrate=config.BAUD, tx=Pin(0), rx=Pin(1), rxbuf=4096)
with open(config.DATEI, "rb") as f:
    original = f.read()[:config.MAX_BYTES]

empfangen = bytearray()
t_letztes = None
print("Warte auf Daten ...")
while len(empfangen) < len(original):
    if uart.any():
        empfangen += uart.read()
        t_letztes = time.ticks_ms()
    elif t_letztes and time.ticks_diff(time.ticks_ms(), t_letztes) > 2000:
        break                           # 2 s nichts mehr gekommen

fehler = 0
for a, b in zip(empfangen, original):
    fehler += bin(a ^ b).count("1")     # Anzahl unterschiedlicher Bits

print("Empfangen:", len(empfangen), "von", len(original), "Byte")
print("Bitfehler:", fehler)
print("gemessene BER:", fehler / (8 * len(empfangen)))
