"""Simulationsstudie (Aufgabe 1.3): unerkannte Fehler vs. Anzahl Bitfehler f."""
import csv
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from crc import CRC, simulate_crc

K_VALUES = [11, 64, 256]
M = 10000
SEED = 10
F_VALUES = list(range(1, 16))
CODES = {
    "CRC-5  $D^5+D^2+1$": CRC("CRC-5/USB"),
    "CRC-16 $D^{16}+D^{12}+D^2+1$": CRC("CRC-16/BLATT"),
    # Zusatz zum Vergleich: CRC-16-CCITT aus der Vorlesung
    "Zusatz: CRC-16-CCITT $D^{16}+D^{12}+D^5+1$": CRC("CRC-16/CCITT"),
}

rows = []
t0 = time.time()
for name, crc in CODES.items():
    for k in K_VALUES:
        for f in F_VALUES:
            ok = simulate_crc(crc, k, M, f, SEED)
            rows.append((name, crc.g, k, f, ok, 100.0 * ok / M))
        print(name, k, [r[4] for r in rows[-len(F_VALUES):]], "%.1fs" % (time.time() - t0))

with open("ergebnisse.csv", "w", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["code", "g", "k", "f", "unerkannt", "unerkannt_prozent"])
    w.writerows(rows)

fig, axes = plt.subplots(1, 3, figsize=(17, 4.8), sharey=False)
markers = {11: "o", 64: "s", 256: "^"}
for ax, (name, crc) in zip(axes, CODES.items()):
    for k in K_VALUES:
        ys = [r[5] for r in rows if r[0] == name and r[2] == k]
        ax.plot(F_VALUES, ys, marker=markers[k], label="k = %d Bit" % k)
    ax.axhline(100 * 2 ** -crc.pbits, color="gray", ls="--", lw=1,
               label=r"$2^{-%d}$ = %.4g %%" % (crc.pbits, 100 * 2 ** -crc.pbits))
    ax.set_title(name, fontsize=10)
    ax.set_xlabel("Anzahl Bitfehler f pro Codewort")
    ax.set_ylabel("nicht erkannte Fehler [%]")
    ax.set_xticks(F_VALUES)
    ax.grid(alpha=0.3)
    ax.legend()
fig.suptitle("Anteil unerkannter Übertragungsfehler (M = %d, Seed = %d)" % (M, SEED))
fig.tight_layout()
fig.savefig("crc_studie.png", dpi=150)
print("fertig in %.1fs" % (time.time() - t0))
