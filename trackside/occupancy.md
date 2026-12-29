# Occupancy

Detects magnets passing reed switches. The Pi uses this to follow each train as a list of the blocks it covers, from rear to front. A stopped train stays detected however it is powered, and blocks can be shorter than a train.

## Switches

* Put one just inside each block, at every end where a train can enter. A one-way block needs one, at its start. A two-way block needs one at each end.
* When the front magnet passes a switch, the train has entered that block. When the rear magnet passes it, the block before is clear.
* Wire each one between a GPIO and ground. No resistors needed.
* 24 switches fit on one Pico, or fewer if it also has signals.
* **Each magnet must close the switch only once as it passes.** With some magnet positions a reed switch closes two or three times. Move a train past slowly by hand and check that the Pico counts one pass per magnet. If not, turn the magnet or change its distance.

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
