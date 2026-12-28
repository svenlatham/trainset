from time import sleep
from trainmanager import *
from machine import Pin

# Blink to show me you're alive
led = Pin("LED", Pin.OUT)
for i in range(3):
    sleep(0.1)
    led.on()
    sleep(0.1)
    led.off()

tm = TrainManager(20,21,22)
tm2 = TrainManager(26,27,28)
