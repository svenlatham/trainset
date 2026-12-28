#!/usr/bin/env python3
# Test tool for the Pi: polls the occupancy Picos and prints block changes.
import argparse
import json
import os
import sys
import time

import serial  # sudo apt install python3-serial

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
import protocol
from blocks import Blocks
from layout import BOUNDARIES

STATE_FILE = os.path.join(HERE, "state.json")
TRIES = 3


def load():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def save(data):
    # Write then rename, so losing power can't leave half a file
    with open(STATE_FILE + ".new", "w") as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(STATE_FILE + ".new", STATE_FILE)


def ask(port, address, words):
    # Returns the words of the reply, or None if the Pico didn't answer
    for _ in range(TRIES):
        port.reset_input_buffer()
        port.write(protocol.encode(protocol.REQUEST, address, words))
        reply = protocol.decode(protocol.REPLY, port.read_until(b"\n", protocol.MAX_LENGTH))
        if reply and reply[0] == address:
            return reply[1]
    return None


def poll(port, blocks):
    for address in blocks.layout:
        reply = ask(port, address, ["STAT"])
        if reply is None:
            blocks.lost(address)
            continue
        try:
            blocks.update(address, reply)
        except ValueError as error:
            print(error)
            blocks.lost(address)


def block_count(text):
    block, magnets = text.split("=")
    return int(block), int(magnets)


def main():
    parser = argparse.ArgumentParser(description="Show which blocks are occupied")
    parser.add_argument("port", help="serial port, e.g. /dev/serial0")
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--confirm", action="store_true",
                        help="the saved positions are right: clear every 'unsure'")
    parser.add_argument("--set", type=block_count, action="append", default=[],
                        metavar="BLOCK=MAGNETS", help="correct one block, e.g. --set 3=2")
    args = parser.parse_args()

    blocks = Blocks(BOUNDARIES, load())
    # The timeout has to cover the longest message
    timeout = protocol.MAX_LENGTH * 10 / args.baud + 0.1
    with serial.Serial(args.port, args.baud, timeout=timeout) as port:
        # Poll first, as a restarted Pico makes its blocks unsure
        poll(port, blocks)
        if args.confirm:
            blocks.confirm()
        for block, magnets in args.set:
            blocks.set(block, magnets)

        shown = {}
        saved = None
        while True:
            data = json.dumps(blocks.to_save())
            if data != saved:
                save(blocks.to_save())
                saved = data
            for block, state in blocks.states().items():
                line = "Block %d: %s (%d magnets)" % (block, state, blocks.counts[block])
                if shown.get(block) != line:
                    print(time.strftime("%H:%M:%S"), line, flush=True)
                    shown[block] = line
            time.sleep(0.05)
            poll(port, blocks)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
