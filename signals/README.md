# Signals

Shows red and green signals. The Pi decides what each one shows and this Pico only lights the LEDs.

A signal is green only while every block it protects is clear. It is red if:

* a block it protects is occupied or unsure
* the occupancy Pico for one of those blocks isn't answering
* this Pico has just started, or has heard nothing from the Pi for 3 seconds
* the program on this Pico is stopped or fails

**Green isn't permission to move yet.** It means that no train was detected, which has the limits listed in the `occupancy` README. Allocating blocks to trains comes later.

## Bench test

Two reed switches and two signals on a desk, with no track power. One magnet stands in for a train.

    block 1   S1 | A   block 2   S2 | B   block 3        train runs this way ->

Signal S1 protects block 2 and S2 protects block 3. Switch A is just inside block 2 and switch B is just inside block 3.

You need the Pi, two Picos running MicroPython, two reed switches, two red and two green LEDs, four LED resistors (220 ohm to 1k), two 470 ohm resistors and one magnet.

### Wiring

Do this with everything unplugged. Pin numbers are the physical pins.

**Occupancy Pico**

| From | To |
| --- | --- |
| Pin 4 (GP2) | switch A, other side to ground |
| Pin 5 (GP3) | switch B, other side to ground |

**Signals Pico**

| From | To |
| --- | --- |
| Pin 24 (GP18) | S1 red |
| Pin 25 (GP19) | S1 green |
| Pin 21 (GP16) | S2 red |
| Pin 22 (GP17) | S2 green |

For each LED: pin, then resistor, then the long leg. The short leg goes to ground (pin 23). Every LED needs its own resistor.

**Pi to both Picos**

| Pi | Both Picos |
| --- | --- |
| Pin 8 (GPIO14) | pin 2 (GP1) |
| Pin 10 (GPIO15) | pin 1 (GP0), through a 470 ohm resistor at each Pico |
| Pin 6 (ground) | pin 3 (ground) |

On a desk, short jumper wires will do. See the `shared` README for longer runs.

**Power:** plug each Pico into a USB supply. Don't connect the 5V bus as well.

### Software

1. Copy these files to the top folder of each Pico, for example with Thonny:
   * occupancy Pico: everything in `occupancy` and `shared`
   * signals Pico: everything in `signals` and `shared`, plus `src/signal.py`
2. On the Pi, run `sudo dietpi-config` and open Advanced Options, then Serial/UART. The UART device must be on and every console off. Reboot if you changed anything.
3. Run `sudo apt install python3-serial`.

### Test

1. Power the signals Pico. All four LEDs light for a second, then both signals go red.
2. Start the Pi program, which places a train in block 1 and says the rest is empty. Both signals go green.

       python3 controller/monitor.py /dev/serial0 --train test=1 --confirm

3. Type `test forward` and press Enter.
4. Pass the magnet over the switches in this order, taking it well away each time:

| Pass | Stands for | S1 | S2 |
| --- | --- | --- | --- |
| A | front enters block 2 | red | green |
| A again | rear leaves block 1 | red | green |
| B | front enters block 3 | red | red |
| B again | rear leaves block 2 | green | red |

To run it again, press Ctrl-C and go back to step 2.

Then try the failures. Each should give red:

* Pass the magnet over A when no train is due there.
* Unplug the occupancy Pico.
* Press Ctrl-C on the Pi and wait 3 seconds.

If a signal changes two steps on one pass, the switch closed twice. Turn the magnet or change its distance.

## More signals

Add the pins to `SIGNALS` in `config.py` and the blocks to `SIGNALS` in `controller/layout.py`, in the same order. Up to 12 signals fit on one Pico.
