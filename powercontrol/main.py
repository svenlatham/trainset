from time import sleep
from trainmanager import *
from machine import Pin, Timer

# Blink to show me you're alive
led = Pin("LED", Pin.OUT)
for i in range(3):
    sleep(0.1)
    led.on()
    sleep(0.1)
    led.off()

tm = TrainManager(20,21,22)
tm2 = TrainManager(26,27,28)

# Ramp both trains in the background, one step every 100ms
def update_trains(_timer):
    tm.update()
    tm2.update()

ticker = Timer(period=100, mode=Timer.PERIODIC, callback=update_trains)
