# Einstellungen fuer Device A und B - muss auf beiden Picos gleich sein!

from crc import CRC5, CRC8, CRC16

BAUD = 115200          # wie auf dem Mega
DATEI = "rfc2324.txt"
MAX_BYTES = None       # None = ganze Datei, z.B. 200 zum Debuggen

K_BITS = 64            # Nutzdaten pro Frame in Bit (Vielfaches von 8)
SEQ_BITS = 8           # Bits fuer die Sequenznummer
G_DATEN = CRC5         # Generatorpolynom fuer Datenframes
G_ACK = CRC5           # Generatorpolynom fuer ACKs

TIMEOUT_MS = 20        # A wiederholt den Frame, wenn so lange kein ACK kommt
LUECKE_MS = 5          # nach dieser Pause wird ein angefangener Frame verworfen
NACHLAUF_MS = 500      # B wartet nach dem letzten Frame noch auf Wiederholungen
