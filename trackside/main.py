# Trackside Pico: reports magnets passing its reed switches, and lights its
# signals as the controller says. config.py lists what is fitted to this one.
from binascii import hexlify
from os import urandom
from time import sleep_ms, ticks_ms, ticks_diff
from machine import Pin
from switch import Switch
from lamps import Signal
from node import Node
import config

led = Pin("LED", Pin.OUT)

# Changes at every start, so the controller can tell that counts were reset
boot = hexlify(urandom(2)).decode()

switches = [Switch(Pin(pin, Pin.IN, Pin.PULL_UP), config.REPEAT_MS) for pin in config.SWITCHES]
signals = [Signal(lamps) for lamps in config.SIGNALS]
signals_set = ticks_ms()


def caution():
    for signal in signals:
        signal.show(signal.caution)


def handle(words):
    global signals_set
    if words == ["STAT"]:
        reply = ["STAT", boot] + ["%d,%d" % (s.passes, s.closed) for s in switches]
    elif words[:1] == ["LAST"] and words[1:] in [[str(i)] for i in range(len(switches))]:
        s = switches[int(words[1])]
        reply = words + [str(n) for n in (s.passes, s.repeats, s.longest_gap, s.gap_before)]
    elif (words[:1] == ["SHOW"] and len(words) == len(signals) + 1
            and all(s.has(colour) for s, colour in zip(signals, words[1:]))):
        for signal, colour in zip(signals, words[1:]):
            signal.show(colour)
        signals_set = ticks_ms()
        reply = words
    else:
        return ["ERR"]
    led.toggle()  # flickers while the controller is talking to us
    return reply


# Lamp test: every lamp looks lit for a second, then caution until told
# otherwise. They take turns quickly, as a two-wire signal can't light both.
for turn in range(100):
    for signal in signals:
        signal.show(signal.lamps[turn % len(signal.lamps)][0])
    sleep_ms(10)
caution()

node = Node(config.ADDRESS, config.BAUD, handle)
try:
    while True:
        now = ticks_ms()
        for switch in switches:
            switch.update(now)
        node.poll()
        if ticks_diff(ticks_ms(), signals_set) > config.TIMEOUT_MS:
            caution()
            signals_set = ticks_ms()  # keeps the difference from wrapping round
finally:
    caution()  # if the program is stopped or fails
