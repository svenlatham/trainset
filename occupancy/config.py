# Settings for this Pico. Each Pico on the bus needs its own address (1-99).
ADDRESS = 1
BAUD = 9600

# One entry per boundary: the GPIO pins of its two reed switches, (a, b).
# The controller knows them as boundary 1, 2, 3... in this order.
# Free pins are GP2-22 and GP26-28, so 12 boundaries fit on one Pico.
BOUNDARIES = [
    (2, 3),
    (4, 5),
]
