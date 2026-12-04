# Labor Kommunikationstechnik – Cyclic Redundancy Check (Python)

Lösung und Erklärung zum Aufgabenblatt *„KT AIN CRC – Python – WS26“* (Prof. Dr. Dirk Staehle, HTWG Konstanz).

**Dateien in diesem Ordner**

| Datei | Inhalt |
|---|---|
| `crc.py` | Klasse `CRC` (Konstruktor, `calc_crc()`, `encode()`, `check()`), Hilfsfunktionen, `simulate_crc()`, Test mit Vorlesungsbeispielen |
| `studie.py` | Simulationsstudie aus Aufgabe 1.3 inkl. Grafik |
| `crc_studie.png` | Ergebnisgrafik |

Ausführen:

```bash
python3 crc.py      # Test mit den Beispielen aus der Vorlesung
python3 studie.py   # Simulationsstudie (~50 s), zeigt und speichert crc_studie.png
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

Grundlage ist die Funktion `encode(u, g)` aus der Vorlesung (Kapitel 3, Folie „Algorithmus in Python“):

```python
def encode(u,g): # u: list of bytes, g: binary string
  pbits=len(g)-1 # number of parity bits
  gen_poly=int(g,2) # binary string to integer
  bits2byte=max(0,8-pbits) # bits to pad parity_bits to byte
  gen_poly<<=bits2byte
  bitmask=1<<max(8,pbits) # 1 with (at least 8) zeros

  # here starts the algorithm
  crc = 0 # initialize crc with 0
  for i,b in enumerate(u): # run through the bytes
    crc ^= b << max(0,pbits-8) # xor MSB of CRC with byte
    for j in range(8): # run through the bits
      crc <<= 1 # append 0
      if crc & bitmask: crc ^= gen_poly
    crc&=(1<<max(8, pbits))-1 # truncate leading zeros
  crc>>=bits2byte # shift crc to the lowest bits
  return crc
```

Die Funktion besteht aus zwei Teilen: einer **Vorbereitung**, die nur vom Polynom abhängt, und dem
eigentlichen **Algorithmus**, der für jede Nachricht läuft. Genau entlang dieser Trennung ist die
Klasse aufgebaut:

| Vorlesung | Klasse `CRC` |
|---|---|
| Vorbereitung (`pbits`, `gen_poly`, `bits2byte`, `bitmask`) | `__init__(self, g)` – einmal pro Polynom |
| Algorithmus (Schleife über Bytes und Bits) | `calc_crc(self, u)` – unverändert übernommen |
| – | `encode(self, u)` – hängt die CRC als ganze Bytes an |
| – | `check(self, x)` – Fehlererkennung beim Empfänger |

Die Variablennamen und Kommentare sind absichtlich die von der Folie, damit man den Code direkt
wiedererkennt.

### 2.1 Verwendete Generatorpolynome

Aus dem CRC-Katalog (reveng.sourceforge.io), als Binärstring mit führender 1:

| Konstante     | $g(D)$                | Binär               | Verwendung                     |
| ------------- | --------------------- | ------------------- | ------------------------------ |
| `CRC4`        | $D^4+D+1$             | `10011`             | CRC-4/G-704                    |
| `CRC5`        | $D^5+D^2+1$           | `100101`            | CRC-5/USB (Token-Pakete)       |
| `CRC6`        | $D^6+D+1$             | `1000011`           | CRC-6/G-704                    |
| `CRC8`        | $D^8+D^2+D+1$         | `100000111`         | CRC-8/SMBUS                    |
| `CRC16`       | $D^{16}+D^{12}+D^2+1$ | `10001000000000101` | Polynom vom Aufgabenblatt      |
| `CRC16_CCITT` | $D^{16}+D^{12}+D^5+1$ | `10001000000100001` | CRC-16-CCITT aus der Vorlesung |

Damit sind 4, 5, 6, 8 und 16 Bit abgedeckt. Man kann aber jeden Binärstring übergeben, z. B. `CRC("1011")`.

### 2.2 Konstruktor

```python
def __init__(self, g):
    self.pbits = len(g) - 1                 # number of parity bits
    self.gen_poly = int(g, 2)               # binary string to integer
    self.bits2byte = max(0, 8 - self.pbits) # bits to pad parity bits to byte
    self.gen_poly <<= self.bits2byte
    self.bitmask = 1 << max(8, self.pbits)  # 1 with (at least 8) zeros
    self.crc_bytes = (self.pbits + 7) // 8
