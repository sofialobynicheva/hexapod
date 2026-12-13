import math
import random
from calibration import LEGS, LIMITS

L1 = 33.0
L2 = 90.0
L3 = 110.0


def _acos_checked(value: float, label: str) -> float:
    if value < -1.0 or value > 1.0:
        # Allow tiny floating-point overshoot right on the workspace boundary
        if abs(value) <= 1.0 + 1e-9:
            value = max(-1.0, min(1.0, value))
        else:
            raise ValueError(f"Target unreachable ({label} cos={value:.4f})")
    return math.acos(value)


def ik(point: tuple[float, float, float]) -> tuple[float, float, float]:
    """Convert foot target (x_forward, y_outward, z_down) in mm to (hip, femur, knee) degrees."""
    x, y, z = point
    hip = math.degrees(math.atan2(x, y))
    r = math.hypot(x, y)
    dr = r - L1
    d = math.hypot(dr, z)

    min_reach = abs(L2 - L3)
    max_reach = L2 + L3
    if d == 0.0 or d < min_reach - 1e-9 or d > max_reach + 1e-9:
        raise ValueError(
            f"Target unreachable: d={d:.2f} mm outside [{min_reach:.2f}, {max_reach:.2f}] mm"
        )

    gamma = _acos_checked((L2**2 + L3**2 - d**2) / (2.0 * L2 * L3), "knee")
    knee = 180.0 - math.degrees(gamma)

    alpha = math.atan2(z, dr)
    beta = _acos_checked((L2**2 + d**2 - L3**2) / (2.0 * L2 * d), "femur")
    femur = math.degrees(beta - alpha)

    return (hip, femur, knee)


def fk(angles: tuple[float, float, float]) -> tuple[float, float, float]:
    """Convert (hip, femur, knee) degrees back to foot position (x_forward, y_outward, z_down) in mm."""
    hip, femur, knee = angles
    theta_h = math.radians(hip)
    theta_f = math.radians(femur)
    theta_t = theta_f - math.radians(knee)

    r = L1 + L2 * math.cos(theta_f) + L3 * math.cos(theta_t)
    z = -L2 * math.sin(theta_f) - L3 * math.sin(theta_t)
    x = r * math.sin(theta_h)
    y = r * math.cos(theta_h)
    return (x, y, z)


def angles_to_servos(leg_id: int, angles: tuple[float, float, float]) -> dict[int, float]:
    """Map (hip, femur, knee) joint angles to clamped servo angles for one leg."""
    joint_map = dict(zip(("hip", "femur", "knee"), angles))
    commands: dict[int, float] = {}

    for joint_name, joint_angle in joint_map.items():
        channel, straight, direction = LEGS[leg_id][joint_name]
        if straight is None:
            raise ValueError(f"Leg {leg_id} {joint_name} (ch {channel}) is not calibrated yet")

        servo = straight + direction * joint_angle
        low, high = LIMITS.get(channel, (0, 180))
        commands[channel] = max(low, min(high, servo))

    return commands


if __name__ == "__main__":
    rng = random.Random(42)
    tested = 0
    max_err = 0.0

    while tested < 200:
        cand = (
            rng.uniform(-90.0, 90.0),
            rng.uniform(45.0, 190.0),
            rng.uniform(-40.0, 140.0),
        )
        try:
            recovered = fk(ik(cand))
        except ValueError:
            continue

        err = math.dist(cand, recovered)
        max_err = max(max_err, err)
        assert err < 1e-6, f"Mismatch for {cand}: got {recovered} (err={err})"
        tested += 1

    print(f"Passed {tested} random IK->FK checks (max error: {max_err:.2e} mm)")
