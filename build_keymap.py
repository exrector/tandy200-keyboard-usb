#!/usr/bin/env python3
"""
Tandy 200 — Interactive Keymap Builder
Запусти, нажимай клавиши по подсказке → скрипт сам соберёт прошивку и прошьёт Teensy.

Управление:
  ENTER (в терминале) — пропустить клавишу если не работает
  Ctrl+C              — прервать
"""
import serial, serial.tools.list_ports, subprocess, sys, time, os

# ─── Все клавиши в порядке нажатия ────────────────────────────────────────────
KEYS = [
    # Функциональный ряд
    "F1","F2","F3","F4","F5","F6","F7","F8",
    # Цифровой ряд
    "1","2","3","4","5","6","7","8","9","0","MINUS","EQUAL","DEL",
    # QWERTY
    "TAB","Q","W","E","R","T","Y","U","I","O","P","LBRACKET",
    # ASDF
    "CAPS","A","S","D","F","G","H","J","K","L","SEMI","QUOTE","ENTER",
    # ZXCV
    "LSHIFT","Z","X","C","V","B","N","M","COMMA","DOT","SLASH",
    # Нижний ряд
    "CTRL","GRPH","SPACE","GRAPH","CODE","LABEL","PASTE","PRINT","PAUSE","BREAK",
    # Навигация
    "ESC","UP","DOWN","LEFT","RIGHT","NUM","CAPS_L",
]

# ─── HID-код для каждой клавиши ──────────────────────────────────────────────
HID = {
    "F1":"KEY_F1","F2":"KEY_F2","F3":"KEY_F3","F4":"KEY_F4",
    "F5":"KEY_F5","F6":"KEY_F6","F7":"KEY_F7","F8":"KEY_F8",
    "1":"'1'","2":"'2'","3":"'3'","4":"'4'","5":"'5'",
    "6":"'6'","7":"'7'","8":"'8'","9":"'9'","0":"'0'",
    "MINUS":"'-'","EQUAL":"'='","DEL":"KEY_BACKSPACE",
    "TAB":"KEY_TAB","Q":"'q'","W":"'w'","E":"'e'","R":"'r'",
    "T":"'t'","Y":"'y'","U":"'u'","I":"'i'","O":"'o'",
    "P":"'p'","LBRACKET":"'['",
    "CAPS":"KEY_CAPS_LOCK","A":"'a'","S":"'s'","D":"'d'","F":"'f'",
    "G":"'g'","H":"'h'","J":"'j'","K":"'k'","L":"'l'",
    "SEMI":"';'","QUOTE":"'\\''","ENTER":"KEY_RETURN",
    "LSHIFT":"KEY_LEFT_SHIFT","Z":"'z'","X":"'x'","C":"'c'",
    "V":"'v'","B":"'b'","N":"'n'","M":"'m'",
    "COMMA":"','","DOT":"'.'","SLASH":"'/'",
    "CTRL":"KEY_LEFT_CTRL","GRPH":"KEY_RIGHT_ALT","SPACE":"' '",
    "GRAPH":"KEY_F11","CODE":"KEY_F12","LABEL":"KEY_HOME",
    "PASTE":"KEY_INSERT","PRINT":"KEY_PRINTSCREEN",
    "PAUSE":"KEY_PAUSE","BREAK":"KEY_SCROLL_LOCK",
    "ESC":"KEY_ESC","UP":"KEY_UP","DOWN":"KEY_DOWN",
    "LEFT":"KEY_LEFT","RIGHT":"KEY_RIGHT",
    "NUM":"KEY_NUM_LOCK","CAPS_L":"KEY_F9",
}

# ─── Найти порт ───────────────────────────────────────────────────────────────
def find_port():
    for p in serial.tools.list_ports.comports():
        if "usbmodem" in p.device or "usbserial" in p.device:
            return p.device
    return None

print("Ищу Teensy...", flush=True)
while not (port := find_port()):
    time.sleep(0.3)

ser = serial.Serial(port, 115200, timeout=0.05)
time.sleep(0.5)
ser.reset_input_buffer()
print(f"Порт: {port}\n")

# ─── Сбор маппинга ───────────────────────────────────────────────────────────
mapping = {}  # (pa, kr) -> key_name

print("=" * 55)
print("  НАЖИМАЙ КЛАВИШИ ПО ПОДСКАЗКЕ")
print("  ENTER в терминале = пропустить клавишу")
print("=" * 55)

import select, tty, termios
old_settings = termios.tcgetattr(sys.stdin)
tty.setcbreak(sys.stdin.fileno())

def stdin_ready():
    return select.select([sys.stdin], [], [], 0)[0]

