import time
from servos import Servos
from huskylib import HuskyLensLibrary

hl = HuskyLensLibrary("SERIAL", "/dev/ttyUSB0")
s = Servos()
try:
    s.power_on()
    s.set_angle(1, 100)       # hold the head still, facing forward
    s.set_angle(0, 100)

    hl.algorthim("ALGORITHM_FACE_RECOGNITION")
    hl.forget()               # wipe the old (bad) learning
    print("Stand in front of the camera and look at it.")
    for n in (3, 2, 1):
        print(n)
        time.sleep(1)

    for i in range(5):
        print(f"Learning {i + 1}/5 - turn your head a little each time")
        hl.learn(1)           # save your face as ID 1
        time.sleep(1.5)

    hl.setCustomName("Sofia", 1)   # name it once, after ID 1 exists

    print("\nChecking...")
    for _ in range(10):
        try:
            res = hl.blocks()
        except IndexError:
            res = []
        if not isinstance(res, list):
            res = [res] if res else []
        print("  I see:", [f"ID {b.ID}" for b in res] or "nobody")
        time.sleep(0.5)
finally:
    s.relax()
    s.power_off()