#!/usr/bin/env python3
# Test tool for the Pi: polls the Picos, sets the signals and prints
# what changes.
# While it runs, type which way each train is about to move, for example:
#   goods forward
#   goods reverse
#   goods stop
import argparse
import json
import os
import select
import sys
import time

import serial  # sudo apt install python3-serial

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
import protocol
from blocks import Blocks
from layout import SIGNALS, SWITCHES
from signals import colours

DIRECTIONS = {"forward": "front", "reverse": "rear", "stop": None}
STATE_FILE = os.path.join(HERE, "state.json")
COLOURS = {"R": "red", "Y": "yellow", "G": "green"}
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
    blocks.end_round()


def set_signals(port, states, silent):
    # Sets every signal, and puts those whose Pico doesn't answer into silent.
    # Returns what each one is showing, by name.
    chosen = colours(SIGNALS, states, silent)
    shown = {}
    for address, signals in SIGNALS.items():
        names = [name for name, _, _ in signals]
        words = ["SHOW"] + [chosen[name] for name in names]
        if ask(port, address, words) == words:
            silent.difference_update(names)
            shown.update({"Signal " + name: COLOURS[chosen[name]] for name in names})
        else:
            silent.update(names)
            shown.update({"Signal " + name: "not answering" for name in names})
    return shown


def train_blocks(text):
    name, blocks = text.split("=")
    return name, [int(block) for block in blocks.split(",")]


def typed_line():
    # Returns a line if one has been typed, without waiting for it
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.readline()
    return None


def drive(blocks, line):
    try:
        name, direction = line.split()
        blocks.drive(name, DIRECTIONS[direction])
        print("Train %s: %s" % (name, direction), flush=True)
    except (KeyError, ValueError):
        print("Type a train's name, then forward, reverse or stop", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Show which blocks are occupied and set the signals")
    parser.add_argument("port", help="serial port, e.g. /dev/serial0")
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--confirm", action="store_true",
                        help="the trains are where shown and all other blocks are empty")
    parser.add_argument("--train", type=train_blocks, action="append", default=[],
                        metavar="NAME=BLOCKS",
                        help="say where a train is, rear to front, e.g. --train goods=3,4,5")
    parser.add_argument("--remove", action="append", default=[], metavar="NAME",
                        help="forget a train that has been taken off the track")
    args = parser.parse_args()

    blocks = Blocks(SWITCHES, load())
    # The timeout has to cover the longest message
    timeout = protocol.MAX_LENGTH * 10 / args.baud + 0.1
    with serial.Serial(args.port, args.baud, timeout=timeout) as port:
        # Poll first, as a restarted Pico makes its blocks unsure
        poll(port, blocks)
        if args.confirm:
            blocks.confirm()
        try:
            for name in args.remove:
                blocks.remove(name)
            for name, where in args.train:
                blocks.place(name, where)
        except KeyError as error:
            sys.exit("No train called %s" % error)
        except ValueError as error:
            sys.exit(str(error))

        shown = {}
        silent = set()
        saved = None
        typed = None
        listening = True
        while True:
            data = json.dumps(blocks.to_save())
            if data != saved:
                save(blocks.to_save())
                saved = data
            states = blocks.states()
            now = {"Block %d" % block: state for block, state in states.items()}
            for name, train in blocks.trains.items():
                now["Train " + name] = "blocks " + ", ".join(
                    str(b) for b in sorted(blocks.blocks_of(train)))
            now.update(set_signals(port, states, silent))
            for thing, state in now.items():
                if shown.get(thing) != state:
                    print(time.strftime("%H:%M:%S"), thing + ":", state, flush=True)
            shown = now
            time.sleep(0.05)
            if listening and typed is None:
                typed = typed_line()
                listening = typed != ""
            poll(port, blocks)
            # Passes that came before a command must be dealt with first
            if typed and blocks.settled():
                if typed.strip():
                    drive(blocks, typed)
                typed = None


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
