# Where each reed switch is.
# {Pico address: [(block it is in, [blocks next to that end of it]), ...]}
# in the same order as SWITCHES in that Pico's config.py.
#
# One-way from 1 to 2: one switch, just inside block 2:  (2, [1])
# Both ways between 1 and 2: one switch in each:         (2, [1]) and (1, [2])
# Blocks 3 and 4 both join the same end of 5:            (5, [3, 4])
SWITCHES = {
    1: [(2, [1]), (3, [2])],
}

# What each signal protects.
# {Pico address: [[blocks that must be clear for green], ...]}
# in the same order as SIGNALS in that Pico's config.py. A Pico is either for
# switches or for signals, so its address can't be in both lists.
SIGNALS = {
    2: [[2], [3]],
}
