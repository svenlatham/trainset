import machine

class TrainManager:
    # forward(), reverse() and stop() only set a target and return at once.
    # update() moves one step towards it and must be called regularly,
    # e.g. every 100ms from a timer (see main.py).

    def __init__(self, _a, _b, _c):
        self.a = machine.Pin(_a, machine.Pin.OUT)
        self.b = machine.Pin(_b, machine.Pin.OUT)
        self.pwm = machine.PWM(machine.Pin(_c))
        self.pwm.freq(500)
        self.pwm.duty_u16(0)
        self.a.off()
        self.b.off()
        # Speeds are -100 to 100: positive is forward, negative is reverse
        self.speed = 0
        self.target = 0
        self.accel = 10

    def forward(self, _speed=100):
        self.target = self._limit(_speed)

    def reverse(self, _speed=100):
        self.target = -self._limit(_speed)

    def stop(self):
        print("Stopping")
        self.target = 0

    def update(self):
        # Read once, as the target could change part way through
        target = self.target
        if self.speed == target:
            return
        if self.speed < target:
            new = min(self.speed + self.accel, target)
        else:
            new = max(self.speed - self.accel, target)
        # Always rest at zero for one step before changing direction
        if self.speed * new < 0:
            new = 0
        self._apply(new)
        if new == 0 and target == 0:
            print("Stopped")

    def _limit(self, _speed):
        return max(0, min(100, int(_speed)))

    def _apply(self, _speed):
        if _speed == 0:
            self.pwm.duty_u16(0)
            self.a.off()
            self.b.off()
        elif _speed > 0:
            self.b.off()
            self.a.on()
        else:
            self.a.off()
            self.b.on()
        self.speed = _speed
        self.pwm.duty_u16(abs(_speed) * 655)
