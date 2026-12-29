#!/usr/bin/env python3
# Test tool for the Pi: prints each magnet pass and the repeats that were
# ignored, to help choose REPEAT_MS in the Pico's config.py. Stop monitor.py
# first, as only one program can use the bus. Signals stay at red or yellow.
import argparse
import time

import serial  # sudo apt install python3-serial

from layout import SWITCHES
from monitor import ask, protocol


def main():
    parser = argparse.ArgumentParser(description="Show every pass over the reed switches")
    parser.add_argument("port", help="serial port, e.g. /dev/serial0")
    parser.add_argument("--baud", type=int, default=9600)
    args = parser.parse_args()

    seen = {}       # passes already printed, by switch
    answering = {}  # by Pico
    timeout = protocol.MAX_LENGTH * 10 / args.baud + 0.1
    with serial.Serial(args.port, args.baud, timeout=timeout) as port:
        while True:
            for address, items in SWITCHES.items():
                reply = ask(port, address, ["STAT"])
                ok = reply is not None and len(reply) == len(items) + 2
                if answering.get(address) != ok:
                    answering[address] = ok
                    print("Pico %d: %s" % (address, "ready" if ok else
                          "not answering, or layout.py doesn't match its switches"), flush=True)
                if not ok:
                    continue
                for i, word in enumerate(reply[2:]):
                    passes, closed = word.split(",")
                    last = seen.setdefault((address, i), passes)
                    if passes == last or closed == "1":
                        continue  # nothing new, or the pass isn't over yet
                    details = ask(port, address, ["LAST", str(i)])
                    if not details or details[0] != "LAST" or details[2] != passes:
                        continue  # try again next time round
                    seen[address, i] = passes
                    repeats, longest, before = (int(n) for n in details[3:])
                    print("%s Pico %d switch %d (block %d): pass %s, open %.2f s before it, %s" % (
                        time.strftime("%H:%M:%S"), address, i + 1, items[i][0], passes, before / 1000,
                        "ignored %d, longest gap %.2f s" % (repeats, longest / 1000)
                        if repeats else "no repeats"), flush=True)
            time.sleep(0.05)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
