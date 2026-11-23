"""Aufgabe 5: Simulation der Übertragungsstrecke und Simulationsstudie (Szenarien 1-3)."""
from collections import Counter
from math import comb

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from blockcode import BlockCode, BSC, Source, Encoder, Decoder
from aufgabe4_test import P_HAMMING_7_4, P_10_3

P_11_4 = [[1, 1, 1, 1, 0, 0, 0],
          [0, 0, 1, 1, 1, 1, 0],
          [1, 0, 1, 0, 1, 0, 1],
          [0, 1, 0, 1, 0, 1, 1]]


# ---------------------------------------------------------------------------
# 5.1 Übertragung einer Nachricht
# ---------------------------------------------------------------------------
def transmit(source, encoder, channel, decoder):
    """Überträgt eine Nachricht und liefert die Auswertung (a-d) als dict."""
    m = source()                       # 1. Quelle
    c = encoder(m)                     # 2. Kanalcodierung (Sender)
    r = channel(c)                     # 3. Übertragungskanal
    m_hat, n_corr = decoder(r)         # 4. Kanalcodierung (Empfänger)
    c_hat = decoder.last_codeword
    return {                           # 5. Auswertung
        "errors_before": int(np.sum(c != r)),             # a) Bitfehler vor Korrektur
        "corrected": decoder.last_corrected,              # b) Korrektur durchgeführt?
        "decodable": m_hat is not None,                   #    Syndrom 0 oder in Tabelle
        "n_corrected": n_corr,                            # c) Anzahl korrigierter Bits
        "errors_after": int(np.sum(c != c_hat)),          # d) Bitfehler nach Korrektur
        "message_ok": m_hat is not None and np.array_equal(m, m_hat),
    }


# ---------------------------------------------------------------------------
# 5.2 Simulationsstudie
# ---------------------------------------------------------------------------
def simulate(code, channel, N):
    src, enc, dec = Source(code.k), Encoder(code), Decoder(code)
    results = [transmit(src, enc, channel, dec) for _ in range(N)]

    error_free = sum(r["errors_before"] == 0 for r in results)
    corrected = sum(r["corrected"] for r in results)
    # fehlerbehaftet, aber nicht korrigiert: Syndrom nicht in der Tabelle
    # (+ unerkannte Fehler mit Syndrom 0, die ebenfalls nicht korrigiert werden)
    not_corrected = sum(r["errors_before"] > 0 and not r["corrected"] for r in results)
    undetected = sum(r["errors_before"] > 0 and r["decodable"] and not r["corrected"] for r in results)
    success = sum(r["errors_before"] > 0 and r["errors_after"] == 0 for r in results)
    faulty = sum(r["errors_after"] > 0 for r in results)
    msg_err = sum(not r["message_ok"] for r in results)

    return {
        "N": N,
        "fehlerfrei": error_free,
        "korrigiert": corrected,
        "nicht_korrigiert": not_corrected,
        "davon_unerkannt": undetected,
        "erfolgreich_korrigiert": success,
        "fehlerhaft_korrigiert": faulty,
        "nachricht_fehlerhaft": msg_err,
        "dist_errors_before": Counter(r["errors_before"] for r in results),
        "dist_n_corrected": Counter(r["n_corrected"] for r in results),
        "dist_errors_after": Counter(r["errors_after"] for r in results),
    }


def print_stats(title, s):
    N = s["N"]
    print("=" * 64)
    print(title)
    for key in ["fehlerfrei", "korrigiert", "nicht_korrigiert", "davon_unerkannt",
                "erfolgreich_korrigiert", "fehlerhaft_korrigiert", "nachricht_fehlerhaft"]:
        print(f"  {key:<24}{s[key]:>7}  ({s[key]/N:7.2%})")
    for key in ["dist_errors_before", "dist_n_corrected", "dist_errors_after"]:
        print(f"  {key:<24}{dict(sorted(s[key].items()))}")


