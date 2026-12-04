# Simulationsstudie (Aufgabe 1.3) - lesbare Version
import matplotlib.pyplot as plt
from crc import CRC, CRC5, CRC16, simulate_crc

ANZAHL_NACHRICHTEN = 10000          # M
SEED = 10                           # s
NACHRICHTEN_LAENGEN = [11, 64, 256] # k
FEHLER_ANZAHLEN = list(range(1, 16))  # f = 1..15

polynome = {
    "CRC-5:  D^5 + D^2 + 1": CRC5,
    "CRC-16: D^16 + D^12 + D^2 + 1": CRC16,
}

fig, diagramme = plt.subplots(1, 2, figsize=(12, 4.5))

for diagramm, (name, generator_bits) in zip(diagramme, polynome.items()):
    crc = CRC(generator_bits)
    print(name)

    for nachrichten_laenge in NACHRICHTEN_LAENGEN:
        prozent_unerkannt = []
        for fehler_anzahl in FEHLER_ANZAHLEN:
            unerkannt = simulate_crc(crc, nachrichten_laenge, ANZAHL_NACHRICHTEN,
                                     fehler_anzahl, SEED)
            prozent_unerkannt.append(100 * unerkannt / ANZAHL_NACHRICHTEN)

        print("  k =", nachrichten_laenge, prozent_unerkannt)
        diagramm.plot(FEHLER_ANZAHLEN, prozent_unerkannt, marker="o",
                      label=f"k = {nachrichten_laenge}")

    diagramm.set_title(name)
    diagramm.set_xlabel("Anzahl Bitfehler f")
    diagramm.set_ylabel("nicht erkannte Fehler [%]")
    diagramm.set_xticks(FEHLER_ANZAHLEN)
    diagramm.grid(True)
    diagramm.legend()

plt.tight_layout()
plt.savefig("crc_studie.png", dpi=150)
plt.show()
