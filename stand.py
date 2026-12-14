import time
from servos import Servos
from ik import ik, angles_to_servos

OUT = 140       # how far out each foot sits from its hip (mm)
Z_START = 20    # feet low enough to touch the floor while the body still rests on its belly
Z_STAND = 80    # standing height: feet 80 mm below the femur pivots
STEPS = 30      # more steps = slower, smoother rise

def set_all_feet(s, z, delay=0.0):
    for leg in range(1, 7):
        for ch, angle in angles_to_servos(leg, ik((0, OUT, z))).items():
            s.set_angle(ch, angle)
        time.sleep(delay)

s = Servos()
try:
    s.power_on()
    set_all_feet(s, Z_START, delay=0.3)      # one leg at a time, so the battery isn't hit all at once
    time.sleep(1)

    for i in range(STEPS + 1):               # rise slowly
        set_all_feet(s, Z_START + (Z_STAND - Z_START) * i / STEPS)
        time.sleep(0.05)

    input("Standing! Press Enter to sit back down.")

    for i in range(STEPS, -1, -1):           # lower slowly, so it doesn't drop when the servos relax
        set_all_feet(s, Z_START + (Z_STAND - Z_START) * i / STEPS)
        time.sleep(0.05)
finally:
    s.relax()
    s.power_off()