```

- **`pbits`** = Grad $r$ des Polynoms = Anzahl Parity-Bits (`"100101"` hat 6 Zeichen → $r = 5$).
- **`gen_poly`**: das Polynom als Zahl, damit man es per XOR verwenden kann.
- **`bits2byte`**: Der Algorithmus arbeitet byteweise, das CRC-Register ist also mindestens 8 Bit breit.
  Bei $r<8$ fehlen $8-r$ Bits. Darum wird das Polynom um `bits2byte` nach links geschoben, d. h.
  *linksbündig* ins 8-Bit-Register gelegt. Man rechnet dann quasi einen „8-Bit-CRC“, bei dem unten
  Nullen mitlaufen; am Ende werden diese wieder herausgeschoben.
  Beispiel CRC-5: `100101` → `100101000` (3 Nullen angehängt).
- **`bitmask`**: Das Polynom hat $r+1$ Bits, das Register nur $\max(8,r)$. Die führende 1 des
  Polynoms liegt genau auf `bitmask`. Ist dieses Bit nach dem Schieben gesetzt, muss $g$ abgezogen werden.
- **`crc_bytes`** (neu, nicht auf der Folie): Das Blatt verlangt, die Prüfsumme immer als ganze Bytes
  zu übertragen. CRC-4/5/6/8 → 1 Byte, CRC-16 → 2 Bytes.

### 2.3 `calc_crc()` – der Algorithmus aus der Vorlesung

```python
def calc_crc(self, u):
    crc = 0                                     # initialize crc with 0
    for b in u:                                 # run through the bytes
        crc ^= b << max(0, self.pbits - 8)      # xor MSB of CRC with byte
        for j in range(8):                      # run through the bits
            crc <<= 1                           # append 0
            if crc & self.bitmask:              # if first crc bit is 1,
                crc ^= self.gen_poly            # xor with gen_poly
        crc &= (1 << max(8, self.pbits)) - 1    # truncate leading zeros
    crc >>= self.bits2byte                      # shift crc to the lowest bits
    return crc
```

Berechnet wird $p(D) = D^r \cdot u(D) \bmod g(D)$, also der Rest der Polynomdivision.

**Was passiert hier?** Bei der schriftlichen Division schaut man in jedem Schritt auf das führende Bit
des aktuellen Rests: Ist es 1, schreibt man $g$ darunter und rechnet XOR. Ist es 0, schreibt man nichts darunter.
Danach holt man das nächste Bit der Nachricht herunter. Im Code:

- `crc <<= 1` → nächstes Bit „herunterholen“ (eine 0 anhängen)
- `if crc & bitmask: crc ^= gen_poly` → führendes Bit ist 1 → $g$ abziehen (= XOR)
- `crc &= ...` → die Bits oberhalb des Registers abschneiden (sie sind nach dem XOR ohnehin 0)

**Warum darf man ein ganzes Byte auf einmal hineinXORen?** Das Register enthält den bisherigen Rest.
Die nächsten 8 Nachrichtenbits müssten bei der schriftlichen Division eins nach dem anderen
nachgezogen werden. Weil Addition modulo 2 linear ist, kann man sie gleich an die Stelle XORen, an der
sie beim Schieben ankommen würden, nämlich in die **obersten** 8 Bits des Registers
(`b << (pbits-8)` bei $r \ge 8$, sonst direkt ins 8-Bit-Register). Die 8 Schiebeschritte erledigen dann
die Division für dieses Byte. Die $r$ angehängten Nullen ($D^r \cdot u$) braucht man dabei nicht extra,
sie stecken implizit im Verfahren.

**Ein Byte bei CRC-5 durchgespielt:** `gen_poly = 100101000`, `bitmask = 100000000`.
Nach den 8 Schritten stehen die 5 CRC-Bits oben im 8-Bit-Register, unten 3 Nullen →
`crc >>= 3` schiebt sie in die niederwertigen Bits.

**Test mit den Vorlesungsbeispielen** (`python3 crc.py`):

```
g=1011, u=0110         -> 0b1  (erwartet 0b1)    Folie 42: Codewort 0110|001
g=1011, u=10 0111 0001 -> 0b11 (erwartet 0b11)   Folie 56
g=1101, u=0011         -> 0b10 (erwartet 0b10)   Folie 45
g=1101, u=1001         -> 0b11 (erwartet 0b11)   Folie 45
```

### 2.4 `encode()`

```python
def encode(self, u):
    crc = self.calc_crc(u)
    return bytes(u) + crc.to_bytes(self.crc_bytes, "big")
