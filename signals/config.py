# Settings for this Pico. Each Pico on the bus needs its own address (1-99).
ADDRESS = 2
BAUD = 9600

# The (red, green) GPIO pins of each signal. The controller's layout.py
# describes them in this same order.
SIGNALS = [(18, 19), (16, 17)]

# Go to red if the controller hasn't been heard for this long. It must be longer
# than the controller takes to go round every Pico, including any not answering.
TIMEOUT_MS = 3000
