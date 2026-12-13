// Arduino Mega als Stoerer zwischen Device A (Serial1) und Device B (Serial2).
// Leitet jedes Byte weiter und kippt dabei Bits. Grundlage: Beispiel "MultiSerial".

const long BAUD = 115200;     // wie in config.py
uint16_t ber = 0;             // Bitfehlerwahrscheinlichkeit * 65536, z.B. 66 = ca. 1e-3
const bool DEBUG = true;      // Ausgabe auf Serial - bei langen Uebertragungen aus!

// random(65536) ist zu langsam: 8 Aufrufe kosten ca. 716 us pro Byte, bei 115200 Baud
// hat man aber nur 87 us. Dieser einfache Zufallsgenerator (LCG) braucht ca. 40 us.
uint32_t zustand = 12345;     // fester Seed zum Debuggen, fuer Messreihen analogRead(A0)

uint16_t zufall() {
  zustand = zustand * 1664525UL + 1013904223UL;
  return zustand >> 16;
}

byte kippen(byte b) {
  for (int i = 0; i < 8; i++) {
    if (zufall() < ber) b ^= (1 << i);
  }
  return b;
}

void weiterleiten(HardwareSerial &von, HardwareSerial &nach, char richtung) {
  byte b = von.read();
  byte gestoert = kippen(b);
  nach.write(gestoert);

  if (DEBUG) {
    Serial.print(richtung);
    Serial.print(gestoert, HEX);
    Serial.print(gestoert != b ? "! " : " ");   // ! = Bitfehler
  }
}

void setup() {
  Serial.begin(1000000);      // schneller als die Strecke, damit die Ausgabe nicht bremst
  Serial1.begin(BAUD);
  Serial2.begin(BAUD);

  // Rechenzeit fuer die Bitfehler pro Byte messen
  unsigned long t = micros();
  for (int i = 0; i < 1000; i++) kippen(0);
  Serial.print("Bitfehler pro Byte [us]: ");
  Serial.println((micros() - t) / 1000.0);
  Serial.print("Byte auf der Leitung [us]: ");
  Serial.println(10e6 / BAUD);
}

void loop() {
  if (Serial1.available()) weiterleiten(Serial1, Serial2, '>');   // Daten A -> B
  if (Serial2.available()) weiterleiten(Serial2, Serial1, '<');   // ACKs  B -> A
}
