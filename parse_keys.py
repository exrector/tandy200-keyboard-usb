#!/usr/bin/env python3
"""
Tandy 200 — Key Scanner Parser
Нажимай клавиши в любом темпе. Ctrl+C — показать результат.
"""
import serial
import serial.tools.list_ports
import sys
import time

def find_port():
    for p in serial.tools.list_ports.comports():
        if "usbmodem" in p.device or "usbserial" in p.device:
            return p.device
    return None

def open_port(port):
    ser = serial.Serial(port, 115200, timeout=0.2)
    time.sleep(0.5)  # ждём стабилизации после открытия
    ser.reset_input_buffer()
    return ser

# Ждём появления порта
print("Ищу Teensy...", flush=True)
while True:
    port = find_port()
    if port:
        break
    time.sleep(0.5)

print(f"Порт: {port}", flush=True)
ser = open_port(port)

detected = {}  # (col, row) -> count

print()
print("=" * 50)
print("  Нажимай клавиши по одной. Ctrl+C — готово.")
print("=" * 50)
print(flush=True)

try:
    while True:
        try:
            raw = ser.readline().decode("utf-8", errors="ignore").strip()
        except serial.SerialException:
            # Teensy переподключился — ждём и переоткрываем
            print("  [переподключение...]", flush=True)
            ser.close()
            time.sleep(1.5)
            while True:
                port = find_port()
                if port:
                    break
                time.sleep(0.5)
            ser = open_port(port)
            print(f"  [восстановлено: {port}]", flush=True)
            continue

        if not raw or not raw.startswith("DOWN"):
            continue

        # Формат: DOWN col=7 row=14
        parts = raw.split()
        col = row = None
        for p in parts:
            if p.startswith("col="):
                col = int(p[4:])
            elif p.startswith("row="):
                row = int(p[4:])
        if col is None or row is None:
            continue

        key = (col, row)
        if key not in detected:
            detected[key] = 0
            print(f"  NEW  col={col:2d}  row={row:2d}    (всего: {len(detected)})", flush=True)
        detected[key] += 1

except KeyboardInterrupt:
    pass

print()
print("=" * 50)
print(f"  Уникальных клавиш: {len(detected)}")
print("=" * 50)
print()
print("--- РЕЗУЛЬТАТ (скопируй и отправь) ---")
for (col, row) in sorted(detected):
    print(f"col={col:2d}  row={row:2d}")
print("--- КОНЕЦ ---")

ser.close()
