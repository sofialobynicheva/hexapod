import sys
import time
from servos import Servos

KNEES_AT_10 = {10, 13, 31}
KNEES_AT_170 = {18, 21, 27}
HEAD = [0, 1]
LEGS = [15, 14, 13,   12, 11, 10,   9, 8, 31,
        16, 17, 18,   19, 20, 21,   22, 23, 27]

def pose_angle(ch):
    if ch in KNEES_AT_10:
        return 10
    if ch in KNEES_AT_170:
        return 170
    return 90

# python3 straighten.py 15 14 13  -> only those channels
# python3 straighten.py           -> everything
channels = [int(a) for a in sys.argv[1:]] or HEAD + LEGS

s = Servos()
try:
    s.power_on()
    for ch in channels:
        s.set_angle(ch, pose_angle(ch))
        print(f"ch {ch:2d} -> {pose_angle(ch)}°")
        time.sleep(0.3)
    input("\nHolding. Press Enter to release.")
finally:
    s.relax()
    s.power_off()
    print("Released.")



    