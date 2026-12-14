import time
from servos import Servos
from huskylib import HuskyLensLibrary
from gait import GAITS, Z_SIT, Z_STAND, set_feet, neutral_feet, move_height, gait_feet

GAIT = "wave"
PAN_CH, PAN_CENTER, PAN_DIR = 1, 100.0, -1     # same as track.py
TILT_CH, TILT_CENTER = 0, 100.0                # tilt just held level
K_PAN, DEADBAND, PAN_LIMITS = 0.05, 10, (40, 160)

TURN_DIR = 1          # flip to -1 if the body turns AWAY from you
TURN_GAIN = 0.4       # degrees of body turn per degree the head is off-center
TURN_MAX = 10         # max degrees of turn per gait cycle
STEP_MAX = 30         # max mm forward per gait cycle
TARGET_W = 100        # face width (px) where it stops: closer = bigger
LOST_TIMEOUT = 1.0    # seconds without a face -> stop walking
CAM_EVERY = 5         # read the camera every 5th loop (10 times/s)
DT = 0.02


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def read_face(hl):
    try:
        res = hl.blocks()
    except IndexError:
        return None
    if not isinstance(res, list):
        res = [res] if res else []
    learned = [b for b in res if b.ID == 1]     # prefer YOUR face (learned ID 1)
    return (learned or res or [None])[0]


hl = HuskyLensLibrary("SERIAL", "/dev/ttyUSB0")
s = Servos()
standing = False
pan = PAN_CENTER
step = turn = step_target = turn_target = 0.0
phase, tick, last_seen = 0.0, 0, 0.0
T = GAITS[GAIT]["period"]

try:
    s.power_on()
    s.set_angle(PAN_CH, pan)
    s.set_angle(TILT_CH, TILT_CENTER)
    set_feet(s, neutral_feet(Z_SIT), delay=0.3)
    time.sleep(1)
    move_height(s, Z_SIT, Z_STAND)
    standing = True

    last = time.monotonic()
    while True:
        now = time.monotonic()
        dt, last = now - last, now

        if tick % CAM_EVERY == 0:
            face = read_face(hl)
            if face:
                last_seen = now
                ex = face.x - 160
                if abs(ex) > DEADBAND:
                    pan = clamp(pan - PAN_DIR * K_PAN * ex, *PAN_LIMITS)
                    s.set_angle(PAN_CH, pan)
                turn_target = clamp(TURN_DIR * TURN_GAIN * (pan - PAN_CENTER), -TURN_MAX, TURN_MAX)
                step_target = clamp(STEP_MAX * (TARGET_W - face.width) / 40, 0, STEP_MAX)
            elif now - last_seen > LOST_TIMEOUT:
                step_target = turn_target = 0.0
        tick += 1

        step += 0.05 * (step_target - step)       # smooth changes, no lurching
        turn += 0.05 * (turn_target - turn)
        activity = min(1.0, 3 * (abs(step) / STEP_MAX + abs(turn) / TURN_MAX))

        phase = (phase + dt / T) % 1.0
        set_feet(s, gait_feet(phase, GAIT, step, turn, lift_scale=activity))
        time.sleep(DT)
finally:
    try:
        if standing:
            move_height(s, Z_STAND, Z_SIT)
    finally:
        s.relax()
        s.power_off()