/*
 * Tandy 200 Keyboard — USB HID Firmware
 * Teensy 4.1 | USB Type: serialhid
 * Keymap откалиброван эмпирически, 2026-03-23
 */

#include <Keyboard.h>

//          PA0  PA1  PA2  PA3  PA4  PA5  PA6  PA7  PB0
const int PA[9] = {24,  12,  13,  15,  14,  16,  11,   9,  10};

//          KR0  KR1  KR2  KR3  KR4  KR5  KR6  KR7
const int KR[8] = { 6,  20,   5,   4,   3,  22,  21,  23};

// KEYMAP[PA_idx][KR_idx] — 0 = нет клавиши
const int KEYMAP[9][8] = {
//        KR0              KR1              KR2              KR3            KR4    KR5              KR6              KR7
/* PA0 */ {KEY_LEFT_SHIFT, KEY_LEFT_CTRL,   KEY_RIGHT_ALT,   KEY_NUM_LOCK,  0,     KEY_CAPS_LOCK,   KEY_LEFT_GUI,    KEY_F1        },
/* PA1 */ {'a',            's',             'd',             'g',           'j',   'h',             'f',             'k'           },
/* PA2 */ {'z',            'x',             'c',             'b',           'm',   'n',             'v',             'l'           },
/* PA3 */ {'1',            '2',             '3',             '5',           '7',   '6',             '4',             '8'           },
/* PA4 */ {'q',            'w',             'e',             't',           'u',   'y',             'r',             'i'           },
/* PA5 */ {' ',            KEY_BACKSPACE,   KEY_TAB,         KEY_F2,        KEY_F4,KEY_F3,          KEY_ESC,         KEY_RETURN    },
/* PA6 */ {'o',            'p',             '[',             '\'',          '.',   ',',             ';',             '/'           },
/* PA7 */ {KEY_F5,         KEY_F6,          KEY_F7,          KEY_F9,        KEY_F11,KEY_F10,        KEY_F8,          KEY_F12       },
/* PB0 */ {'9',            '0',             '-',             KEY_LEFT,      KEY_UP,KEY_RIGHT,       '=',             KEY_DOWN      },
};

// Клавиша [ ] — PA6/KR2: без Shift = [, с Shift = ]
#define BRACKET_PA 6
#define BRACKET_KR 2
// Shift — PA0/KR0
#define SHIFT_PA   0
#define SHIFT_KR   0
// NUM — PA0/KR3: блокировка клавиатуры
#define NUM_PA     0
#define NUM_KR     3

const unsigned long DEBOUNCE_MS = 40;
unsigned long lastEvent[9][8];
bool prev[9][8];
bool shiftPhysical  = false;
bool bracketShifted = false;
bool keyboardLocked = true;  // по умолчанию заблокировано — включается только при нажатой кнопке NUM

void setup() {
  Keyboard.begin();
  for (int i = 0; i < 9; i++) pinMode(PA[i], INPUT_PULLUP);
  for (int i = 0; i < 8; i++) pinMode(KR[i], INPUT_PULLUP);
  memset(prev, false, sizeof(prev));
  memset(lastEvent, 0, sizeof(lastEvent));

  // Читаем начальное физическое состояние NUM: нажата = работает, отпущена = заблокировано
  pinMode(PA[NUM_PA], OUTPUT);
  digitalWrite(PA[NUM_PA], LOW);
  delayMicroseconds(10);
  keyboardLocked = (digitalRead(KR[NUM_KR]) == HIGH);  // HIGH (не нажата) = заблокировано
  pinMode(PA[NUM_PA], INPUT_PULLUP);
}

void loop() {
  unsigned long now = millis();

  for (int pa = 0; pa < 9; pa++) {
    pinMode(PA[pa], OUTPUT);
    digitalWrite(PA[pa], LOW);
    delayMicroseconds(10);

    for (int kr = 0; kr < 8; kr++) {
      bool cur = (digitalRead(KR[kr]) == LOW);
      if (cur == prev[pa][kr] || (now - lastEvent[pa][kr]) < DEBOUNCE_MS) continue;

      prev[pa][kr]      = cur;
      lastEvent[pa][kr] = now;

      // NUM — физическая залипающая кнопка: нажата=работает, отжата=заблокировано
      if (pa == NUM_PA && kr == NUM_KR) {
        keyboardLocked = !cur;
        if (keyboardLocked) Keyboard.releaseAll();
        continue;
      }

      // Если заблокировано — игнорируем всё
      if (keyboardLocked) continue;

      // Отслеживаем физическое состояние Shift
      if (pa == SHIFT_PA && kr == SHIFT_KR) shiftPhysical = cur;

      // Специальная обработка клавиши [ ]
      if (pa == BRACKET_PA && kr == BRACKET_KR) {
        if (cur) {
          if (shiftPhysical) {
            Keyboard.release(KEY_LEFT_SHIFT);
            Keyboard.press(']');
            bracketShifted = true;
          } else {
            Keyboard.press('[');
          }
        } else {
          if (bracketShifted) {
            Keyboard.release(']');
            if (shiftPhysical) Keyboard.press(KEY_LEFT_SHIFT);
            bracketShifted = false;
          } else {
            Keyboard.release('[');
          }
        }
        continue;
      }

      // Обычные клавиши
      int key = KEYMAP[pa][kr];
      if (key) {
        if (cur) Keyboard.press(key);
        else     Keyboard.release(key);
      }
    }

    pinMode(PA[pa], INPUT_PULLUP);
    delayMicroseconds(5);
  }
}
