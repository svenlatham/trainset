# Settings for this Pico. Each Pico on the bus needs its own address (1-99).
# One Pico can have switches, signals or both. Leave a list empty if not used.
ADDRESS = 1
BAUD = 9600

# Free pins are GP2-22 and GP26-28.

# The GPIO pin of each reed switch. The controller's layout.py describes them
# in this same order.
SWITCHES = [2, 3]

# The (colour, GPIO pin) of each lamp in each signal, with the most cautious
# colour first. The controller's layout.py describes them in this same order.
SIGNALS = [
    [("R", 18), ("G", 19)],
    [("R", 16), ("G", 17)],
    [("Y", 20), ("G", 21)],  # distant
]

# True if the wire shared by the lamps of a signal is the positive one. It then
# goes to 3V3 instead of ground.
SHARED_POSITIVE = False

# Signals go to their most cautious colour if the controller hasn't set them for
# this long. It must be longer than the controller takes to go round every Pico,
# including any not answering.
TIMEOUT_MS = 3000
