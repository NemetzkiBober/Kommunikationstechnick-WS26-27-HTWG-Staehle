# CRC über UART – Schritte 1–6

```
Device A (Pico) --Daten--> Mega (kippt Bits) --Daten--> Device B (Pico)
                <--ACKs---                   <--ACKs---
```

| Datei | Gerät | Inhalt |
|---|---|---|
| `pico/crc.py` | A + B | unveränderte Kopie von `../crc.py` |
| `pico/config.py` | A + B | alle Einstellungen, auf beiden Picos gleich |
| `pico/protokoll.py` | A + B | Frames, Sender, Empfänger mit Statistik |
| `pico/device_a.py` / `device_b.py` | A / B | Stop-and-Wait (Schritte 3–6) |
| `pico/test_a.py` / `test_b.py` | A / B | Übertragung ohne Protokoll, misst die BER (Schritte 1–2) |
| `pico/rfc2324.txt` | A + B | **noch selbst dazulegen** |
| `mega_stoerer/mega_stoerer.ino` | Mega | Weiterleitung mit Bitfehlern |
| `pc/sim_stop_and_wait.py` | PC | Test des Protokolls ohne Hardware |

Auf jeden Pico kommen `crc.py`, `config.py`, `protokoll.py`, `rfc2324.txt` und das jeweilige Programm.
Immer zuerst B starten, dann A.

## Schritte 1–2: UART und Bitfehler

Im Sketch `ber` einstellen (BER × 65536, `0` = fehlerfrei), dann `test_b.py` und `test_a.py` starten.
B gibt die gemessene BER aus. Der Mega gibt beim Start aus, wie lange die Bitfehlererzeugung pro Byte braucht.

`random(65536)` aus dem Tipp ist zu langsam (im AVR-Simulator ca. 716 µs pro Byte, bei 115200 Baud sind
nur 87 µs Zeit). Darum verwendet der Sketch einen einfachen eigenen Zufallsgenerator (ca. 40 µs).

## Schritte 3–6: Stop-and-Wait

```
Datenframe: | Seq (1 Byte) | Nutzdaten (8 Byte) | CRC-5 (1 Byte) |
ACK:        | Seq (1 Byte) | CRC-5 (1 Byte) |
```

- **A** sendet einen Frame und wartet auf das ACK mit derselben Seq. Kommt es nicht innerhalb von `TIMEOUT_MS`,
  sendet A den Frame noch einmal.
- **B** prüft den CRC. Ist er falsch, wird der Frame verworfen und B sendet kein ACK. Mit der erwarteten Seq wird der
  Frame angenommen und bestätigt. Kommt der vorige Frame noch einmal, war das ACK kaputt, und B bestätigt erneut.
  Jede andere Seq zählt als „falsche Seq“.
- **ACKs bekommen auch einen CRC**, sonst könnte ein gestörtes ACK den falschen Frame bestätigen.
- **8 Bit Seq** statt 1 Bit, damit B eine Wiederholung von einer völlig falschen Seq unterscheiden kann.
- Alle Frames sind gleich lang. Gehen doch Bytes verloren, wird ein halber Frame nach `LUECKE_MS` Pause verworfen.

B zählt, was das Blatt verlangt: alle Übertragungen, korrekte, erkannte und unerkannte Fehler (Vergleich mit dem
Original), Wiederholungen des letzten Frames, falsche Seq und die Dauer vom ersten bis zum letzten Byte.

**k = 64 ist in Bit gemeint** (wie in der letzten Übung), also 8 Byte Nutzdaten. Für 64 Byte `K_BITS = 512`
und `TIMEOUT_MS` erhöhen.

## Simulation (`python3 pc/sim_stop_and_wait.py`)

Mit einem Ersatztext (17 708 Byte), k = 64, CRC-5, 115200 Baud, ohne Rechenzeit der Picos:

| BER | gesamt | korrekt | erkannt | unerkannt | wiederholt | falsche Seq | Dauer |
|---|---|---|---|---|---|---|---|
| 0 | 2214 | 2214 | 0 | 0 | 0 | 0 | 2,7 s |
| 1e-4 | 2232 | 2214 | 13 | 0 | 5 | 0 | 3,1 s |
| 1e-3 | 2477 | 2213 | 217 | 1 | 46 | 0 | 8,0 s |
| 5e-3 | 3636 | 2212 | 1249 | 2 | 172 | 1 | 31,2 s |
| 1e-2 | 5886 | 2202 | 3241 | 12 | 427 | 4 | 76,2 s |

## Hinweise

- Der Mega erreicht 115200 Baud nur mit 2,1 % Abweichung. Treten schon bei `ber = 0` Fehler auf, 57600 versuchen.
- Kommen bei `ber = 0` Wiederholungen vor, ist `TIMEOUT_MS` zu kurz.
- Der Code ist kompiliert und simuliert, aber noch nicht auf echter Hardware gelaufen.
