import math
import time
from ik import ik, angles_to_servos

MOUNT_DEG = {1: -36, 2: -90, 3: -144, 4: 36, 5: 90, 6: 144}
HIP_RADIUS = {1: 94, 2: 85, 3: 94, 4: 94, 5: 85, 6: 94}
RIGHT_SIDE = {1, 2, 3}

OUT = 140
Z_SIT = 20
Z_STAND = 80
LIFT = 30

GAITS = {
    "wave":   {"period": 3.0, "duty": 5 / 6,
               "swing_start": {3: 0/6, 2: 1/6, 1: 2/6, 6: 3/6, 5: 4/6, 4: 5/6}},
    "tripod": {"period": 1.2, "duty": 0.5,
               "swing_start": {1: 0.0, 3: 0.0, 5: 0.0, 2: 0.5, 4: 0.5, 6: 0.5}},
}


def hip_xy(leg):
    th = math.radians(MOUNT_DEG[leg])
    return HIP_RADIUS[leg] * math.cos(th), HIP_RADIUS[leg] * math.sin(th)


def neutral_foot(leg):
    th = math.radians(MOUNT_DEG[leg])
    hx, hy = hip_xy(leg)
    return hx + OUT * math.cos(th), hy + OUT * math.sin(th)


def body_to_leg(leg, fx, fy, z):
    th = math.radians(MOUNT_DEG[leg])
    ux, uy = math.cos(th), math.sin(th)
    fwd = (-uy, ux) if leg in RIGHT_SIDE else (uy, -ux)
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


def gait_feet(phase, gait, step, turn_deg, lift_scale=1.0):
    """phase: 0..1 through the cycle. step: mm forward per cycle (negative = back).
    turn_deg: degrees the body turns per cycle (positive = left)."""
    g = GAITS[gait]
    duty = g["duty"]
    feet = {}
    for leg in range(1, 7):
        p = (phase + (duty - g["swing_start"][leg]) % 1.0) % 1.0
        if p < duty:                       # stance: k goes +0.5 -> -0.5
            k = 0.5 - p / duty
            lift = 0.0
        else:                              # swing: k goes -0.5 -> +0.5
            frac = (p - duty) / (1 - duty)
            k = -0.5 + frac
            lift = LIFT * lift_scale * math.sin(math.pi * frac)
        nx, ny = neutral_foot(leg)
        a = math.radians(turn_deg * k)     # rotate the foot around the body center
        rx = nx * math.cos(a) - ny * math.sin(a)
        ry = nx * math.sin(a) + ny * math.cos(a)
        feet[leg] = (rx + step * k, ry, Z_STAND - lift)
    return feet