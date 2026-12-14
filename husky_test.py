import time
from huskylib import HuskyLensLibrary

hl = HuskyLensLibrary("SERIAL", "/dev/ttyUSB0")   # use whatever step 2 showed
print("knock:", hl.knock())

while True:
    try:
        res = hl.blocks()
    except IndexError:      # library crashes when nothing is in view
        res = []
    if not isinstance(res, list):
        res = [res] if res else []
    for b in res:
        print(f"ID {b.ID}: x={b.x} y={b.y} w={b.width} h={b.height}")
    if not res:
        print("nothing seen")
    time.sleep(0.2)