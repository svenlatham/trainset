# Wired bus

Plain serial (UART), 3.3V, 9600 baud, 8N1. The controller Pi asks one Pico at a time and only that Pico replies.

## Wiring

| Wire | Pi | Each Pico |
| --- | --- | --- |
| Requests | GPIO14 (pin 8) | GP1 (pin 2) |
| Replies | GPIO15 (pin 10) | GP0 (pin 1), through a 470 ohm resistor |
| Ground | pin 6 | GND |

* In the CAT-5E, twist each signal with its own ground: one pair for requests + ground, another for replies + ground. Don't put the two signals in the same pair, as they would interfere with each other.
* The resistor limits the current if two Picos ever reply at once. 1k works for a few Picos, but 470 ohms gives a cleaner signal when there are many.
* Never connect 5V to a Pi or Pico GPIO. The 5V bus goes to each Pico's VSYS (pin 39).
* Don't plug in USB while the 5V bus is powering a Pico, unless there is a diode between the bus and VSYS.
* On the Pi, turn on the serial port and turn off the login console that uses it.

## Messages

One line of text each, so they can be read on a serial terminal:

    >01 STAT*0DF1                        request to Pico 1
    <01 STAT 5a1f 0,0 2,1*AB7D           its reply

* `>` is a request and `<` is a reply, followed by the two-digit address and the words of the message.
* After `*` is a checksum: the last four hex digits of the CRC-32 of everything before the `*`. Damaged messages are ignored and the controller asks again.
* A Pico that doesn't know a request replies `ERR`.

### STAT, from a Pico with reed switches

`STAT <boot> <passes>,<closed> ...` with one group per reed switch.

* `boot` changes each time the Pico starts, which shows that its counts went back to zero.
* `passes` is how many magnets have passed. It is a running total, so a lost message loses nothing. After 999 it goes back to 0.
* `closed` is 1 from when a magnet closes the switch until the switch has stayed open for `REPEAT_MS`.

### LAST, to a Pico with reed switches

`LAST 0` asks about the latest pass over the first switch in its list. The reply is `LAST 0 <passes> <repeats> <longest gap> <gap before>`: the running total, how many extra closures were ignored, the longest gap before one of those, and how long the switch was open before the pass. Times are in milliseconds. Only `switchtest.py` uses it.

### SHOW, to a Pico with signals

`SHOW R G Y` with one colour per signal: `R` red, `Y` yellow, `G` green. The reply repeats it. The controller sends this every time round, not only when something changes, because the signals go to red or yellow if it stops.

## Files

`protocol.py` is used by the Pi and the Picos. `node.py` is the Pico's end of the bus, for any type of Pico.
