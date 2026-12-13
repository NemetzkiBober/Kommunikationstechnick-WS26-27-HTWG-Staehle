# Device B: empfaengt die Datei mit Stop-and-Wait und wertet aus.
# B braucht die Original-Datei, um unerkannte Fehler zu zaehlen.

from machine import UART, Pin
import config
from protokoll import Empfaenger

uart = UART(0, baudrate=config.BAUD, tx=Pin(0), rx=Pin(1), rxbuf=4096)
with open(config.DATEI, "rb") as f:
    original = f.read()[:config.MAX_BYTES]

empf = Empfaenger(uart, original)
print("Warte auf", empf.n, "Frames ...")
while not empf.fertig:
    empf.poll()

empf.ausgeben()
