import time
from servos import Servos
from huskylib import HuskyLensLibrary

# ---- head setup ----
PAN_CH, TILT_CH = 1, 0                    # ch 1 turns left/right, ch 0 nods up/down
PAN_CENTER, TILT_CENTER = 100.0, 100.0    # head's real straight-ahead (from jog.py)
PAN_DIR, TILT_DIR = 1, -1             # flip either to the other sign if that axis turns AWAY from you
K = 0.02                                # degrees of turn per pixel of error, per update
DEADBAND = 10                             # ignore errors under 10 px so it doesn't jitter at center
PAN_LIMITS, TILT_LIMITS = (40, 160), (60, 140)

# ---- who it knows ----
NAMES = {1: "Sofia"}                      # add more as you teach them: {1: "Sofia", 2: "..."}


def describe(b):
    name = NAMES.get(b.ID, "a person I don't know" if b.ID == 0 else f"ID {b.ID}")
    side = "left" if b.x < 120 else "right" if b.x > 200 else "center"
    dist = "close" if b.width > 100 else "far" if b.width < 50 else "medium distance"
    return f"I see {name}, {side}, {dist}"


def read_faces(hl):
    try:
        res = hl.blocks()
    except IndexError:                    # library crashes when nothing is in view
        return []
    if not isinstance(res, list):
        res = [res] if res else []
    return res


hl = HuskyLensLibrary("SERIAL", "/dev/ttyUSB0")
s = Servos()
pan, tilt = PAN_CENTER, TILT_CENTER
last_msg = ""

try:
    s.power_on()
    s.set_angle(PAN_CH, pan)
    s.set_angle(TILT_CH, tilt)

    while True:
        faces = read_faces(hl)

        if faces:
            known = [f for f in faces if f.ID in NAMES]
            b = (known or faces)[0]       # follow someone it knows first, otherwise any face

            msg = describe(b)
            if msg != last_msg:           # only print when something changes
                print(msg)
                last_msg = msg

            ex, ey = b.x - 160, b.y - 120     # how far the face is from image center (320x240)
            if abs(ex) > DEADBAND:
             pan -= max(-2, min(2, PAN_DIR * K * ex))     # at most 2° per update
            if abs(ey) > DEADBAND:
             tilt -= max(-2, min(2, TILT_DIR * K * ey))
            pan = max(PAN_LIMITS[0], min(PAN_LIMITS[1], pan))
            tilt = max(TILT_LIMITS[0], min(TILT_LIMITS[1], tilt))
            s.set_angle(PAN_CH, pan)
            s.set_angle(TILT_CH, tilt)

        elif last_msg != "I don't see anyone":
            last_msg = "I don't see anyone"
            print(last_msg)

        time.sleep(0.05)
finally:
    s.relax()
    s.power_off()