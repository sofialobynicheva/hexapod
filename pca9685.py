import time
import smbus

MODE1 = 0x00
PRESCALE = 0xFE
LED0_ON_L = 0x06   # channel 0's first register


class PCA9685:
    def __init__(self, address, bus=1):
        self.bus = smbus.SMBus(bus)
        self.address = address
        # Clears both SLEEP (bit 4, 0x10) so the oscillator runs, and
        # ALLCALL (bit 0, 0x01) so it stops responding to the 0x70 all-call address.
        self.write(MODE1, 0x00)

    def write(self, reg, value):
        self.bus.write_byte_data(self.address, reg, value)

    def read(self, reg):
        return self.bus.read_byte_data(self.address, reg)

    def set_freq(self, hz):
        prescale = round(25_000_000 / (4096 * hz)) - 1
        old_mode = self.read(MODE1)
        sleep_mode = (old_mode & 0x7F) | 0x10   # clear RESTART bit, set SLEEP bit
        self.write(MODE1, sleep_mode)
        self.write(PRESCALE, prescale)
        self.write(MODE1, old_mode)
        time.sleep(0.005)
        self.write(MODE1, old_mode | 0x80)      # set RESTART bit

    def set_pwm(self, channel, on, off):
        base = LED0_ON_L + 4 * channel
        self.write(base, on & 0xFF)
        self.write(base + 1, on >> 8)
        self.write(base + 2, off & 0xFF)
        self.write(base + 3, off >> 8)

    def full_off(self, channel):
        self.set_pwm(channel, 0, 0x1000)
