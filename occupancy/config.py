# Settings for this Pico. Each Pico on the bus needs its own address (1-99).
ADDRESS = 1
BAUD = 9600

# The GPIO pin of each reed switch. The controller's layout.py describes them
# in this same order.
# Free pins are GP2-22 and GP26-28, so 24 switches fit on one Pico.
SWITCHES = [2, 3]
