import machine
from time import sleep

class TrainManager:
    def __init__(self, _a, _b, _c):
        self.a = machine.Pin(_a, machine.Pin.OUT)
        self.b = machine.Pin(_b, machine.Pin.OUT)
        self.pwm = machine.PWM(machine.Pin(_c))
        self.pwm.freq(500)
        self.pwm.duty_u16(0)
        self.a.off()
        self.b.off()
        self.speed = 0
        self.accel = 10
    
    def forward(self, _speed=100):
        self.a.on()
        self.b.off()
        while self.speed < _speed:
            self.speed += self.accel
            self.pwm.duty_u16(self.speed * 655)
            sleep(0.1)
        self.speed = _speed
        self.pwm.duty_u16(self.speed * 655)
            
        
    def reverse(self, _speed=100):
        self.a.off()
        self.b.on()
        while self.speed < _speed:
            self.speed += self.accel
            self.pwm.duty_u16(self.speed * 655)
            sleep(0.1)
        self.speed = _speed
        self.pwm.duty_u16(self.speed * 655)
        
    def stop(self):
        print("Stopping")
        while self.speed > 0:
            self.speed -= self.accel
            self.pwm.duty_u16(self.speed * 655)
            sleep(0.1)
        self.speed = 0
        self.pwm.duty_u16(0)
        self.a.off()
        self.b.off()
        print("Stopped")
        

        