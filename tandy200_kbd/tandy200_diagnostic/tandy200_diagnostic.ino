// ============================================================
// Tandy 200 Keyboard — Diagnostic Firmware
// Teensy 4.1
//
// Подключение (из сервис-мануала и памяти):
//   CN401 пин 1-8  = PA0-PA7 → Teensy пины 2-9  (OUTPUT, strobe LOW)
//   CN401 пин 9    = PB0     → Teensy пин 10     (OUTPUT, strobe LOW, модификаторы)
//   CN401 пин 13   = VDD     → 3.3V Teensy
//   CN401 пин 14   = GND     → GND
//   CN401 пин 15-22 = KR0-KR7 → Teensy пины 14-21 (INPUT, без pullup — 100K RA1 уже на плате)
//   CN401 пин 11   = POWER кнопка → Teensy пин 22 (INPUT_PULLUP)
//
// Матрица: 9 столбцов × 8 строк = 72 позиции
// Логика: strobe LOW → читаем строки → LOW = клавиша нажата
// ============================================================

// --- Столбцы (OUTPUT) ---
const int COL_PINS[] = {2, 3, 4, 5, 6, 7, 8, 9, 10}; // PA0-PA7, PB0
const int NUM_COLS = 9;
const char* COL_NAMES[] = {"PA0","PA1","PA2","PA3","PA4","PA5","PA6","PA7","PB0"};

// --- Строки (INPUT, без pullup) ---
const int ROW_PINS[] = {14, 15, 16, 17, 18, 19, 20, 21}; // KR0-KR7
const int NUM_ROWS = 8;
const char* ROW_NAMES[] = {"KR0","KR1","KR2","KR3","KR4","KR5","KR6","KR7"};

// --- Кнопка питания ---
const int POWER_PIN = 22;

// --- Предыдущее состояние матрицы ---
bool prevState[9][8];

void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println("=================================");
  Serial.println("Tandy 200 Keyboard Diagnostic");
  Serial.println("Teensy 4.1 | 9x8 matrix scan");
  Serial.println("=================================");
  Serial.println("Нажимайте клавиши — увидите col/row");
  Serial.println();

  // Все столбцы HIGH (неактивны)
  for (int c = 0; c < NUM_COLS; c++) {
    pinMode(COL_PINS[c], OUTPUT);
    digitalWrite(COL_PINS[c], HIGH);
  }

  // Строки — INPUT без pullup (100K RA1 уже на плате клавиатуры)
  for (int r = 0; r < NUM_ROWS; r++) {
    pinMode(ROW_PINS[r], INPUT);
  }

  // Кнопка питания
  pinMode(POWER_PIN, INPUT_PULLUP);

  memset(prevState, false, sizeof(prevState));
}

void loop() {
  // --- Сканирование матрицы ---
  for (int c = 0; c < NUM_COLS; c++) {
    digitalWrite(COL_PINS[c], LOW);
    delayMicroseconds(10); // время установления

    for (int r = 0; r < NUM_ROWS; r++) {
      bool pressed = (digitalRead(ROW_PINS[r]) == LOW);

      if (pressed != prevState[c][r]) {
        prevState[c][r] = pressed;
        if (pressed) {
          Serial.print("DOWN: ");
        } else {
          Serial.print("UP:   ");
        }
        Serial.print(COL_NAMES[c]);
        Serial.print("/");
        Serial.print(ROW_NAMES[r]);
        Serial.print("  [col=");
        Serial.print(c);
        Serial.print(", row=");
        Serial.print(r);
        Serial.print(", idx=");
        Serial.print(c + NUM_COLS * r); // индекс для keymap
        Serial.println("]");
      }
    }

    digitalWrite(COL_PINS[c], HIGH);
  }

  // --- Кнопка питания ---
  static bool prevPower = false;
  bool powerPressed = (digitalRead(POWER_PIN) == LOW);
  if (powerPressed != prevPower) {
    prevPower = powerPressed;
    Serial.println(powerPressed ? "POWER: DOWN" : "POWER: UP");
  }

  delay(5); // антидребезг
}
