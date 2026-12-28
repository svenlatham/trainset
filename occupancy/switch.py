# Counts magnets passing one reed switch
from time import ticks_ms, ticks_diff

CLOSE_MS = 2    # ignore closures shorter than this (electrical noise)
OPEN_MS = 100   # a switch that closes again within this time is the same pass
WRAP = 1000     # counts go back to 0 here, to keep messages short


class Switch:
    def __init__(self, pin):
        self.pin = pin
        self.closed = False
        self.passes = 0
        self.raw = False
        self.changed = ticks_ms()

    def update(self, now):
        raw = self.pin.value() == 0
        if raw != self.raw:
            self.raw = raw
            self.changed = now
        elif raw != self.closed:
            if ticks_diff(now, self.changed) >= (CLOSE_MS if raw else OPEN_MS):
                self.closed = raw
                if raw:
                    self.passes = (self.passes + 1) % WRAP
