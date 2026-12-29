# Trackside Pico

Reads reed switches and lights signals. One Pico can do either job or both, depending on what is listed in its `config.py`, so they can be split between Picos later without changing the program.

The Pi makes the decisions. See [occupancy.md](occupancy.md) for how it follows trains, and where to fit switches and magnets.

## Signals

A stop signal (red/green) is green only while every block it protects is clear. A distant (yellow/green) is green only while every signal it gives warning of is green.

Signals go to red or yellow if:

* a block is occupied or unsure
* a Pico they depend on isn't answering
* their own Pico has just started, or hasn't been told what to show for 3 seconds
* the program on their Pico is stopped or fails

If the Pico loses power the signal goes dark. Treat a dark signal as red.

**Green isn't permission to move yet.** It means that no train was detected, which has the limits listed in [occupancy.md](occupancy.md). Allocating blocks to trains comes later.

## Bench test

One Pico, two reed switches, two stop signals and a distant on a desk, with no track power. One magnet stands in for a train.

    D1   block 1   S1 | A   block 2   S2 | B   block 3        train runs this way ->

S1 protects block 2 and S2 protects block 3. D1 gives warning of S1. Switch A is just inside block 2 and switch B is just inside block 3.

### Wiring

Do this with everything unplugged. Pin numbers are the physical pins.

| Pico | To |
| --- | --- |
| Pin 4 (GP2) | switch A, other side to ground |
| Pin 5 (GP3) | switch B, other side to ground |
| Pin 24 (GP18) | S1 red |
| Pin 25 (GP19) | S1 green |
| Pin 21 (GP16) | S2 red |
| Pin 22 (GP17) | S2 green |
| Pin 26 (GP20) | D1, one wire |
| Pin 27 (GP21) | D1, other wire |
| Pin 2 (GP1) | Pi pin 8 (GPIO14) |
| Pin 1 (GP0) | Pi pin 10 (GPIO15), through a 470 ohm resistor |
| Pin 3 (ground) | Pi pin 6 (ground) |

Pins 8, 23 and 28 are also ground.

**S1 and S2 (red/green, shared ground):** fit a 220 to 470 ohm resistor in each colour's wire, so two per signal. The shared wire goes to ground.

**D1 (yellow/green, two wires):** join it across pins 26 and 27 with one 220 to 470 ohm resistor in either wire. Neither wire goes to ground. The Pico makes one pin high and the other low, and swaps them to change colour. Either way round is safe. If the colours turn out reversed, swap the two wires, or swap 20 and 21 in `config.py`.

Never connect the signals to 5V or 12V.

**Power:** plug the Pico into a USB supply. Don't connect the 5V bus as well.

### Software

1. Copy everything in `trackside` and `shared` to the top folder of the Pico, for example with Thonny. The `.md` files aren't needed.
2. On the Pi, run `sudo dietpi-config` and open Advanced Options, then Serial/UART. The UART device must be on and every console off. Reboot if you changed anything.
3. Run `sudo apt install python3-serial`.

### Test

1. Power the Pico. Every lamp lights for a second, then the signals go to red, red and yellow. The two colours of a signal may blend during the first second. **If D1 is green instead of yellow afterwards, its colours are reversed.** Put that right before going on.
2. Start the Pi program, which places a train in block 1 and says the rest is empty. All three signals go green.

       python3 controller/monitor.py /dev/serial0 --train test=1 --confirm

3. Type `test forward` and press Enter.
4. Pass the magnet over the switches in this order, taking it well away each time:

| Pass | Stands for | D1 | S1 | S2 |
| --- | --- | --- | --- | --- |
| A | front enters block 2 | yellow | red | green |
| A again | rear leaves block 1 | yellow | red | green |
| B | front enters block 3 | yellow | red | red |
| B again | rear leaves block 2 | green | green | red |

To run it again, press Ctrl-C and go back to step 2.

Then try the failures. Go back to step 2 before each one:

* Pass the magnet over A without typing `test forward`. S1 goes red and D1 yellow.
* Unplug the Pico and plug it in again. After the lamp test all signals stay at red or yellow.
* Press Ctrl-C on the Pi. Within about 3 seconds all signals go to red or yellow.

If a signal changes two steps on one pass, the magnet was counted twice. See "Setting the repeat filter" in [occupancy.md](occupancy.md).

## Adding more

Add the pins to `config.py` and describe them in `controller/layout.py`, in the same order. To split the jobs, give each Pico its own `ADDRESS` and list only what is wired to it.
