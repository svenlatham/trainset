# Lights one signal
from machine import Pin


class Signal:
    def __init__(self, lamps):
        # lamps is a list of (colour, GPIO pin), most cautious first
        self.caution = lamps[0][0]
        self.lamps = [(colour, Pin(pin, Pin.OUT, value=0)) for colour, pin in lamps]

    def has(self, colour):
        return any(colour == c for c, _ in self.lamps)

    def show(self, colour):
        # One pin high and the rest low. This also suits a two-wire signal
        # joined across two pins, where the current's direction sets the colour.
        for c, pin in self.lamps:
            pin.value(c == colour)
