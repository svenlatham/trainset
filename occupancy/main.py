# Occupancy Pico: watches the block boundaries and reports crossings
from binascii import hexlify
from os import urandom
from time import ticks_ms
from machine import Pin
from boundary import Boundary
from node import Node
import config

led = Pin("LED", Pin.OUT)

# Changes at every start, so the controller can tell that counts were reset
boot = hexlify(urandom(2)).decode()

boundaries = [
    Boundary(Pin(a, Pin.IN, Pin.PULL_UP), Pin(b, Pin.IN, Pin.PULL_UP))
    for a, b in config.BOUNDARIES
]


def handle(words):
    if words != ["STAT"]:
        return ["ERR"]
    led.toggle()  # flickers while the controller is talking to us
    return ["STAT", boot] + [
        "%d,%d,%d" % (b.net, b.busy(), b.faults) for b in boundaries
    ]


node = Node(config.ADDRESS, config.BAUD, handle)

while True:
    now = ticks_ms()
    for boundary in boundaries:
        boundary.update(now)
    node.poll()
