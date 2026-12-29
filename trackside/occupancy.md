# Occupancy

Detects magnets passing reed switches. The Pi uses this to follow each train as a list of the blocks it covers, from rear to front. A stopped train stays detected however it is powered, and blocks can be shorter than a train.

## Switches

* Put one just inside each block, at every end where a train can enter. A one-way block needs one, at its start. A two-way block needs one at each end.
* When the front magnet passes a switch, the train has entered that block. When the rear magnet passes it, the block before is clear.
* Wire each one between a GPIO and ground. No resistors needed.
* 24 switches fit on one Pico, or fewer if it also has signals.
* A switch can lie beside the track, outside the rail. Every train's magnets must then be at the same height and side, close enough to close it each time.
* **Keep its bare leads off the rail**, with heat-shrink or sleeving. The rail carries up to 12V, which would destroy the Pico's input.
* Check that a locomotive with no magnets fitted doesn't close it. Some motors may have magnets strong enough to.

### Setting the repeat filter

A magnet can close a switch two or three times as it passes, more so when the switch is beside the track. The Pico treats a closure within `REPEAT_MS` (in `config.py`, 0.5 seconds to start with) of the last opening as the same magnet.

1. On the Pi, stop `monitor.py` and run `python3 controller/switchtest.py /dev/serial0`.
2. Run your slowest train over the switch several times, at its slowest speed. Note the longest gap ignored. If one magnet ever shows as two passes, the "open before it" time of the second is the gap.
3. Run your shortest train at its fastest. Note the "open before it" time of its rear magnet. If the rear magnet doesn't show as its own pass, the setting is already too long for that train.
4. Set `REPEAT_MS` between the two, nearer the second. If they overlap, turn or move the magnets to shorten the gap, fit them further apart, or limit the train's speed.

**The filter can't cover a train that stops or crawls over a switch** in a spot where the switch is open between two closures. It counts twice when the train moves on. Avoid stopping places where an end of the train is over a switch.

## Magnets

* Exactly two per train: one at each end. A locomotive running on its own needs both too.
* A train must be longer than the gap between two switches either side of a block joint.
* After splitting or joining trains, tell the Pi where each one now is.

## Setting up

1. Set the address and pins in `config.py`.
2. Copy the files in this folder and in `shared` to the Pico, all in its top folder.
3. On the Pi, describe the switches in `controller/layout.py` and run `python3 controller/monitor.py /dev/serial0`.
4. Every block starts as "unsure". Stop the monitor and run it again, saying where each train is and confirming that all other blocks are empty. For example, with one train whose rear is in block 1 and front in block 2:

       python3 controller/monitor.py /dev/serial0 --train goods=1,2 --confirm

   Use `--remove goods` when it is taken off the track.
5. A switch can't tell which way a train is going, so type it before the train moves:

       goods forward
       goods reverse
       goods stop

   Only type a command while the train is standing still. Later, train control will do this.

The Pi saves the train positions. After the Picos lose power, check that no train has moved and use `--confirm` again.

## When something fails

**Unsure** must be treated as occupied. It means a Pico isn't answering or has restarted, a magnet passed that fits no moving train, or a train turned back while a magnet was on a switch. Apart from a Pico that comes back without restarting, it stays until a person clears it with `--train` or `--confirm`.

* **Rear magnet missed:** the block behind stays occupied until a person checks.
* **Front magnet missed:** the block entered is not shown as occupied. The next switch usually exposes it.
* **Front magnet counted twice:** at the start of a one-way block, the second count looks like the rear of the train, so the block behind shows as clear with the train still in it. The next switch usually exposes it. Between two-way blocks the pair of switches catches this.
* **Train reverses after a missed front magnet:** a block under it can show as clear.

The last three can't be ruled out with single switches. Train control must therefore not let another train into a block just because it shows as clear.
