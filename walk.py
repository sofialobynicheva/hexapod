import math
import sys
import time

from servos import Servos
from ik import ik, angles_to_servos

# ---------------- Body geometry (mm) ----------------
# Body frame: X = forward (toward the D1/D2 end), Y = robot's LEFT.
# Legs 1-3 are the robot's RIGHT side (your left when facing it), 4-6 its LEFT side.
MOUNT_DEG = {1: -36, 2: -90, 3: -144, 4: 36, 5: 90, 6: 144}  # direction each leg points when straight
HIP_RADIUS = {1: 94, 2: 85, 3: 94, 4: 94, 5: 85, 6: 94}      # body center -> hip pivot
RIGHT_SIDE = {1, 2, 3}

OUT = 140       # neutral foot distance out from its hip
Z_SIT = 20      # feet touching floor, body resting
Z_STAND = 80    # standing height
LIFT = 30       # how high a swinging foot lifts
DT = 0.02       # control loop period: 50 updates per second

# ---------------- Gaits ----------------
# duty = fraction of each cycle a foot spends on the ground
# swing_start = when (fraction of the cycle) each leg lifts off
GAITS = {
    "wave": {   # one leg in the air at a time: slow, very stable
        "period": 3.0,
        "duty": 5 / 6,
        "swing_start": {3: 0/6, 2: 1/6, 1: 2/6, 6: 3/6, 5: 4/6, 4: 5/6},
    },
    "tripod": {  # 3 legs in the air at a time: fast
        "period": 1.2,
        "duty": 0.5,
        "swing_start": {1: 0.0, 3: 0.0, 5: 0.0, 2: 0.5, 4: 0.5, 6: 0.5},
    },
}


def hip_xy(leg):
    th = math.radians(MOUNT_DEG[leg])
    return HIP_RADIUS[leg] * math.cos(th), HIP_RADIUS[leg] * math.sin(th)


def neutral_foot(leg):
    th = math.radians(MOUNT_DEG[leg])
    hx, hy = hip_xy(leg)
    return hx + OUT * math.cos(th), hy + OUT * math.sin(th)


def body_to_leg(leg, fx, fy, z):
    """Foot target in body frame -> (forward, out, down) in that leg's own frame."""
    th = math.radians(MOUNT_DEG[leg])
    ux, uy = math.cos(th), math.sin(th)                         # unit vector pointing out along the leg
    fwd = (-uy, ux) if leg in RIGHT_SIDE else (uy, -ux)         # perpendicular that points toward the front
    hx, hy = hip_xy(leg)
    dx, dy = fx - hx, fy - hy
    return (dx * fwd[0] + dy * fwd[1], dx * ux + dy * uy, z)


def set_feet(s, feet, delay=0.0):
    for leg, (fx, fy, z) in feet.items():
        for ch, angle in angles_to_servos(leg, ik(body_to_leg(leg, fx, fy, z))).items():
            s.set_angle(ch, angle)
        time.sleep(delay)


def neutral_feet(z):
    return {leg: (*neutral_foot(leg), z) for leg in range(1, 7)}


def move_height(s, z_from, z_to, steps=30):
    for i in range(steps + 1):
        set_feet(s, neutral_feet(z_from + (z_to - z_from) * i / steps))
        time.sleep(0.05)


def gait_feet(t, gait, step, total):
    g = GAITS[gait]
    T, duty = g["period"], g["duty"]
    ramp = max(0.0, min(1.0, t / T, (total - t) / T))   # ease in on the first cycle, out on the last
    S = step * ramp
    feet = {}
    for leg in range(1, 7):
        offset = (duty - g["swing_start"][leg]) % 1.0
        p = (t / T + offset) % 1.0
        if p < duty:                        # stance: foot on ground, slides back -> body moves forward
            frac = p / duty
            x = S / 2 - S * frac
            lift = 0.0
        else:                               # swing: foot in the air, moves forward for the next step
            frac = (p - duty) / (1 - duty)
            x = -S / 2 + S * frac
            lift = LIFT * math.sin(math.pi * frac)
        nx, ny = neutral_foot(leg)
        feet[leg] = (nx + x, ny, Z_STAND - lift)
    return feet


# usage: python3 walk.py [wave|tripod] [cycles] [step_mm]   (negative step = walk backward)
gait = sys.argv[1] if len(sys.argv) > 1 else "wave"
cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 4
step = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0

s = Servos()
standing = False
try:
    s.power_on()
    set_feet(s, neutral_feet(Z_SIT), delay=0.3)   # one leg at a time
    time.sleep(1)
    move_height(s, Z_SIT, Z_STAND)
    standing = True
    time.sleep(0.5)

    total = cycles * GAITS[gait]["period"]
    start = time.monotonic()
    while (t := time.monotonic() - start) < total:
        set_feet(s, gait_feet(t, gait, step, total))
        time.sleep(DT)

    set_feet(s, neutral_feet(Z_STAND))
    time.sleep(0.5)
finally:
    try:
        if standing:
            move_height(s, Z_STAND, Z_SIT)   # sit down gently, even after Ctrl+C
    finally:
        s.relax()
        s.power_off()