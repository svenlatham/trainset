# Decides what each signal shows


def aspect(protects, states):
    # Green only if every block the signal protects is known to be clear
    if protects and all(states.get(block) == "clear" for block in protects):
        return "G"
    return "R"


def aspects(signals, states):
    # signals is one Pico's list from layout.py
    return [aspect(protects, states) for protects in signals]
