# Simulationsstudie (Aufgabe 1.3)
import matplotlib.pyplot as plt
from crc import CRC, CRC5, CRC16, simulate_crc

M = 10000
s = 10
k_werte = [11, 64, 256]
f_werte = range(1, 16)

polynome = {
    "CRC-5:  D^5 + D^2 + 1": CRC5,
    "CRC-16: D^16 + D^12 + D^2 + 1": CRC16,
}

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

for ax, (name, g) in zip(axes, polynome.items()):
    crc = CRC(g)
    print(name)
    for k in k_werte:
        prozent = []
        for f in f_werte:
            unerkannt = simulate_crc(crc, k, M, f, s)
            prozent.append(100 * unerkannt / M)
        print("  k =", k, prozent)
        ax.plot(f_werte, prozent, marker="o", label=f"k = {k}")

    ax.set_title(name)
    ax.set_xlabel("Anzahl Bitfehler f")
    ax.set_ylabel("nicht erkannte Fehler [%]")
    ax.set_xticks(list(f_werte))
    ax.grid(True)
    ax.legend()

plt.tight_layout()
plt.savefig("crc_studie.png", dpi=150)
plt.show()
