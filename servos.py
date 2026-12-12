from gpiozero import OutputDevice
from pca9685 import PCA9685


class Servos:
    def __init__(self):
        self.chip_a = PCA9685(0x41)   # channels 0-15
        self.chip_b = PCA9685(0x40)   # channels 16-31
        self.chip_a.set_freq(50)
        self.chip_b.set_freq(50)
        # GPIO4 low = servo power ON, so active_high=False makes .on() mean "power on"
        self.power = OutputDevice(4, active_high=False, initial_value=False)

    def angle_to_ticks(self, deg):
        deg = max(0, min(180, deg))
        pulse_us = 500 + (deg / 180) * 2000
        return round((pulse_us / 20_000) * 4096)

    def set_angle(self, ch, deg):
        if not 0 <= ch <= 31:
            raise ValueError(f"channel must be in 0..31, got {ch}")
        chip = self.chip_a if ch < 16 else self.chip_b
        local = ch % 16
        chip.set_pwm(local, 0, self.angle_to_ticks(deg))

    def relax(self):
        for local in range(16):
            self.chip_a.full_off(local)
            self.chip_b.full_off(local)

    def power_on(self):
        self.power.on()

    def power_off(self):
        self.power.off()
