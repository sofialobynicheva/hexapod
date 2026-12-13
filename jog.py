from servos import Servos

KNEES_AT_10 = {10, 13, 31}
KNEES_AT_170 = {18, 21, 27}

def pose_angle(ch):
    if ch in KNEES_AT_10:
        return 10
    if ch in KNEES_AT_170:
        return 170
    return 90

s = Servos()
results = {}
try:
    s.power_on()
    while True:
        raw = input("\nChannel to adjust (or 'q' to finish): ").strip()
        if raw == "q":
            break
        ch = int(raw)
        angle = pose_angle(ch)
        s.set_angle(ch, angle)
        print("  +/- = 1°   ++/-- = 5°   type a number to jump   'done' when it's straight")
        while True:
            cmd = input(f"  ch {ch} at {angle}° > ").strip()
            if cmd == "done":
                results[ch] = angle
                s.relax()   # let it go limp before moving on
                break
            elif cmd == "+":  angle += 1
            elif cmd == "-":  angle -= 1
            elif cmd == "++": angle += 5
            elif cmd == "--": angle -= 5
            else:
                try:
                    angle = int(cmd)
                except ValueError:
                    print("  ?")
                    continue
            angle = max(0, min(180, angle))
            s.set_angle(ch, angle)
finally:
    s.relax()
    s.power_off()
    print("\nStraight angles found:")
    for ch, a in sorted(results.items()):
        print(f"  ch {ch:2d}: {a}°  (offset {a - pose_angle(ch):+d}°)")