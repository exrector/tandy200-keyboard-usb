# Tandy 200 Keyboard — USB HID

Reverse-engineered USB HID conversion for the **Tandy 200** portable computer keyboard (1984, PCB: PLK004CAOX) using a **Teensy 4.1**.

The original keyboard connects via a 22-pin ribbon cable (CN401). This project replaces the original computer with a Raspberry Pi inside the Tandy 200 case, using Teensy 4.1 as a USB HID bridge.

---

## Features

- Full keyboard matrix scan (9×8, 72 keys)
- All keys working: letters, numbers, punctuation, F1–F12, arrows, modifiers
- Keyboard lock via NUM key (physical latch button)
- `[ ]` on a single physical key — firmware handles Shift internally
- 40ms debounce — eliminates ghost presses on aged contacts
- Works natively on Linux (Raspberry Pi), macOS, Windows

---

## Hardware

- **Teensy 4.1** (Teensyduino required)
- Tandy 200 keyboard (CN401 connector, 22-pin 2×11)

### CN401 Connector Pinout

| CN401 Pin | Signal | Description |
|-----------|--------|-------------|
| 1–9 | PA0–PA7, PB0 | Column strobe |
| 11 | POWER | Power button (not in matrix) |
| 13 | VDD | +3.3V from Teensy |
| 14 | GND | Ground |
| 15–22 | KR0–KR7 | Row return |

### Teensy 4.1 Pin Mapping

| Signal | Teensy Pin | | Signal | Teensy Pin |
|--------|------------|-|--------|------------|
| PA0 | 24 | | KR0 | 6 |
| PA1 | 12 | | KR1 | 20 |
| PA2 | 13 | | KR2 | 5 |
| PA3 | 15 | | KR3 | 4 |
| PA4 | 14 | | KR4 | 3 |
| PA5 | 16 | | KR5 | 22 |
| PA6 | 11 | | KR6 | 21 |
| PA7 | 9  | | KR7 | 23 |
| PB0 | 10 | | | |

---

## Keymap

```
PA0: LSHIFT  CTRL   GRPH   NUM    —      CAPS   CODE   F1
PA1: A       S      D      G      J      H      F      K
PA2: Z       X      C      B      M      N      V      L
PA3: 1       2      3      5      7      6      4      8
PA4: Q       W      E      T      U      Y      R      I
PA5: SPACE   BKSP   TAB    F2     F4     F3     ESC    ENTER
PA6: O       P      [/]    '      .      ,      ;      /
PA7: F5      F6     F7     F9     F11    F10    F8     F12
PB0: 9       0      -      LEFT   UP     RIGHT  =      DOWN
```

**Special keys:**
- **GRPH** → Right Alt (AltGr on Linux)
- **CODE** → Left GUI (Super/Win)
- **NUM** — physical latch: pressed = keyboard active, released = keyboard locked
- **[ ]** — one physical key: without Shift = `[`, with Shift = `]`

---

## Build & Flash

Requires [Arduino CLI](https://arduino.github.io/arduino-cli/) and [Teensyduino](https://www.pjrc.com/teensy/teensyduino.html).

```bash
# Compile
arduino-cli compile --fqbn "teensy:avr:teensy41:usb=serialhid,speed=600,opt=o2std,keys=en-us" --output-dir build tandy200-hid

# Flash — press Reset on Teensy first!
sudo teensy_loader_cli --mcu=TEENSY41 -w -v build/tandy200-hid.ino.hex
```

---

## Diagnostic Tools

### tandy200-diag

Flash `tandy200-diag/` to Teensy — it outputs raw matrix events over serial:

```
DOWN col=PA_idx row=KR_idx
```

### parse_keys.py

Reads serial output and prints unique key presses:

```bash
python3 parse_keys.py
```

### build_keymap.py

Interactive keymap builder — guides you through pressing each key, then generates and flashes the firmware automatically:

```bash
python3 build_keymap.py
```

---

## License

MIT
