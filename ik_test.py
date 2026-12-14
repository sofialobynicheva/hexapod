from servos import Servos
from ik import ik, angles_to_servos

target = (0, 140, 60)   # straight out, 140 mm from hip, 60 mm down
cmds = angles_to_servos(1, ik(target))
print(cmds)

s = Servos()
try:
    s.power_on()
    for ch, angle in cmds.items():
        s.set_angle(ch, angle)
    input("Measure leg 1's foot, then press Enter.")
finally:
    s.relax()
    s.power_off()
    