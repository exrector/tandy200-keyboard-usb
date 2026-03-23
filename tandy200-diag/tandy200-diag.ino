/*
 * Tandy 200 — PA/KR Diagnostic
 * Выводит PA=X KR=Y при нажатии клавиши
 * Teensy 4.1 | USB Type: serialhid
 */

//          PA0  PA1  PA2  PA3  PA4  PA5  PA6  PA7  PB0
const int PA[9] = {24,  12,  13,  15,  14,  16,  11,   9,  10};

//          KR0  KR1  KR2  KR3  KR4  KR5  KR6  KR7
const int KR[8] = { 6,  20,   5,   4,   3,  22,  21,  23};

bool prev[9][8];

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 9; i++) pinMode(PA[i], INPUT_PULLUP);
  for (int i = 0; i < 8; i++) pinMode(KR[i], INPUT_PULLUP);
  memset(prev, false, sizeof(prev));
  Serial.println("READY");
}

void loop() {
  for (int pa = 0; pa < 9; pa++) {
    pinMode(PA[pa], OUTPUT);
    digitalWrite(PA[pa], LOW);
    delayMicroseconds(10);

    for (int kr = 0; kr < 8; kr++) {
      bool now = (digitalRead(KR[kr]) == LOW);
      if (now && !prev[pa][kr]) {
        Serial.print("DOWN col=");
        Serial.print(pa);
        Serial.print(" row=");
        Serial.println(kr);
      }
      prev[pa][kr] = now;
    }

    pinMode(PA[pa], INPUT_PULLUP);
    delayMicroseconds(5);
  }
}
