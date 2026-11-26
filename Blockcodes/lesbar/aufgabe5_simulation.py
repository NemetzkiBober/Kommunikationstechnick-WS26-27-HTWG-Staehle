"""
LESBARE KOPIE von aufgabe5_simulation.py – nur zum Durchgehen/Verstehen.

Aufgabe 5: Simulation der Übertragungsstrecke und Simulationsstudie (Szenarien 1-3).
Ablauf pro Nachricht:  Quelle -> Encoder -> Kanal -> Decoder -> Auswertung
"""
from collections import Counter
from math import comb

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from blockcode import BlockCode, BinaerSymmetrischerKanal, Quelle, Encoder, Decoder
from aufgabe4_test import P_HAMMING_7_4, P_CODE_10_3

# (11,4)-Code: 4 Nutzbits, 7 Prüfbits, korrigiert bis zu 2 Fehler
P_CODE_11_4 = [[1, 1, 1, 1, 0, 0, 0],
               [0, 0, 1, 1, 1, 1, 0],
               [1, 0, 1, 0, 1, 0, 1],
               [0, 1, 0, 1, 0, 1, 1]]


# ---------------------------------------------------------------------------
# 5.1 Übertragung einer Nachricht
# ---------------------------------------------------------------------------
def nachricht_uebertragen(quelle, encoder, kanal, decoder):
    """Überträgt eine Nachricht und liefert die Auswertung (a-d) als dict."""
    gesendete_nachricht = quelle()                                   # 1. Quelle
    gesendetes_codewort = encoder(gesendete_nachricht)               # 2. Kanalcodierung (Sender)
    empfangenes_codewort = kanal(gesendetes_codewort)                # 3. Übertragungskanal
    dekodierte_nachricht, anzahl_korrigiert = decoder(empfangenes_codewort)  # 4. Kanalcodierung (Empfänger)
    codewort_nach_korrektur = decoder.letztes_codewort

    return {                                                         # 5. Auswertung
        # a) Bitfehler vor der Korrektur
        "bitfehler_vorher": int(np.sum(gesendetes_codewort != empfangenes_codewort)),
        # b) wurde eine Korrektur durchgeführt?
        "korrektur_durchgefuehrt": decoder.letzte_korrektur_erfolgt,
        #    Syndrom 0 oder in der Tabelle -> Decoder liefert eine Nachricht
        "dekodierbar": dekodierte_nachricht is not None,
        # c) Anzahl korrigierter Bits
        "anzahl_korrigierte_bits": anzahl_korrigiert,
        # d) Bitfehler im Codewort nach der Korrektur
        "bitfehler_nachher": int(np.sum(gesendetes_codewort != codewort_nach_korrektur)),
        # zusätzlich: ist die Nachricht am Ende richtig?
        "nachricht_korrekt": dekodierte_nachricht is not None
                             and np.array_equal(gesendete_nachricht, dekodierte_nachricht),
    }


# ---------------------------------------------------------------------------
# 5.2 Simulationsstudie
# ---------------------------------------------------------------------------
def simulieren(blockcode, kanal, anzahl_nachrichten):
    quelle = Quelle(blockcode.anzahl_nutzbits)
    encoder = Encoder(blockcode)
    decoder = Decoder(blockcode)
    ergebnisse = [nachricht_uebertragen(quelle, encoder, kanal, decoder)
                  for _ in range(anzahl_nachrichten)]

    # 1. fehlerfrei übertragen
    fehlerfrei = sum(e["bitfehler_vorher"] == 0 for e in ergebnisse)
    # 2. korrigiert
    korrigiert = sum(e["korrektur_durchgefuehrt"] for e in ergebnisse)
    # 3. fehlerbehaftet, aber nicht korrigiert (Syndrom nicht in Tabelle
    #    + unerkannte Fehler mit Syndrom 0, die ebenfalls nicht korrigiert werden)
    nicht_korrigiert = sum(e["bitfehler_vorher"] > 0 and not e["korrektur_durchgefuehrt"]
                           for e in ergebnisse)
    #    davon unerkannt: Fehler vorhanden, aber Syndrom = 0
    davon_unerkannt = sum(e["bitfehler_vorher"] > 0 and e["dekodierbar"]
                          and not e["korrektur_durchgefuehrt"] for e in ergebnisse)
    # 4. erfolgreich korrigiert (Fehler vorher, keine Fehler nachher)
    erfolgreich_korrigiert = sum(e["bitfehler_vorher"] > 0 and e["bitfehler_nachher"] == 0
                                 for e in ergebnisse)
    # 5. fehlerhaft (nach der Korrektur noch Bitfehler vorhanden)
    fehlerhaft_korrigiert = sum(e["bitfehler_nachher"] > 0 for e in ergebnisse)
    # zusätzlich: Nachricht am Ende falsch oder nicht dekodierbar (= Restfehler)
    nachricht_fehlerhaft = sum(not e["nachricht_korrekt"] for e in ergebnisse)

    return {
        "anzahl_nachrichten": anzahl_nachrichten,
        "fehlerfrei": fehlerfrei,
        "korrigiert": korrigiert,
        "nicht_korrigiert": nicht_korrigiert,
        "davon_unerkannt": davon_unerkannt,
        "erfolgreich_korrigiert": erfolgreich_korrigiert,
        "fehlerhaft_korrigiert": fehlerhaft_korrigiert,
        "nachricht_fehlerhaft": nachricht_fehlerhaft,
        # 6.-8. Verteilungen als Counter
        "verteilung_bitfehler_vorher": Counter(e["bitfehler_vorher"] for e in ergebnisse),
        "verteilung_korrigierte_bits": Counter(e["anzahl_korrigierte_bits"] for e in ergebnisse),
        "verteilung_bitfehler_nachher": Counter(e["bitfehler_nachher"] for e in ergebnisse),
    }


