# Signals Pico: shows what the controller tells it, and red if in any doubt
from time import sleep_ms, ticks_ms, ticks_diff
from machine import Pin
from signal import RedGreenSignal
from node import Node
import config

led = Pin("LED", Pin.OUT)

signals = [RedGreenSignal("S%d" % (i + 1), red, green)
           for i, (red, green) in enumerate(config.SIGNALS)]
heard = ticks_ms()


def show(aspects):
    for signal, aspect in zip(signals, aspects):
        if aspect == "G":
            signal.setGreen()
        elif signal.getState() != signal.RED:
            signal.setRed()


def all_red():
    show("R" * len(signals))


def handle(words):
    global heard
    aspects = words[1:]
    if words[:1] != ["SHOW"] or len(aspects) != len(signals) or not set(aspects) <= {"R", "G"}:
        return ["ERR"]  # doesn't count as heard, so the signals will go to red
    heard = ticks_ms()
    led.toggle()  # flickers while the controller is talking to us
    show(aspects)
    return words


# Lamp test: every LED on for a second, then red until told otherwise
RedGreenSignal.testAll(signals)
sleep_ms(1000)
all_red()

node = Node(config.ADDRESS, config.BAUD, handle)
try:
    while True:
        node.poll()
        if ticks_diff(ticks_ms(), heard) > config.TIMEOUT_MS:
            all_red()
            heard = ticks_ms()  # keeps the difference from wrapping round
finally:
    all_red()  # if the program is stopped or fails
