# Decides what each signal shows


def colours(signals, states, silent):
    # signals is SIGNALS from layout.py, states is from Blocks.states() and
    # silent holds the names of signals whose Pico isn't answering.
    # Returns {signal name: colour}
    listed = {name: (lamps, needs) for items in signals.values() for name, lamps, needs in items}

    def clear(name):
        needs = listed[name][1]
        return bool(needs) and all(
            need not in silent and clear(need) if need in listed
            else states.get(need) == "clear" for need in needs)

    # The first colour is the most cautious and the last is clear
    return {name: lamps[-1] if clear(name) else lamps[0] for name, (lamps, _) in listed.items()}
