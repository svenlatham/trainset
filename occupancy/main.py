# Occupancy Pico: watches the reed switches and reports passing magnets
from binascii import hexlify
from os import urandom
from time import ticks_ms
from machine import Pin
from switch import Switch
from node import Node
import config

led = Pin("LED", Pin.OUT)

# Changes at every start, so the controller can tell that counts were reset
boot = hexlify(urandom(2)).decode()

switches = [Switch(Pin(pin, Pin.IN, Pin.PULL_UP)) for pin in config.SWITCHES]


def handle(words):
    if words != ["STAT"]:
        return ["ERR"]
    led.toggle()  # flickers while the controller is talking to us
    return ["STAT", boot] + ["%d,%d" % (s.passes, s.closed) for s in switches]


node = Node(config.ADDRESS, config.BAUD, handle)

while True:
    now = ticks_ms()
    for switch in switches:
        switch.update(now)
    node.poll()
