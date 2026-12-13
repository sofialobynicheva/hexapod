# Hexapod calibration, measured Dec 13, 2026
# Facing the front (D1/D2 end): legs 1-3 on your left, 4-6 on your right, front to back.
#
# Each joint: (channel, straight_angle, dir)
#   straight_angle = servo angle where that joint is straight
#                    (hip: pointing out, femur: level, knee: in line with femur)
#   dir = +1 if increasing the servo angle moves the joint the "standard" way:
#         hip -> forward, femur -> up, knee -> bends down

LEGS = {
    1: {"hip": (15,  50, -1), "femur": (14,   90, +1), "knee": (13,  30, +1)},
    2: {"hip": (12,  80, -1), "femur": (11,   90, +1), "knee": (10,  30, +1)},
    3: {"hip": ( 9,  60, -1), "femur": ( 8, None, +1), "knee": (31,  34, +1)},  # femur 8: retest
    4: {"hip": (16, 160, +1), "femur": (17,   80, -1), "knee": (18, 150, -1)},
    5: {"hip": (19,  30, +1), "femur": (20,   90, -1), "knee": (21, 150, -1)},
    6: {"hip": (22,  70, +1), "femur": (23,   70, -1), "knee": (27, 150, -1)},
}

# Per-channel servo limits (default is 0-180)
LIMITS = {
    16: (0, 175),   # leg 4 hip: straight is near the top, rest its foot slightly back
    19: (5, 180),   # leg 5 hip: straight is near the bottom, rest its foot slightly forward
}