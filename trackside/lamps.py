# Lights one signal
from machine import Pin


class Signal:
    def __init__(self, lamps, shared_positive):
        # lamps is a list of (colour, GPIO pin), most cautious first
        self.lit = 0 if shared_positive else 1
        self.caution = lamps[0][0]
        self.lamps = [(colour, Pin(pin, Pin.OUT, value=1 - self.lit)) for colour, pin in lamps]

    def has(self, colour):
        return any(colour == c for c, _ in self.lamps)

    def show(self, colour):
        for c, pin in self.lamps:
            pin.value(self.lit if c == colour else 1 - self.lit)

    def test(self):
        # Every lamp on
        for _, pin in self.lamps:
            pin.value(self.lit)
