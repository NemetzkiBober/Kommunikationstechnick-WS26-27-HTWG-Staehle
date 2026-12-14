# Schritt 1+2 auf Device A: Datei ohne Protokoll senden. Zuerst test_b.py starten!

import time
from machine import UART, Pin
import config

uart = UART(0, baudrate=config.BAUD, tx=Pin(0), rx=Pin(1))
with open(config.DATEI, "rb") as f:
    daten = f.read()[:config.MAX_BYTES]

time.sleep(2)
uart.write(daten)
print(len(daten), "Byte gesendet")
