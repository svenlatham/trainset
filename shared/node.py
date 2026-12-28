# A Pico's end of the wired bus. Never blocks: call poll() from the main loop.
from machine import Pin, UART
import protocol

TX_PIN = 0
RX_PIN = 1


class Node:
    def __init__(self, address, baud, handler):
        # handler(words) gets the words of a request and returns those to reply
        self.address = address
        self.handler = handler
        self.uart = UART(0, baudrate=baud, tx=Pin(TX_PIN), rx=Pin(RX_PIN), rxbuf=256, txbuf=256)
        self.buffer = b""
        self._release()

    def _release(self):
        # All Picos share the reply wire, so let go of it unless replying.
        # The pull-ups keep it at its idle level.
        Pin(TX_PIN, Pin.IN, Pin.PULL_UP)
        self.sending = False

    def _send(self, message):
        Pin(TX_PIN, Pin.ALT, alt=Pin.ALT_UART)
        self.sending = True
        self.uart.write(message)

    def poll(self):
        if self.sending:
            if self.uart.txdone():
                self._release()
            return
        if not self.uart.any():
            return
        self.buffer += self.uart.read()
        while b"\n" in self.buffer:
            line, self.buffer = self.buffer.split(b"\n", 1)
            message = protocol.decode(protocol.REQUEST, line)
            if message and message[0] == self.address:
                # Anything queued behind this is stale: answer only once
                self.buffer = b""
                reply = self.handler(message[1])
                self._send(protocol.encode(protocol.REPLY, self.address, reply))
        if len(self.buffer) > protocol.MAX_LENGTH:
            self.buffer = b""
