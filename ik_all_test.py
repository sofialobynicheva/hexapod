import time
from servos import Servos
from ik import ik, angles_to_servos

target = (0, 140, 60)   # same spot in every leg's own frame

s = Servos()
try:
    s.power_on()
    for leg in range(1, 7):
        for ch, angle in angles_to_servos(leg, ik(target)).items():
            s.set_angle(ch, angle)
            time.sleep(0.1)   # staggered so they don't all pull current at once
    input("All 6 legs should look the same. Press Enter to release.")
finally:
    s.relax()
    s.power_off()