# Labor Kommunikationstechnik – Cyclic Redundancy Check (Python)

Lösung und Erklärung zum Aufgabenblatt *„KT AIN CRC – Python – WS26“* (Prof. Dr. Dirk Staehle, HTWG Konstanz).

**Dateien in diesem Ordner**

| Datei | Inhalt |
|---|---|
| `crc.py` | Klasse `CRC` (Konstruktor, `encode()`, `check()`), Hilfsfunktionen, `simulate_crc()`, Selbsttests |
| `studie.py` | Simulationsstudie aus Aufgabe 1.3 inkl. Grafik |
| `crc_studie.png` | Ergebnisgrafik |
| `ergebnisse.csv` | alle Simulationsergebnisse als Tabelle (`;`-getrennt) |

Ausführen:

```bash
python3 crc.py      # Selbsttests -> "Alle Selbsttests bestanden."
python3 studie.py   # Simulationsstudie (~80 s), erzeugt crc_studie.png und ergebnisse.csv
```

---

## Inhalt

1. [Theorie: Was ist ein CRC?](#1-theorie-was-ist-ein-crc)
2. [Aufgabe 1.1 – CRC-Implementierung](#2-aufgabe-11--crc-implementierung)
3. [Aufgabe 1.2 – Simulation](#3-aufgabe-12--simulation)
4. [Aufgabe 1.3 – Simulationsstudie](#4-aufgabe-13--simulationsstudie)
5. [Zusammenfassung / Antworten für die Abgabe](#5-zusammenfassung--antworten-für-die-abgabe)

---

## 1. Theorie: Was ist ein CRC?

### 1.1 Wozu?

Bei jeder Übertragung (Funk, Kabel, Bus) können Bits kippen. Der **Cyclic Redundancy Check** ist ein
Verfahren zur **Fehlererkennung** (nicht zur Korrektur): Der Sender hängt an die Nachricht eine kurze
Prüfsumme (die *Parity-Bits*) an, der Empfänger prüft, ob Nachricht und Prüfsumme noch zusammenpassen.
Passt es nicht, wird das Paket verworfen und z. B. per NAK eine **Übertragungswiederholung** angefordert
(ARQ – so wie in der Einleitung des Blattes: „Datenübertragung mit Fehlererkennung und Übertragungswiederholung“).

CRCs werden in praktisch allen Protokollen verwendet: Ethernet/WLAN (CRC-32), Bluetooth/X.25 (CRC-16-CCITT),
USB (CRC-5 für Token-Pakete, CRC-16 für Datenpakete), CAN (CRC-15), LTE (CRC-24/16/8) usw.

### 1.2 Bits als Polynome

Eine Bitfolge wird als Polynom in der Variablen $D$ aufgefasst, die Bits sind die Koeffizienten
(höchstwertiges Bit = höchste Potenz):

$$1011 \;\hat=\; 1\cdot D^3 + 0\cdot D^2 + 1\cdot D + 1 = D^3 + D + 1$$

Gerechnet wird **modulo 2**: $1+1=0$, es gibt keinen Übertrag. Addition und Subtraktion sind daher
identisch und entsprechen bitweisem **XOR**. Eine Polynomdivision ist damit eine Folge von
„Schieben und XOR“ – genau das, was ein Prozessor (oder ein Schieberegister) billig kann.

### 1.3 Codierung

Gegeben:

- Generatorpolynom $g(D)$ vom Grad $r$ (z. B. $D^5+D^2+1$, $r=5$) → es entstehen **$r$ Parity-Bits**
- Nutzwort $u(D)$ mit $k$ Bits → Codewortlänge $n = k + r$

Das Codewort ist

$$x(D) = D^{r}\cdot u(D) + p(D), \qquad p(D) = D^{r}\cdot u(D) \bmod g(D)$$

Anschaulich: An die Nachricht werden $r$ Nullen angehängt ($D^r \cdot u$), das Ganze wird durch $g$
geteilt, und der **Divisionsrest** ersetzt die angehängten Nullen. Der Code ist **systematisch** – die
Nachricht steht unverändert vorne, die Prüfsumme hinten.

**Warum ist jedes Codewort durch $g(D)$ teilbar?** $D^r u(D) = q(D)\,g(D) + p(D)$. Modulo 2 gilt $+p = -p$, also
$x(D) = D^r u(D) + p(D) = q(D)\,g(D)$ ⇒ $x(D) \bmod g(D) = 0$.

**Beispiel aus der Vorlesung** ($g = 1011 = D^3+D+1$, $u = 0110$):

```
0110000 / 1011          (u mit 3 angehängten Nullen)
 1011
 ----
  1110
  1011
  ----
   1010
   1011
   ----
      1  -> p = 001     Codewort x = 0110 | 001
```

### 1.4 Fehlererkennung

Empfangen wird $y(D) = x(D) + e(D)$, wobei $e(D)$ das Fehlermuster ist (1 = Bit gekippt).
Der Empfänger berechnet das **Syndrom**

$$s(D) = y(D) \bmod g(D) = \underbrace{x(D) \bmod g(D)}_{=0} + e(D) \bmod g(D) = e(D) \bmod g(D)$$

- $s \neq 0$ → Fehler erkannt.
- $s = 0$ → Paket wird als korrekt akzeptiert.

**Ein Fehler bleibt genau dann unerkannt, wenn das Fehlermuster $e(D)$ selbst ein Vielfaches von
$g(D)$ ist**, also zufällig wieder ein gültiges Codewort ergibt. Das ist die zentrale Aussage, mit der man
alle Ergebnisse der Simulationsstudie erklären kann.

### 1.5 Eigenschaften – welche Fehler werden sicher erkannt?

| Eigenschaft von $g(D)$ | erkannte Fehler |
|---|---|
| mehr als ein Term (z. B. „$+1$“ am Ende) | **alle Einzelbitfehler** ($e=D^i$ ist nie durch $g$ teilbar) |
| enthält den Term $+1$ | **alle Bursts der Länge $\le r$** |
| hat den Faktor $(D+1)$ (⇔ gerade Anzahl Terme) | **alle Fehler mit ungerader Anzahl Bits** |
| Periode $T$ (kleinstes $T$ mit $g \mid D^T+1$) und $n \le T$ | **alle 2-Bit-Fehler**. Ist $n>T$, bleiben 2-Bit-Fehler im Abstand $T, 2T, \dots$ unerkannt |
| sonst (viele zufällige Fehler) | unerkannt mit Wahrscheinlichkeit ≈ $2^{-r}$ |

Die letzte Zeile ist die Faustregel: Bei „zufälligem Müll“ ist der Rest ein zufälliger $r$-Bit-Wert, und
nur der Wert 0 wird akzeptiert → $2^{-r}$ (CRC-5: 3,125 %, CRC-16: 0,0015 %).

### 1.6 Hardware und Software

In Hardware wird die Division mit einem **rückgekoppelten Schieberegister** realisiert (ein Bit pro Takt,
XOR-Gatter an den Stellen, an denen $g$ eine 1 hat). In Software wäre bitweises Arbeiten auf der
ganzen Nachricht umständlich; deshalb verarbeitet der Algorithmus aus der Vorlesung die Nachricht
**byteweise** („Simple Approach“, siehe sunshine2k.de). Eine weitere Beschleunigung wäre eine
Tabelle mit den 256 vorberechneten Resten („Table-Driven Approach“).

---

## 2. Aufgabe 1.1 – CRC-Implementierung

### 2.1 Verwendete Generatorpolynome

Aus dem CRC-Katalog (reveng.sourceforge.io), jeweils als Binärstring mit führender 1:

| Name | $g(D)$ | Binär | Verwendung |
|---|---|---|---|
| CRC-4/G-704 | $D^4+D+1$ | `10011` | ITU G.704 |
| CRC-5/USB | $D^5+D^2+1$ | `100101` | USB Token-Pakete |
| CRC-6/G-704 | $D^6+D+1$ | `1000011` | ITU G.704 |
| CRC-8/SMBUS | $D^8+D^2+D+1$ | `100000111` | SMBus, ATM-HEC |
| CRC-16/CCITT | $D^{16}+D^{12}+D^5+1$ | `10001000000100001` | X.25, Bluetooth, GPRS |
| CRC-16/ARC | $D^{16}+D^{15}+D^2+1$ | `11000000000000101` | CRC-16-ANSI, USB-Daten |
| CRC-16/BLATT | $D^{16}+D^{12}+D^2+1$ | `10001000000000101` | Polynom aus Aufgabe 1.3 |

Damit sind 4, 5, 6, 8 und 16 Bit abgedeckt. Statt eines Namens kann man dem Konstruktor auch direkt
einen Binärstring übergeben, z. B. `CRC("1011")`.

### 2.2 Konstruktor

```python
def __init__(self, g):
    if g in POLYNOMIALS: g = POLYNOMIALS[g]
    self.g = g
    self.pbits = len(g) - 1                 # r = Grad von g = Anzahl Parity-Bits
    self.nbytes = (self.pbits + 7) // 8     # CRC wird in ganzen Bytes übertragen
    self.bits2byte = max(0, 8 - self.pbits) # wie viele Bits bis zum vollen Byte fehlen
    self.gen_poly = int(g, 2) << self.bits2byte
    self.width = max(8, self.pbits)         # Breite des CRC-Registers
    self.bitmask = 1 << self.width          # das Bit, das beim Schieben "herausfällt"
    self.regmask = (1 << self.width) - 1
```

Alles, was nur vom Polynom abhängt, wird einmal im Konstruktor vorberechnet (wie die ersten Zeilen
der Funktion `encode(u,g)` auf der Vorlesungsfolie).

- **`nbytes`**: Das Blatt verlangt, die Prüfsumme immer als ganze Bytes zu übertragen. CRC-4/5/6/8 → 1 Byte, CRC-16 → 2 Bytes.
- **`width = max(8, r)`**: Das Register muss mindestens ein ganzes Byte aufnehmen können, weil byteweise gearbeitet wird.
- **`gen_poly << bits2byte`**: Bei $r<8$ wird das Polynom *linksbündig* in das 8-Bit-Register geschoben. Dadurch rechnet man mit einem „8-Bit-CRC“, bei dem die eigentlichen $r$ Bits oben stehen und unten $8-r$ Nullen mitlaufen. Diese Nullen ändern am Ergebnis nichts und werden am Ende wieder herausgeschoben.
- **`bitmask`**: Das Polynom hat $r+1$ Bits, das Register nur $r$ (bzw. 8). Die führende 1 des Polynoms liegt genau auf `bitmask`. Ist dieses Bit nach dem Schieben gesetzt, muss $g$ „abgezogen“ werden.

### 2.3 Kern: Polynomdivision `crc(u)`

```python
def crc(self, u):
    crc = 0
    for b in u:                                   # Byte für Byte
        crc ^= b << max(0, self.pbits - 8)        # Byte oben ins Register XOR-en
        for _ in range(8):                        # 8 Divisionsschritte
            crc <<= 1                             # nächstes Bit nachziehen
            if crc & self.bitmask:                # führendes Bit = 1?
                crc ^= self.gen_poly              #   -> g abziehen (XOR)
        crc &= self.regmask                       # Überlaufbits abschneiden
    return crc >> self.bits2byte                  # Rest an die niederwertigen Bits
```

Das ist 1:1 der Algorithmus aus der Vorlesung (Folie „Algorithmus in Python“), nur als Methode.
Er berechnet $p(D) = D^r u(D) \bmod g(D)$.

**Was passiert hier?** Bei der schriftlichen Division schaut man in jedem Schritt auf das führende Bit
des aktuellen Rests: Ist es 1, wird $g$ darunter geschrieben und XOR-verknüpft, ist es 0, schreibt man
nichts darunter. Danach wird das nächste Bit der Nachricht heruntergeholt. Genau das machen
`crc <<= 1` (Bit herunterholen) und `if crc & bitmask: crc ^= gen_poly` (ggf. $g$ abziehen).

**Warum darf ein ganzes Byte auf einmal hineingeXORt werden?** Das Register enthält den bisherigen Rest.
Die nächsten 8 Nachrichtenbits müssten bei der schriftlichen Division nacheinander „von rechts“
nachgezogen werden. Da Addition modulo 2 linear ist, kann man sie stattdessen sofort an die Stelle
XOR-en, an der sie beim Schieben ankommen würden – das sind die **obersten** 8 Bits des Registers
(`b << (r-8)` bei $r \ge 8$, bzw. das ganze 8-Bit-Register bei $r<8$). Die 8 Schiebeschritte erledigen dann
die Division für dieses Byte. Weil die Nachricht dadurch effektiv „$r$ Bit voraus“ ist, braucht man die
$r$ angehängten Nullen nicht extra – die Multiplikation mit $D^r$ steckt implizit im Verfahren.

**Nachgerechnet am Vorlesungsbeispiel** $g=1011$, $u = 10\;0111\;0001$ (Folie 56, dort 4-bitweise):
`crc.py` liefert `0b011`, identisch mit der schriftlichen Division `1001110001000 / 1011 → Rest 011`.

### 2.4 `encode()`

```python
def encode(self, u):
    u = bytes(u)
    return u + self.crc(u).to_bytes(self.nbytes, "big")
```

Nachricht (Bytes) + Prüfsumme in `nbytes` Bytes (Big Endian, MSB zuerst). Bei CRC-5 steht die
Prüfsumme in den unteren 5 Bit eines Bytes, die oberen 3 Bit sind 0.

### 2.5 `check()`

```python
def check(self, x):
    u, p = x[:-self.nbytes], x[-self.nbytes:]
    return self.crc(u) == int.from_bytes(p, "big")
```

Der Empfänger rechnet die Prüfsumme über den empfangenen Nachrichtenteil neu aus und vergleicht sie
mit der empfangenen Prüfsumme. Das ist **äquivalent zur Syndromberechnung**:

$$s(D) = \big(D^r u'(D) + p'(D)\big) \bmod g(D) = \underbrace{D^r u'(D) \bmod g(D)}_{\texttt{crc(u')}} + p'(D)$$

(da $\deg p' < r$). Also gilt $s=0 \iff \texttt{crc(u')} = p'$.

*Warum nicht einfach den Rest des ganzen Codeworts prüfen?* Weil die Prüfsumme in ganzen Bytes
übertragen wird: Bei CRC-5 stehen zwischen Nachricht und Prüfsumme 3 Füllbits, das Byte-Codewort ist also
$D^8 u + p$ und nicht $D^5 u + p$ – dessen Rest wäre nicht 0. Der Vergleich umgeht das elegant und ist
genau der Grund, warum die Byte-Darstellung die Implementierung vereinfacht.

### 2.6 Selbsttests (`python3 crc.py`)

- Vorlesungsbeispiele: $g=1011, u=0110 \to 001$; $g=1011, u=10\,0111\,0001 \to 011$; $g=1101, u=0011 \to 010$; $g=1101, u=1001 \to 011$
- Prüfwerte aus dem CRC-Katalog für den String `"123456789"`: CRC-8/SMBUS = `0xF4`, CRC-16/XMODEM (= CCITT ohne Init) = `0x31C3`.
  (Varianten mit Init-Wert ≠ 0, Bit-Reflexion oder XorOut – z. B. CRC-5/USB im Katalog – liefern andere Werte, weil der Vorlesungsalgorithmus diese Zusätze bewusst weglässt. Das Generatorpolynom ist aber dasselbe.)
- `encode` → `check` ergibt `True`; ein gekipptes Bit ergibt `False` – für alle Polynome.

---

## 3. Aufgabe 1.2 – Simulation

```python
def simulate_crc(crc, k, M, f, s):
    random.seed(s)                                          # 1.
    n = k + crc.pbits
    msgs = [random.choices([0, 1], k=k) for _ in range(M)]  # 2.
    accepted = 0
    for u in msgs:
        x = crc.encode(bits_to_bytes(u))                    # 3.
        p = int.from_bytes(x[-crc.nbytes:], "big")
        y = u + int_to_bits(p, crc.pbits)
        for pos in random.sample(range(n), f):              # 4.
            y[pos] ^= 1
        rx = bits_to_bytes(y[:k]) + bits_to_int(y[k:]).to_bytes(crc.nbytes, "big")
        if crc.check(rx):                                   # 5.
            accepted += 1
    return accepted                                         # 6.
```

**Schritt für Schritt** (Nummern wie im Aufgabenblatt):

1. **Seed** setzen → reproduzierbare Ergebnisse (gleicher Seed = gleiche Nachrichten und Fehler).
2. **Nachrichten**: `random.choices([0,1], k=k)` liefert eine Liste aus $k$ zufälligen Bits.
3. **Codieren**: Die Bitliste wird mit `bits_to_bytes()` in Bytes umgewandelt. Ist $k$ kein Vielfaches
   von 8 (z. B. $k=11$), wird **vorne mit Nullen** aufgefüllt (11 → 16 Bit). Das ist erlaubt, weil
   führende Nullen den Wert des Polynoms $u(D)$ nicht ändern (der CRC startet mit 0). Dann wird
   `crc.encode()` aufgerufen.
4. **Bitfehler**: `random.sample(range(n), f)` wählt $f$ **verschiedene** Positionen im Codewort; dort
   wird das Bit per `^= 1` gekippt. Damit enthält jedes Codewort *genau* $f$ Fehler.
   **Designentscheidung:** Fehler werden nur in die $n = k + r$ **tatsächlich übertragenen** Bits
   eingestreut, nicht in die Füllbits (Auffüllnullen der Nachricht bzw. die oberen Bits des CRC-Bytes).
   Die Bytes sind nur eine Implementierungsvereinfachung – real überträgt z. B. USB genau 11 + 5 Bit.
   Würde man Fehler auch in Füllbits setzen, würde man bei kleinen $k$ künstlich „leicht erkennbare“
   Fehler erzeugen und die Statistik verfälschen.
5. **Fehlererkennung**: Die empfangenen Bits werden wieder in das Byte-Format gebracht und `crc.check()` geprüft.
6. **Rückgabe**: Anzahl der als korrekt erkannten Nachrichten. Da jede Nachricht $f \ge 1$ Fehler
   hat, ist **jede akzeptierte Nachricht ein unerkannter Fehler**. Prozentsatz = `ergebnis / M · 100`.

Der Code nutzt bewusst nur `random` und Basistypen (`bytes`, `int.to_bytes`, `int.from_bytes`) – das
gibt es auch in MicroPython, sodass er für die Folgeaufgabe auf dem Raspberry Pi Pico weiterverwendet werden kann.

---

## 4. Aufgabe 1.3 – Simulationsstudie

Parameter: $k \in \{11, 64, 256\}$, $M = 10000$, $s = 10$, $f = 1,\dots,15$;
Polynome $D^5+D^2+1$ und $D^{16}+D^{12}+D^2+1$. Als **Zusatz** wurde das CRC-16-CCITT aus der
Vorlesung ($D^{16}+D^{12}+D^5+1$) mitsimuliert (siehe Hinweis in 4.4).

![Ergebnisgrafik](crc_studie.png)

### 4.1 Ergebnisse (Anzahl unerkannter Fehler von 10 000)

**CRC-5 $D^5+D^2+1$** (gestrichelt in der Grafik: $2^{-5} = 3{,}125\,\%$)

| k \ f | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 0 | 0 | 355 | 328 | 289 | 321 | 301 | 289 | 333 | 354 | 308 | 284 | 341 | 434 | 0 |
| 64 | 0 | 193 | 328 | 285 | 317 | 310 | 326 | 290 | 299 | 324 | 297 | 301 | 280 | 292 | 321 |
| 256 | 0 | 303 | 276 | 330 | 298 | 321 | 300 | 321 | 342 | 304 | 286 | 314 | 287 | 337 | 321 |

**CRC-16 $D^{16}+D^{12}+D^2+1$** (Blatt; $2^{-16} \approx 0{,}0015\,\% \approx 0{,}15$ von 10 000)

| k \ f | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 0 | 0 | 0 | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| 64 | 0 | 0 | 0 | 8 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 256 | 0 | 10 | 0 | 18 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

**Zusatz: CRC-16-CCITT $D^{16}+D^{12}+D^5+1$**

| k \ f | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 0 | 0 | 0 | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 64 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 256 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 2 | 0 | 2 | 0 | 1 | 0 |

### 4.2 Interpretation CRC-5 ($D^5+D^2+1$)

Das Polynom ist **primitiv** (irreduzibel, Periode $T = 2^5-1 = 31$) und hat **3 Terme** (ungerade
Anzahl → kein Faktor $D+1$).

- **$f=1$: immer erkannt** (0 %) – $g$ hat mehr als einen Term.
- **$f=2$:** Ein 2-Bit-Fehler $D^i + D^j = D^i(1 + D^{j-i})$ ist genau dann durch $g$ teilbar, wenn der
  Abstand $j-i$ ein Vielfaches der Periode 31 ist.
  - $k=11$: $n = 16 \le 31$ → alle 2-Bit-Fehler erkannt (0 %). Genau deshalb ist CRC-5 für die kurzen
    USB-Token-Pakete (11 Bit Payload) gut geeignet.
  - $k=64$: $n=69$. Paare mit Abstand 31 oder 62: $38 + 7 = 45$ von $\binom{69}{2} = 2346$ → **1,92 %**
    theoretisch, **1,93 %** simuliert.
  - $k=256$: $n=261$, Abstände $31,62,\dots,248$: 972 von 33 930 Paaren → **2,86 %** theoretisch, **3,03 %** simuliert.
- **$f \ge 3$:** Ab drei Fehlern (auch bei ungeraden $f$, da kein Faktor $D+1$) liegt der Anteil
  unabhängig von $k$ um **$2^{-5} = 3{,}125\,\%$**. Jeder 32. zufällige Fehler bleibt unentdeckt –
  für längere Nachrichten inakzeptabel.
- **Sonderfälle bei $k=11$ ($n=16$):** Bei $f=14$ gibt es nur $\binom{16}{14}=120$ mögliche
  Fehlermuster, bei $f=15$ nur 16. Von den 16 Mustern mit 15 Fehlern ist zufällig keines durch $g$
  teilbar → 0 %; bei $f=14$ sind es einige wenige (≈ 4,3 %). Bei so wenigen möglichen Mustern gilt die
  $2^{-r}$-Faustregel nicht mehr exakt.

### 4.3 Interpretation CRC-16 ($D^{16}+D^{12}+D^2+1$)

Das Polynom hat **4 Terme** → Faktor $(D+1)$. Faktorisiert:
$$D^{16}+D^{12}+D^2+1 = (D+1)^2\,(D^7+D^6+1)^2, \qquad \text{Periode } T = 254.$$

- **Alle ungeraden $f$: 0 %** – das ist die $(D+1)$-Eigenschaft und in der Grafik deutlich als
  „Zickzack“ sichtbar.
- **$f=1$: 0 %.**
- **$f=2$:** Für $k=11$ ($n=27$) und $k=64$ ($n=80$) gilt $n \le 254$ → alle erkannt. Bei
  $k=256$ ist $n=272 > 254$: Die 18 Paare mit Abstand 254 sind unerkennbar (von 36 856 Paaren, also
  0,049 % theoretisch; simuliert 10 von 10 000 = 0,1 % – bei so wenigen Ereignissen ist die
  statistische Schwankung groß, die Größenordnung stimmt).
- **$f=4$:** Mit 0,08–0,18 % der größte Wert. Die minimale Hamming-Distanz ist 4, es gibt also
  Codewörter mit Gewicht 4; bei 4 Fehlern trifft man sie mit merklicher Wahrscheinlichkeit.
- **gerade $f \ge 6$:** nur noch vereinzelte Treffer (0–3 von 10 000), also ungefähr in der Größenordnung $2 \cdot 2^{-16}$ (der Faktor 2, weil nur gerade Fehlermuster überhaupt durchrutschen können).

Insgesamt erkennt der 16-Bit-CRC um **2–3 Größenordnungen** mehr Fehler als der 5-Bit-CRC.

### 4.4 Hinweis zum 16-Bit-Polynom

Im Aufgabenblatt steht $D^{16}+D^{12}+D^2+1$, in der Vorlesung wird das verbreitete
**CRC-16-CCITT** $D^{16}+D^{12}+D^5+1$ genannt. Simuliert wurde wie gefordert das Polynom vom
Blatt; zum Vergleich zusätzlich CCITT (dritter Graph). Unterschied:

| | Blatt $D^{16}+D^{12}+D^2+1$ | CCITT $D^{16}+D^{12}+D^5+1$ |
|---|---|---|
| Faktorisierung | $(D+1)^2(D^7+D^6+1)^2$ | $(D+1)\cdot$ primitives Polynom vom Grad 15 |
| Periode | 254 | 32 767 |
| 2-Bit-Fehler sicher erkannt bis | $n = 254$ Bit | $n = 32\,767$ Bit |
| $k=256$, $f=2$ unerkannt | 10 | 0 |
| $k=256$, $f=4$ unerkannt | 18 | 1 |

CCITT ist also bei langen Nachrichten deutlich besser – ein schönes Beispiel dafür, dass nicht nur die
Anzahl der CRC-Bits, sondern auch die **Wahl des Polynoms** entscheidend ist. Falls das Polynom auf dem
Blatt ein Tippfehler ist, lässt sich in `studie.py` einfach `CRC("CRC-16/CCITT")` einsetzen.

### 4.5 Abhängigkeit von der Nachrichtenlänge

- Bei **wenigen Fehlern** (f = 2, 4) hängt der Anteil unerkannter Fehler stark von $k$ ab: Sobald die
  Codewortlänge die Periode des Polynoms überschreitet, gehen die Garantien verloren (CRC-5 schon ab $n>31$).
- Bei **vielen Fehlern** spielt $k$ praktisch keine Rolle; der Anteil konvergiert gegen $2^{-r}$.
- Deshalb wählt man in Protokollen das Polynom passend zur Paketgröße: CRC-5 nur für die 11-Bit-USB-Token,
  CRC-16 für Datenpakete, CRC-32 für Ethernet-Rahmen bis 1500 Byte.

---

## 5. Zusammenfassung / Antworten für die Abgabe

- **1.1** Klasse `CRC` mit Konstruktor (Polynom als Name oder Binärstring, Vorberechnung von Registerbreite,
  Bitmaske, ausgerichtetem Polynom), `encode()` (Nachricht + CRC in ganzen Bytes) und `check()`
  (Neuberechnung + Vergleich ⇔ Syndrom = 0). Unterstützt 4, 5, 6, 8 und 16 Bit mit Polynomen aus dem
  CRC-Katalog. Basis ist der byteweise Algorithmus der Vorlesung; die Vorlesungsbeispiele werden exakt reproduziert.
- **1.2** `simulate_crc(crc, k, M, f, s)` erzeugt mit Seed $s$ $M$ zufällige $k$-Bit-Nachrichten,
  codiert sie, kippt pro Codewort $f$ verschiedene, zufällig gewählte Bits der $k+r$ übertragenen Bits
  und gibt die Anzahl der von `check()` akzeptierten (= unerkannt fehlerhaften) Nachrichten zurück.
- **1.3**
  - **CRC-5:** Einzelfehler immer erkannt, 2-Bit-Fehler nur bei $n \le 31$ (also für $k=11$). Sonst
    bleiben ≈ 3 % ($2^{-5}$) aller Fehler unerkannt, unabhängig von $k$. Nur für sehr kurze Pakete sinnvoll.
  - **CRC-16 (Blatt):** alle ungeraden Fehleranzahlen werden erkannt (Faktor $D+1$); unerkannte
    Fehler treten fast nur bei $f=4$ (≈ 0,1 %) und vereinzelt bei geraden $f$ auf. Wegen der Periode 254
    werden bei $k=256$ auch einige 2-Bit-Fehler übersehen.
  - Der 16-Bit-CRC ist dem 5-Bit-CRC um mehrere Größenordnungen überlegen; mit CRC-16-CCITT wären
    die Werte bei langen Nachrichten noch besser.
