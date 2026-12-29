# Counts magnets passing one reed switch
from time import ticks_ms, ticks_diff

NOISE_MS = 2    # the switch must stay open or closed this long to be believed
WRAP = 1000     # counts go back to 0 here, to keep messages short


class Switch:
    def __init__(self, pin, repeat_ms):
        # A pass ends once the switch has been open for repeat_ms. If it closes
        # again before that, it is the same magnet.
        self.pin = pin
        self.repeat_ms = repeat_ms
        self.closed = False      # a pass is under way
        self.passes = 0
        # About the latest pass, for setting repeat_ms
        self.repeats = 0         # extra closures ignored
        self.longest_gap = 0     # the longest gap before one of those, in ms
        self.gap_before = 0      # how long it was open before this pass, in ms
        self.raw = False
        self.changed = ticks_ms()
        self.steady = False      # raw without the noise
        self.opened = self.changed

    def update(self, now):
        raw = self.pin.value() == 0
        if raw != self.raw:
            self.raw = raw
            self.changed = now
            return
        still = ticks_diff(now, self.changed)
        if raw != self.steady and still >= NOISE_MS:
            self.steady = raw
            if raw:
                self._close(ticks_diff(self.changed, self.opened))
            else:
                self.opened = self.changed
        if self.closed and not raw and still >= self.repeat_ms:
            self.closed = False

    def _close(self, gap):
        if self.closed:
            self.repeats += 1
            self.longest_gap = max(self.longest_gap, gap)
        else:
            self.closed = True
            self.passes = (self.passes + 1) % WRAP
            self.repeats = 0
            self.longest_gap = 0
            self.gap_before = gap
