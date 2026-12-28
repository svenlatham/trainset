# Occupancy

Counts magnets crossing each block boundary, so a stopped train stays detected however it is powered.

## Switches

* Two reed switches per boundary, called a and b, each wired between a GPIO and ground. No resistors needed.
* Place them along the track, close enough that **one magnet closes both at once** as it passes. Check with a multimeter. A few millimetres apart is a starting point.
* 12 boundaries fit on one Pico, so 20 need two Picos.

## Magnets

* One at each end of the train. A block then clears only when the whole train has left.
* Every block must be longer than the distance between a train's magnets. Otherwise a block under the middle of a train would show as clear.
* A wagon without a magnet that comes loose is not detected.

## Setting up

1. Set the address and pins in `config.py`.
2. Copy the files in this folder and in `shared` to the Pico, all in its top folder.
3. On the Pi, describe the blocks in `controller/layout.py` and run `python3 controller/monitor.py /dev/serial0`.
4. Every block starts as "unsure". With all blocks empty, stop the monitor and run it again with `--confirm`. Correct blocks that hold a train with, for example, `--set 3=2` (two magnets in block 3).

The Pi saves the counts. After the Picos lose power, check that no train has moved and use `--confirm` again.

"unsure" must be treated as occupied. It means a Pico isn't answering or has restarted, a pass wasn't understood, or the count went wrong.