def statistik_ausgeben(titel, statistik):
    anzahl = statistik["anzahl_nachrichten"]
    print("=" * 64)
    print(titel)
    for schluessel in ["fehlerfrei", "korrigiert", "nicht_korrigiert", "davon_unerkannt",
                       "erfolgreich_korrigiert", "fehlerhaft_korrigiert", "nachricht_fehlerhaft"]:
        print(f"  {schluessel:<24}{statistik[schluessel]:>7}  ({statistik[schluessel]/anzahl:7.2%})")
    for schluessel in ["verteilung_bitfehler_vorher", "verteilung_korrigierte_bits",
                       "verteilung_bitfehler_nachher"]:
        print(f"  {schluessel:<30}{dict(sorted(statistik[schluessel].items()))}")


def szenario_plotten(statistik, titel, dateiname):
    anzahl = statistik["anzahl_nachrichten"]
    abbildung, achsen = plt.subplots(1, 3, figsize=(16, 4.8))

    # Grafik 1: fehlerfrei / korrigiert / fehlerbehaftet aber nicht korrigiert
    beschriftungen_1 = ["fehlerfrei", "korrigiert", "fehlerbehaftet,\nnicht korrigiert"]
    anteile_1 = [statistik["fehlerfrei"] / anzahl,
                 statistik["korrigiert"] / anzahl,
                 statistik["nicht_korrigiert"] / anzahl]
    # Grafik 2: fehlerfrei / erfolgreich korrigiert / fehlerhaft
    beschriftungen_2 = ["fehlerfrei", "erfolgreich\nkorrigiert", "fehlerhaft\n(Restfehler)"]
    anteile_2 = [statistik["fehlerfrei"] / anzahl,
                 statistik["erfolgreich_korrigiert"] / anzahl,
                 statistik["fehlerhaft_korrigiert"] / anzahl]

    for achse, beschriftungen, anteile, untertitel in [
            (achsen[0], beschriftungen_1, anteile_1, "Korrektur durchgeführt?"),
            (achsen[1], beschriftungen_2, anteile_2, "Korrektur erfolgreich?")]:
        balken = achse.bar(beschriftungen, anteile, color=["#4C72B0", "#55A868", "#C44E52"])
        achse.bar_label(balken, labels=[f"{anteil:.1%}" for anteil in anteile])
        achse.set_ylim(0, 1.08)
        achse.set_ylabel("Anteil der Nachrichten")
        achse.set_title(untertitel)

    # Grafik 3: die drei Verteilungen nebeneinander
    achse = achsen[2]
    verteilungen = [("Bitfehler vor Korrektur", statistik["verteilung_bitfehler_vorher"]),
                    ("korrigierte Bits", statistik["verteilung_korrigierte_bits"]),
                    ("Bitfehler nach Korrektur", statistik["verteilung_bitfehler_nachher"])]
    groesster_wert = max(max(verteilung.keys()) for _, verteilung in verteilungen)
    x_positionen = np.arange(groesster_wert + 1)
    balkenbreite = 0.27
    for index, (beschriftung, verteilung) in enumerate(verteilungen):
        achse.bar(x_positionen + (index - 1) * balkenbreite,
                  [verteilung.get(wert, 0) / anzahl for wert in x_positionen],
                  balkenbreite, label=beschriftung)
    achse.set_xticks(x_positionen)
    achse.set_xlabel("Anzahl Bits")
    achse.set_ylabel("Anteil der Nachrichten")
    achse.set_title("Verteilungen")
    achse.legend()

    abbildung.suptitle(titel)
    abbildung.tight_layout()
    abbildung.savefig(dateiname, dpi=130)
    plt.close(abbildung)