def plot_scenario(s, title, filename):
    N = s["N"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    labels1 = ["fehlerfrei", "korrigiert", "fehlerbehaftet,\nnicht korrigiert"]
    vals1 = [s["fehlerfrei"] / N, s["korrigiert"] / N, s["nicht_korrigiert"] / N]
    labels2 = ["fehlerfrei", "erfolgreich\nkorrigiert", "fehlerhaft\n(Restfehler)"]
    vals2 = [s["fehlerfrei"] / N, s["erfolgreich_korrigiert"] / N, s["fehlerhaft_korrigiert"] / N]

    for ax, labels, vals, sub in [(axes[0], labels1, vals1, "Korrektur durchgeführt?"),
                                  (axes[1], labels2, vals2, "Korrektur erfolgreich?")]:
        bars = ax.bar(labels, vals, color=["#4C72B0", "#55A868", "#C44E52"])
        ax.bar_label(bars, labels=[f"{v:.1%}" for v in vals])
        ax.set_ylim(0, 1.08)
        ax.set_ylabel("Anteil der Nachrichten")
        ax.set_title(sub)

    ax = axes[2]
    dists = [("Bitfehler vor Korrektur", s["dist_errors_before"]),
             ("korrigierte Bits", s["dist_n_corrected"]),
             ("Bitfehler nach Korrektur", s["dist_errors_after"])]
    xmax = max(max(d.keys()) for _, d in dists)
    x = np.arange(xmax + 1)
    w = 0.27
    for i, (lab, d) in enumerate(dists):
        ax.bar(x + (i - 1) * w, [d.get(v, 0) / N for v in x], w, label=lab)
    ax.set_xticks(x)
    ax.set_xlabel("Anzahl Bits")
    ax.set_ylabel("Anteil der Nachrichten")
    ax.set_title("Verteilungen")
    ax.legend()

    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(filename, dpi=130)
    plt.close(fig)


def p_residual_theory(n, t, p):
    """Restfehlerwahrscheinlichkeit bei Korrektur aller Muster mit <= t Fehlern."""
    return 1 - sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(t + 1))


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    np.random.seed(42)
    N = 10000

    # 5.3 Szenario 1
    code1 = BlockCode(P_HAMMING_7_4, max_corr_bits=1)
    s1 = simulate(code1, BSC(0.05), N)
    print_stats(f"Szenario 1: (7,4)-Hamming, t=1, BSC p=5%, N={N}", s1)
    print(f"  Theorie Restfehler: {p_residual_theory(7, 1, 0.05):.2%}")
    plot_scenario(s1, f"Szenario 1: (7,4)-Hamming-Code, t = 1, BSC mit p = 5 %  (N = {N})",
                  "szenario1.png")

    # 5.4 Szenario 2
    code2 = BlockCode(P_10_3, max_corr_bits=2)
    s2 = simulate(code2, BSC(0.15), N)
    print_stats(f"Szenario 2: (10,3)-Code, t=2, BSC p=15%, N={N}", s2)
    print(f"  Theorie Restfehler: {p_residual_theory(10, 2, 0.15):.2%}")
    plot_scenario(s2, f"Szenario 2: (10,3)-Code, t = 2, BSC mit p = 15 %  (N = {N})",
                  "szenario2.png")

    # 5.5 Szenario 3
    probs = [0.001, 0.002, 0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2]
    codes = [("(7,4)-Hamming, t=1", BlockCode(P_HAMMING_7_4, 1), "o-"),
             ("(11,4)-Code, t=2", BlockCode(P_11_4, 2), "s-")]
    N3 = 1000
    pp = np.logspace(-3, np.log10(0.2), 200)

    fig, ax = plt.subplots(figsize=(8, 5.5))
    print("=" * 64)
    print(f"Szenario 3: Restfehlerwahrscheinlichkeit (Nachricht falsch/nicht dekodierbar), N={N3}")
    print(f"{'p':>7} | " + " | ".join(f"{name:>20}" for name, _, _ in codes))
    table = {name: [] for name, _, _ in codes}
    for p in probs:
        row = []
        for name, code, _ in codes:
            s = simulate(code, BSC(p), N3)
            table[name].append(s["nachricht_fehlerhaft"] / N3)
            row.append(f"{s['nachricht_fehlerhaft']/N3:>20.3%}")
        print(f"{p:>7.3f} | " + " | ".join(row))

    for (name, code, style), color in zip(codes, ["#4C72B0", "#C44E52"]):
        sim = np.array(table[name])
        mask = sim > 0                                 # log-Achse: Nullen auslassen
        ax.plot(np.array(probs)[mask], sim[mask], style[0], color=color,
                label=f"{name} – Simulation")
        ax.plot(pp, [p_residual_theory(code.n, code.max_corr_bits, p) for p in pp],
                "-", color=color, alpha=0.6, label=f"{name} – Theorie")
    ax.plot(pp, 1 - (1 - pp)**4, "k--", alpha=0.6, label="uncodiert (4 Bit)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(1e-7, 1)
    ax.set_xlabel("Bitfehlerwahrscheinlichkeit p")
    ax.set_ylabel("Restfehlerwahrscheinlichkeit (Nachricht)")
    ax.set_title(f"Szenario 3: Restfehlerwahrscheinlichkeit, je {N3} Nachrichten")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig("szenario3.png", dpi=130)
