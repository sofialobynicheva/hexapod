import time
from servos import Servos

PAN_CH, TILT_CH = 1, 0     # swap if yours are wired the other way
SWING = 30                  # how far to move each way from center (degrees)

def sweep(s, ch, name):
    print(f"\n{name} (ch {ch}): center -> one way -> other way -> center")
    for angle in (90, 90 + SWING, 90 - SWING, 90):
        print(f"  {angle}°")
        s.set_angle(ch, angle)
        time.sleep(1)

s = Servos()
try:
    s.power_on()
    s.set_angle(PAN_CH, 90)
    s.set_angle(TILT_CH, 90)
    time.sleep(1)

    sweep(s, PAN_CH, "PAN")
    sweep(s, TILT_CH, "TILT")

    input("\nBoth centered. Is the head facing straight ahead and level? Press Enter to release.")
finally:
    s.relax()
    s.power_off()