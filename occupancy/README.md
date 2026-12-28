# Occupancy

Detects magnets crossing each block boundary. The Pi uses the crossings to follow each train as a list of the blocks it covers, from one end to the other. A stopped train stays detected however it is powered, and blocks can be shorter than a train.

## Switches

* Two reed switches per boundary, called a and b, each wired between a GPIO and ground. No resistors needed.
* Place them along the track, close enough that **one magnet closes both at once** as it passes. Check with a multimeter. A few millimetres apart is a starting point.
* 12 boundaries fit on one Pico, so 20 need two Picos.

## Magnets

* Exactly two per train: one at each end. The first adds a block to the train's list as it enters, and the last removes a block as it leaves. Everything between them is occupied.
* A locomotive running on its own needs both magnets too.
* After splitting or joining trains, tell the Pi where each one now is.

## Setting up

1. Set the address and pins in `config.py`.
2. Copy the files in this folder and in `shared` to the Pico, all in its top folder.
3. On the Pi, describe the blocks in `controller/layout.py` and run `python3 controller/monitor.py /dev/serial0`.
4. Every block starts as "unsure". Stop the monitor and run it again, saying where each train is and confirming that all other blocks are empty. For example, with one train across blocks 3, 4 and 5:

       python3 controller/monitor.py /dev/serial0 --train goods=3,4,5 --confirm

   List the blocks in order along the train. Use `--remove goods` when it is taken off the track.

The Pi saves the train positions. After the Picos lose power, check that no train has moved and use `--confirm` again.

## When something fails

The aim is always to fail safe: a block is released only by a counted crossing or by a person.

* **Unsure** must be treated as occupied. It means a Pico isn't answering or has restarted, only one of a pair of switches closed, or a crossing fits no train. Apart from a Pico that comes back without restarting, it stays until a person clears it with `--train` or `--confirm`.
* **Rear magnet missed:** the blocks behind stay occupied until a person checks.
* **Front magnet missed:** the block entered is not shown as occupied, and usually the next crossing exposes it. If the train reverses first, the mistake can go unnoticed and a block under the train can show as clear. "Clear" here only means that nothing was detected, so train control must also allocate blocks to a train and keep them until it has passed.
