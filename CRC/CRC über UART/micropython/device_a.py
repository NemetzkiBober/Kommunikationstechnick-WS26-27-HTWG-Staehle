# Device A: sendet die Datei mit Stop-and-Wait. Zuerst Device B starten!

import time
from machine import UART, Pin
import config
from protokoll import Sender, anzahl_frames

uart = UART(0, baudrate=config.BAUD, tx=Pin(0), rx=Pin(1), rxbuf=4096)
with open(config.DATEI, "rb") as f:
    daten = f.read()[:config.MAX_BYTES]

time.sleep(2)
sender = Sender(uart, daten)
while not sender.fertig:
    sender.poll()

print("Frames gesendet:", sender.gesendet)
print("davon Wiederholungen:", sender.gesendet - anzahl_frames(daten))
print("ACKs verworfen:", sender.acks_verworfen)
