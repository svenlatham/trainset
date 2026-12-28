# Detects magnets crossing a block boundary, using two reed switches (a, b).
#
# The switches sit close enough together for one magnet to close both at once
# as it passes. A crossing is a, a+b, b (or the reverse). Because the switches
# overlap, a train that stops over them and backs out is not counted.
from time import ticks_ms, ticks_diff

CLOSE_MS = 2   # ignore closures shorter than this (electrical noise)
OPEN_MS = 10   # ignore openings shorter than this (contact bounce)


class Switch:
    def __init__(self, pin):
        self.pin = pin
        self.closed = False
        self.raw = False
        self.changed = ticks_ms()

    def read(self, now):
        raw = self.pin.value() == 0
        if raw != self.raw:
            self.raw = raw
            self.changed = now
        elif raw != self.closed:
            if ticks_diff(now, self.changed) >= (CLOSE_MS if raw else OPEN_MS):
                self.closed = raw
        return self.closed


class Boundary:
    def __init__(self, pin_a, pin_b):
        self.a = Switch(pin_a)
        self.b = Switch(pin_b)
        self.net = 0       # magnets passed from a to b, less those from b to a
        self.faults = 0    # passes that could not be understood
        self.now = ""      # which switches are closed: "", "a", "b" or "ab"
        self.entry = ""    # the first value of now in this pass
        self.both = False  # both switches have been closed in this pass
        self.partial = ""  # the last pass only reached this switch

    def busy(self):
        return self.now != ""

    def update(self, now):
        a = self.a.read(now)
        b = self.b.read(now)
        state = ("a" if a else "") + ("b" if b else "")
        if state == self.now:
            return
        before = self.now
        self.now = state
        if before == "":
            self.entry = state
            self.both = False
        if state == "ab":
            self.both = True
        if state == "":
            self._finish(before)

    def _finish(self, leaving):
        if not self.both:
            # Only one switch closed. That is a train backing out, unless the
            # other switch does the same next: then a magnet may have crossed
            # without ever closing both, so the switches are too far apart.
            if self.entry != leaving or (self.partial and self.partial != leaving):
                self.faults += 1
                self.partial = ""
            else:
                self.partial = leaving
            return
        self.partial = ""
        if self.entry == "ab" or leaving == "ab":
            self.faults += 1  # too fast to see the direction
        elif self.entry != leaving:
            self.net += 1 if leaving == "b" else -1
