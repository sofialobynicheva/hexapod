import time
from servos import Servos

s = Servos()
try:
    s.power_on()
    while True:
        raw = input("Channel (0-31, or 'q' to quit): ").strip()
        if raw.lower() == "q":
            break
        try:
            ch = int(raw)
        except ValueError:
            print("Enter an integer channel (0-31) or 'q'.")
            continue
        if not 0 <= ch <= 31:
            print("Channel must be between 0 and 31.")
            continue

        for angle in (90, 80, 100, 90):
            s.set_angle(ch, angle)
            time.sleep(1)
        print(f"Moved channel {ch}")
finally:
    s.relax()
    s.power_off()
