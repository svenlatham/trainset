# Settings for this Pico. Each Pico on the bus needs its own address (1-99).
# One Pico can have switches, signals or both. Leave a list empty if not used.
ADDRESS = 1
BAUD = 9600

# Free pins are GP2-22 and GP26-28.

# The GPIO pin of each reed switch. The controller's layout.py describes them
# in this same order.
SWITCHES = [2, 3]

# A switch that closes again within this time of opening is the same magnet.
# Too short, and one magnet can count twice, which can show a block as clear with
# a train in it. Too long, and the rear magnet of a short, fast train is ignored,
# which leaves blocks occupied or unsure. occupancy.md says how to set it.
REPEAT_MS = 500

# The (colour, GPIO pin) of each lamp in each signal, with the most cautious
# colour first. The controller's layout.py describes them in this same order.
SIGNALS = [
    [("R", 18), ("G", 19)],
    [("R", 16), ("G", 17)],
    [("Y", 20), ("G", 21)],  # distant, two wires: swap 20 and 21 if its colours are reversed
]

# Signals go to their most cautious colour if the controller hasn't set them for
# this long. It must be longer than the controller takes to go round every Pico,
# including any not answering.
TIMEOUT_MS = 3000