try:
    for key_name in KEYS:
        print(f"\n  >>> Нажми: [{key_name}]", flush=True)
        deadline = time.time() + 10.0
        got = False
        while time.time() < deadline:
            # Проверить Enter в терминале (пропуск)
            if stdin_ready():
                sys.stdin.read(1)
                print("     [пропущено]", flush=True)
                got = True
                break
            # Читать серийный порт
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if line.startswith("DOWN PA="):
                parts = line.split()
                pa = kr = None
                for p in parts:
                    if p.startswith("PA="): pa = int(p[3:])
                    elif p.startswith("KR="): kr = int(p[3:])
                if pa is not None and kr is not None:
                    if (pa, kr) in mapping:
                        print(f"     [уже занято: {mapping[(pa,kr)]}]", flush=True)
                        continue
                    mapping[(pa, kr)] = key_name
                    print(f"     PA={pa} KR={kr}  ✓", flush=True)
                    got = True
                    time.sleep(0.3)  # ждём отпускания
                    ser.reset_input_buffer()
                    break
        if not got:
            print("     [нет сигнала, пропущено]", flush=True)

finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

ser.close()

print(f"\n\nЗаписано клавиш: {len(mapping)}")

# ─── Генерация прошивки ──────────────────────────────────────────────────────
print("Генерирую прошивку...", flush=True)

# Построить KEYMAP[9][8]
keymap = [["0"] * 8 for _ in range(9)]
for (pa, kr), name in mapping.items():
    if 0 <= pa < 9 and 0 <= kr < 8:
        keymap[pa][kr] = HID.get(name, "0")

def row(pa):
    return "  { " + ", ".join(f"{k:20s}" for k in keymap[pa]) + " },"

ino_path = os.path.join(os.path.dirname(__file__), "tandy200-hid", "tandy200-hid.ino")
ino = f"""/*
 * Tandy 200 Keyboard — USB HID Firmware (auto-generated)
 * Teensy 4.1 | USB Type: serialhid
 */
#include <Keyboard.h>

const int PA[9] = {{24, 12, 13, 15, 14, 16, 11,  9, 10}};
const int KR[8] = {{ 6, 20,  5,  4,  3, 22, 21, 23}};

// Debounce: минимум 30 мс между событиями одной клавиши
const unsigned long DEBOUNCE_MS = 30;
unsigned long lastEvent[9][8];

const int KEYMAP[9][8] = {{
  // PA0: {row(0)}
{row(0)}
  // PA1:
{row(1)}
  // PA2:
{row(2)}
  // PA3:
{row(3)}
  // PA4:
{row(4)}
  // PA5:
{row(5)}
  // PA6:
{row(6)}
  // PA7:
{row(7)}
  // PB0:
{row(8)}
}};

bool prev[9][8];

void setup() {{
  Keyboard.begin();
  for (int i = 0; i < 9; i++) pinMode(PA[i], INPUT_PULLUP);
  for (int i = 0; i < 8; i++) pinMode(KR[i], INPUT_PULLUP);
  memset(prev, false, sizeof(prev));
  memset(lastEvent, 0, sizeof(lastEvent));
}}

void loop() {{
  unsigned long now = millis();
  for (int pa = 0; pa < 9; pa++) {{
    pinMode(PA[pa], OUTPUT);
    digitalWrite(PA[pa], LOW);
    delayMicroseconds(10);
    for (int kr = 0; kr < 8; kr++) {{
      bool cur = (digitalRead(KR[kr]) == LOW);
      if (cur != prev[pa][kr] && (now - lastEvent[pa][kr]) >= DEBOUNCE_MS) {{
        prev[pa][kr] = cur;
        lastEvent[pa][kr] = now;
        int key = KEYMAP[pa][kr];
        if (key) {{
          if (cur) Keyboard.press(key);
          else     Keyboard.release(key);
        }}
      }}
    }}
    pinMode(PA[pa], INPUT_PULLUP);
    delayMicroseconds(5);
  }}
}}
"""

with open(ino_path, "w") as f:
    f.write(ino)
print(f"Записано: {ino_path}")

# ─── Компиляция ──────────────────────────────────────────────────────────────
project_dir = os.path.dirname(__file__)
build_dir   = os.path.join(project_dir, "build")
sketch_dir  = os.path.join(project_dir, "tandy200-hid")

print("Компилирую...", flush=True)
result = subprocess.run([
    "arduino-cli", "compile",
    "--fqbn", "teensy:avr:teensy41:usb=serialhid,speed=600,opt=o2std,keys=en-us",
    "--output-dir", build_dir,
    sketch_dir
], capture_output=True, text=True)

if result.returncode != 0:
    print("ОШИБКА компиляции:")
    print(result.stderr)
    sys.exit(1)

print("Скомпилировано. Нажми Reset на Teensy — прошиваю...", flush=True)
hex_path = os.path.join(build_dir, "tandy200-hid.ino.hex")
subprocess.run(["sudo", "teensy_loader_cli", "--mcu=TEENSY41", "-w", "-v", hex_path])
print("\nГотово! Проверяй клавиатуру.")
