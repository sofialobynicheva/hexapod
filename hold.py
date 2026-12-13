import sys
from servos import Servos

ch = int(sys.argv[1])
deg = float(sys.argv[2]) if len(sys.argv) > 2 else 90

s = Servos()
try:
    s.power_on()
    s.set_angle(ch, deg)
    input(f"Holding ch {ch} at {deg}°. Press Enter to release.")
finally:
    s.relax()
    s.power_off()