```

Codewort = Nachricht + Prüfsumme in ganzen Bytes (MSB zuerst). Bei CRC-5 stehen die 5 Bits in den
unteren Bits eines Bytes, die oberen 3 Bits sind 0. Das entspricht dem systematischen Code
$x(D) = D^r u(D) + p(D)$: Die Nachricht steht unverändert vorne, die Prüfsumme hinten.

### 2.5 `check()`

```python
def check(self, x):
    u = x[:-self.crc_bytes]
    crc_received = int.from_bytes(x[-self.crc_bytes:], "big")
    return self.calc_crc(u) == crc_received
```

Der Empfänger teilt das Codewort in Nachricht und empfangene Prüfsumme auf, rechnet die Prüfsumme
neu aus und vergleicht. Das ist **genau die Syndromprüfung** aus der Vorlesung:

$$s(D) = \big(D^r u'(D) + p'(D)\big) \bmod g(D) = \underbrace{D^r u'(D) \bmod g(D)}_{\texttt{calc\_crc(u')}} + p'(D)$$

(weil $p'$ Grad $< r$ hat). Also: $s = 0 \iff$ `calc_crc(u') == p'`.

*Warum nicht einfach das ganze Codewort durch $g$ teilen und auf Rest 0 prüfen?* Weil die Prüfsumme
in ganzen Bytes übertragen wird: Bei CRC-5 liegen zwischen Nachricht und Prüfsumme 3 Füllbits, das
Byte-Codewort ist also $D^8 u + p$ und nicht $D^5 u + p$, und dessen Rest wäre nicht 0. Der Vergleich
umgeht das. Genau deshalb macht die Übertragung in ganzen Bytes die Implementierung einfacher.

---

## 3. Aufgabe 1.2 – Simulation

```python
def simulate_crc(crc, k, M, f, s):
    # 1. Zufallszahlengenerator initialisieren
    random.seed(s)

    # 2. M zufaellige Nachrichten mit k Bits erzeugen
    nachrichten = [random.choices([0, 1], k=k) for i in range(M)]

    n = k + crc.pbits   # Bits, die wirklich uebertragen werden
    korrekt = 0

    for u in nachrichten:
        # 3. Nachricht codieren (CRC anhaengen)
        x = crc.encode(bits_to_bytes(u))
        crc_wert = int.from_bytes(x[-crc.crc_bytes:], "big")
        codewort = u + int_to_bits(crc_wert, crc.pbits)

        # 4. f zufaellige Bitfehler erzeugen
        for pos in random.sample(range(n), f):
            codewort[pos] ^= 1

        # 5. Fehlererkennung durchfuehren
        empfangen = bits_to_bytes(codewort[:k]) + \
            bits_to_int(codewort[k:]).to_bytes(crc.crc_bytes, "big")
        if crc.check(empfangen):
            korrekt += 1

    # 6. Anzahl der als korrekt erkannten Nachrichten
    return korrekt
```

Die Kommentare 1–6 entsprechen den Schritten auf dem Aufgabenblatt:

1. **Seed** setzen → reproduzierbar (gleicher Seed = gleiche Nachrichten und Fehler).
2. **Nachrichten**: `random.choices([0,1], k=k)` liefert eine Liste aus $k$ zufälligen Bits (Tipp vom Blatt).
3. **Codieren**: `encode()` erwartet Bytes, deshalb wandelt `bits_to_bytes()` die Bitliste um. Ist $k$
   kein Vielfaches von 8 (z. B. $k=11$), wird **vorne mit Nullen** aufgefüllt (11 → 16 Bit). Das ist
   erlaubt, weil führende Nullen den Wert des Polynoms $u(D)$ nicht ändern (`crc` startet mit 0).
   Danach wird das Codewort wieder als Bitliste aufgebaut: $k$ Nachrichtenbits + $r$ CRC-Bits.
4. **Bitfehler**: `random.sample(range(n), f)` wählt $f$ **verschiedene** Positionen (Tipp vom Blatt),
   dort wird das Bit mit `^= 1` gekippt. Jedes Codewort hat damit *genau* $f$ Fehler.
   Fehler werden nur in die $n = k + r$ Bits gesetzt, die **wirklich übertragen** werden, nicht in die
   Füllbits. Die Bytes sind ja nur eine Vereinfachung der Implementierung; USB überträgt z. B. real
   11 + 5 Bit. Fehler in Füllbits wären „geschenkt“ erkannt und würden die Statistik verfälschen.
5. **Fehlererkennung**: Bits wieder in Bytes packen (Nachricht + CRC-Bytes) und `check()` aufrufen.
6. **Rückgabe**: Anzahl der als korrekt erkannten Nachrichten. Da jede Nachricht $f \ge 1$ Fehler hat,
   ist **jede akzeptierte Nachricht ein unerkannter Fehler**. Prozent = `korrekt / M * 100`.

Die drei kleinen Hilfsfunktionen (`bits_to_int`, `int_to_bits`, `bits_to_bytes`) machen nur die
Umrechnung zwischen Bitliste und Zahl/Bytes.

Der Code verwendet nur `random` und Standardtypen (`bytes`, `int.to_bytes`, `int.from_bytes`). Die gibt
es auch in MicroPython, sodass er für die Folgeaufgabe auf dem Raspberry Pi Pico weiterverwendet werden kann.

---

## 4. Aufgabe 1.3 – Simulationsstudie

Parameter: $k \in \{11, 64, 256\}$, $M = 10000$, $s = 10$, $f = 1,\dots,15$;
Polynome $D^5+D^2+1$ und $D^{16}+D^{12}+D^2+1$. Zum Vergleich wurde zusätzlich das CRC-16-CCITT aus
der Vorlesung ($D^{16}+D^{12}+D^5+1$) gerechnet (siehe Hinweis in 4.4).

![Ergebnisgrafik](crc_studie.png)

### 4.1 Ergebnisse (Anzahl unerkannter Fehler von 10 000)

**CRC-5 $D^5+D^2+1$** (Faustregel: $2^{-5} = 3{,}125\,\%$ = 312 von 10 000)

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

**Zum Vergleich: CRC-16-CCITT $D^{16}+D^{12}+D^5+1$** (nicht in der Grafik, mit `CRC(CRC16_CCITT)` berechnet)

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
Blatt; zum Vergleich zusätzlich CCITT (Tabelle in 4.1). Unterschied:

| | Blatt $D^{16}+D^{12}+D^2+1$ | CCITT $D^{16}+D^{12}+D^5+1$ |
|---|---|---|
| Faktorisierung | $(D+1)^2(D^7+D^6+1)^2$ | $(D+1)\cdot$ primitives Polynom vom Grad 15 |
| Periode | 254 | 32 767 |
| 2-Bit-Fehler sicher erkannt bis | $n = 254$ Bit | $n = 32\,767$ Bit |
| $k=256$, $f=2$ unerkannt | 10 | 0 |
| $k=256$, $f=4$ unerkannt | 18 | 1 |

CCITT ist also bei langen Nachrichten deutlich besser – ein schönes Beispiel dafür, dass nicht nur die
Anzahl der CRC-Bits, sondern auch die **Wahl des Polynoms** entscheidend ist. Falls das Polynom auf dem
Blatt ein Tippfehler ist, lässt sich in `studie.py` einfach `CRC16` durch `CRC16_CCITT` ersetzen.

### 4.5 Abhängigkeit von der Nachrichtenlänge

- Bei **wenigen Fehlern** (f = 2, 4) hängt der Anteil unerkannter Fehler stark von $k$ ab: Sobald die
  Codewortlänge die Periode des Polynoms überschreitet, gehen die Garantien verloren (CRC-5 schon ab $n>31$).
- Bei **vielen Fehlern** spielt $k$ praktisch keine Rolle; der Anteil konvergiert gegen $2^{-r}$.
- Deshalb wählt man in Protokollen das Polynom passend zur Paketgröße: CRC-5 nur für die 11-Bit-USB-Token,
  CRC-16 für Datenpakete, CRC-32 für Ethernet-Rahmen bis 1500 Byte.

---

## 5. Zusammenfassung / Antworten für die Abgabe

- **1.1** Klasse `CRC` auf Basis von `encode(u,g)` aus der Vorlesung: Der Konstruktor übernimmt die
  Vorbereitung (`pbits`, `gen_poly`, `bits2byte`, `bitmask`), `calc_crc()` ist der Algorithmus von der
  Folie, `encode()` hängt die CRC als ganze Bytes an, `check()` rechnet neu und vergleicht (⇔ Syndrom = 0).
  Unterstützt 4, 5, 6, 8 und 16 Bit mit Polynomen aus dem CRC-Katalog; die Vorlesungsbeispiele werden exakt reproduziert.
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