def restfehler_theorie(anzahl_codebits, max_korrigierbar, bitfehlerwahrscheinlichkeit):
    """Restfehlerwahrscheinlichkeit, wenn alle Muster mit <= t Fehlern korrigiert werden:
       1 - P(höchstens t Fehler)  (Binomialverteilung)."""
    n, t, p = anzahl_codebits, max_korrigierbar, bitfehlerwahrscheinlichkeit
    wahrscheinlichkeit_korrigierbar = sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(t + 1))
    return 1 - wahrscheinlichkeit_korrigierbar


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    np.random.seed(42)
    ANZAHL_NACHRICHTEN = 10000

    # 5.3 Szenario 1: (7,4)-Hamming, 1 Fehler korrigierbar, BSC mit 5 %
    hamming_7_4 = BlockCode(P_HAMMING_7_4, max_korrigierbare_bits=1)
    statistik_1 = simulieren(hamming_7_4, BinaerSymmetrischerKanal(0.05), ANZAHL_NACHRICHTEN)
    statistik_ausgeben(f"Szenario 1: (7,4)-Hamming, t=1, BSC p=5%, N={ANZAHL_NACHRICHTEN}", statistik_1)
    print(f"  Theorie Restfehler: {restfehler_theorie(7, 1, 0.05):.2%}")
    szenario_plotten(statistik_1,
                     f"Szenario 1: (7,4)-Hamming-Code, t = 1, BSC mit p = 5 %  (N = {ANZAHL_NACHRICHTEN})",
                     "szenario1.png")

    # 5.4 Szenario 2: (10,3)-Code, 2 Fehler korrigierbar, BSC mit 15 %
    code_10_3 = BlockCode(P_CODE_10_3, max_korrigierbare_bits=2)
    statistik_2 = simulieren(code_10_3, BinaerSymmetrischerKanal(0.15), ANZAHL_NACHRICHTEN)
    statistik_ausgeben(f"Szenario 2: (10,3)-Code, t=2, BSC p=15%, N={ANZAHL_NACHRICHTEN}", statistik_2)
    print(f"  Theorie Restfehler: {restfehler_theorie(10, 2, 0.15):.2%}")
    szenario_plotten(statistik_2,
                     f"Szenario 2: (10,3)-Code, t = 2, BSC mit p = 15 %  (N = {ANZAHL_NACHRICHTEN})",
                     "szenario2.png")

    # 5.5 Szenario 3: Restfehler in Abhängigkeit der Bitfehlerwahrscheinlichkeit
    bitfehlerwahrscheinlichkeiten = [0.001, 0.002, 0.005, 0.01, 0.02, 0.03, 0.05,
                                     0.075, 0.1, 0.125, 0.15, 0.175, 0.2]
    codes = [("(7,4)-Hamming, t=1", BlockCode(P_HAMMING_7_4, 1), "o-"),
             ("(11,4)-Code, t=2", BlockCode(P_CODE_11_4, 2), "s-")]
    NACHRICHTEN_SZENARIO_3 = 1000
    p_werte_theorie = np.logspace(-3, np.log10(0.2), 200)   # feines Raster für die Theoriekurve

    abbildung, achse = plt.subplots(figsize=(8, 5.5))
    print("=" * 64)
    print(f"Szenario 3: Restfehlerwahrscheinlichkeit (Nachricht falsch/nicht dekodierbar), "
          f"N={NACHRICHTEN_SZENARIO_3}")
    print(f"{'p':>7} | " + " | ".join(f"{name:>20}" for name, _, _ in codes))

    restfehler_simuliert = {name: [] for name, _, _ in codes}
    for p in bitfehlerwahrscheinlichkeiten:
        zeile = []
        for name, blockcode, _ in codes:
            statistik = simulieren(blockcode, BinaerSymmetrischerKanal(p), NACHRICHTEN_SZENARIO_3)
            anteil = statistik["nachricht_fehlerhaft"] / NACHRICHTEN_SZENARIO_3
            restfehler_simuliert[name].append(anteil)
            zeile.append(f"{anteil:>20.3%}")
        print(f"{p:>7.3f} | " + " | ".join(zeile))

    for (name, blockcode, stil), farbe in zip(codes, ["#4C72B0", "#C44E52"]):
        simuliert = np.array(restfehler_simuliert[name])
        nicht_null = simuliert > 0                              # log-Achse: Nullen auslassen
        achse.plot(np.array(bitfehlerwahrscheinlichkeiten)[nicht_null], simuliert[nicht_null],
                   stil[0], color=farbe, label=f"{name} – Simulation")
        achse.plot(p_werte_theorie,
                   [restfehler_theorie(blockcode.anzahl_codebits, blockcode.max_korrigierbare_bits, p)
                    for p in p_werte_theorie],
                   "-", color=farbe, alpha=0.6, label=f"{name} – Theorie")
    # Vergleich: 4 Bit ohne Kanalcodierung
    achse.plot(p_werte_theorie, 1 - (1 - p_werte_theorie)**4, "k--", alpha=0.6, label="uncodiert (4 Bit)")
    achse.set_xscale("log")
    achse.set_yscale("log")
    achse.set_ylim(1e-7, 1)
    achse.set_xlabel("Bitfehlerwahrscheinlichkeit p")
    achse.set_ylabel("Restfehlerwahrscheinlichkeit (Nachricht)")
    achse.set_title(f"Szenario 3: Restfehlerwahrscheinlichkeit, je {NACHRICHTEN_SZENARIO_3} Nachrichten")
    achse.grid(True, which="both", alpha=0.3)
    achse.legend(fontsize=9)
    abbildung.tight_layout()
    abbildung.savefig("szenario3.png", dpi=130)
    plt.close(abbildung)
