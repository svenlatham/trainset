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

# The signals on each Pico, in the same order as SIGNALS in its config.py.
# {Pico address: [(name, its colours, what must be clear for green), ...]}
#
# A stop signal lists the blocks it protects:      ("S1", "RG", [2])
# A distant lists the signals it gives warning of: ("D1", "YG", ["S1"])
SIGNALS = {
    1: [("S1", "RG", [2]), ("S2", "RG", [3]), ("D1", "YG", ["S1"])],
}
