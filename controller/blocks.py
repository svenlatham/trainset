# Works out which blocks are occupied, by following each train.
#
# A train has a magnet at each end. It is held as the path it covers, from rear
# to front, so a short block under the middle of it is occupied even though
# neither magnet is there. A switch can't tell which magnet passed or which way.
# That comes from the direction the train was told to move: the leading magnet
# can only make the path longer, and the trailing one can only make it shorter.
#
# "unsure" must be treated as occupied. "clear" means that no train was detected,
# not that a train may enter: allocating blocks to trains is a separate job.
#
# A magnet's place is ("in", block), or ("out", switch) once it has passed a
# switch on its way out of a block and hasn't reached the next switch.
import json

WRAP = 1000  # must match switch.py on the Picos


class Train:
    def __init__(self, path, via, leading=None, last=None):
        self.path = path        # places from rear to front
        self.via = via          # the switches between them, one fewer
        self.leading = leading  # "front", "rear", or None when stopped
        self.last = last        # the last value of leading that wasn't None


def _load_place(place):
    kind, value = place
    return (kind, tuple(value) if kind == "out" else value)


class Blocks:
    def __init__(self, layout, saved=None):
        self.layout = layout
        # A switch is known by (Pico address, position in that Pico's list)
        self.switches = {(address, i): (block, tuple(beyond))
                         for address, items in layout.items()
                         for i, (block, beyond) in enumerate(items)}
        self.names = {name for block, beyond in self.switches.values() for name in (block,) + beyond}
        self.closed = {address: [] for address in layout}
        self.offline = set(layout)
        # Everything is unsure until told otherwise
        self.unsure = set(self.names)
        self.trains = {}
        self.seen = {}     # the last [boot, [passes, ...]] from each Pico
        self.waiting = []  # passes not yet matched to a train: [switch, rounds waited]
        if saved and saved.get("layout") == self._layout_text():
            self.unsure = set(saved["unsure"])
            self.seen = {int(address): seen for address, seen in saved["seen"].items()}
            self.waiting = [[tuple(switch), rounds] for switch, rounds in saved["waiting"]]
            for name, (path, via, leading, last) in saved["trains"].items():
                self.trains[name] = Train([_load_place(p) for p in path],
                                          [tuple(v) for v in via], leading, last)

    def _layout_text(self):
        return json.dumps(self.layout, sort_keys=True)

    def to_save(self):
        return {
            "layout": self._layout_text(),
            "unsure": sorted(self.unsure),
            "seen": self.seen,
            "waiting": self.waiting,
            "trains": {name: [t.path, t.via, t.leading, t.last] for name, t in self.trains.items()},
        }

    # The track

    def _facing(self, block, other):
        # The switches inside block, at the end next to other
        return [s for s, (inside, beyond) in self.switches.items()
                if inside == block and other in beyond]

    def _meet(self, switch):
        # The blocks whose ends all meet just outside this switch: two on plain
        # track, more at a junction
        inside, beyond = self.switches[switch]
        blocks = {inside, *beyond}
        for block in beyond:
            for facing in self._facing(block, inside):
                blocks.update(self.switches[facing][1])
        return blocks

    def _next(self, place):
        # {switch: place after it} for the switches a magnet could reach next
        kind, value = place
        found = {}
        if kind == "in":
            for switch, (inside, beyond) in self.switches.items():
                if inside == value:
                    found[switch] = ("out", switch)
                elif value in beyond and not self._facing(value, inside):
                    # Nothing marks the way out, so it may have left already
                    found.update(self._from_joint(switch))
        else:
            found = self._from_joint(value)
            for block in self._meet(value):
                if not any(place == ("in", block) for place in found.values()):
                    # Nothing marks the way in, so it may be there already
                    for switch, after in self._next(("in", block)).items():
                        found.setdefault(switch, after)
        return found

    def _from_joint(self, switch):
        # The same, for a magnet where the blocks outside this switch meet
        blocks = self._meet(switch)
        return {s: ("in", inside) for s, (inside, beyond) in self.switches.items()
                if inside in blocks and set(beyond) <= blocks}

    def _covers(self, place):
        kind, value = place
        return {value} if kind == "in" else self._meet(value)

    def blocks_of(self, train):
        return set().union(*(self._covers(place) for place in train.path))

    # Reports from the Picos

    def update(self, address, words):
        # words is the reply to STAT, e.g. ["STAT", "5a1f", "0,0", "2,1"]
        count = len(self.layout[address])
        if words[:1] != ["STAT"] or len(words) != count + 2:
            raise ValueError("Pico %d should report %d switches, but sent: %s"
                             % (address, count, " ".join(words)))
        boot = words[1]
        items = [[int(n) for n in word.split(",")] for word in words[2:]]
        last_boot, last = self.seen.get(address, (None, []))
        for i, (passes, _) in enumerate(items):
            if boot != last_boot:
                # Magnets may have passed without being counted
                self._doubt((address, i))
            else:
                for _ in range((passes - last[i]) % WRAP):
                    self.waiting.append([(address, i), 0])
        self.seen[address] = [boot, [passes for passes, _ in items]]
        self.closed[address] = [(address, i) for i, item in enumerate(items) if item[1]]
        self.offline.discard(address)

    def lost(self, address):
        self.offline.add(address)

    def end_round(self):
        # Call once every Pico has been asked. Passes can be reported out of
        # order, so match whichever fit a train, in the likeliest order.
        while True:
            fits = [fit for fit in (self._fit(p) for p in self.waiting) if fit]
            if not fits:
                break
            _, waiting, train, place = min(fits, key=lambda fit: fit[0])
            self.waiting.remove(waiting)
            self._move(train, waiting[0], place)
        if self.offline:
            return  # the pass before this one may be on a silent Pico
        for waiting in self.waiting:
            if waiting[1]:
                self._doubt(waiting[0])
            waiting[1] += 1
        self.waiting = [w for w in self.waiting if w[1] < 2]

    def _fit(self, waiting):
        # Finds the one moving train this could be. Returns None, or
        # (rank, waiting, train, the leading magnet's new place). The place is
        # None if it was the trailing magnet.
        switch = waiting[0]
        found = []
        for train in self.trains.values():
            if not train.leading:
                continue
            front = train.leading == "front"
            if train.via and train.via[0 if front else -1] == switch:
                if len(train.path) == 2 and train.path[-1 if front else 0][0] == "out":
                    # The whole train can't fit between two blocks' switches, so
                    # the leading magnet has passed one we haven't heard about
                    continue
                found.append((0, waiting, train, None))
                continue
            if train.via and train.via[-1 if front else 0] == switch:
                continue  # the leading magnet has already passed it
            place = self._next(train.path[-1 if front else 0]).get(switch)
            if place:
                shared = any(self._covers(place) & self.blocks_of(other)
                             for other in self.trains.values() if other is not train)
                found.append((2 if shared else 1, waiting, train, place))
        return found[0] if len(found) == 1 else None

    def _move(self, train, switch, place):
        front = train.leading == "front"
        if place:
            train.path.insert(len(train.path) if front else 0, place)
            train.via.insert(len(train.via) if front else 0, switch)
            return
        train.path.pop(0 if front else -1)
        train.via.pop(0 if front else -1)

    def _doubt(self, switch):
        # Something happened here that we can't explain. Any train nearby may
        # not be where we think it is.
        near = self._covers(("out", switch))
        self.unsure |= near
        for train in self.trains.values():
            blocks = self.blocks_of(train)
            if near & blocks:
                self.unsure |= blocks

    # Commands

    def settled(self):
        # True when every pass so far has been dealt with
        return not self.offline and not self.waiting

    def drive(self, name, leading):
        # Say which end is about to lead ("front" or "rear"), or None once the
        # train has stopped. Only call this when the train is at rest and
        # settled() is true, or a pass could be given the wrong direction.
        train = self.trains[name]
        if leading and leading != train.last:
            # Turning back on top of a switch: it won't close again, so there is
            # no telling which side the magnet ended up. The same goes for a
            # train that was put there.
            for switches in self.closed.values():
                for switch in switches:
                    if self._covers(("out", switch)) & self.blocks_of(train):
                        self._doubt(switch)
        train.leading = leading
        train.last = leading or train.last

    def place(self, name, blocks):
        # blocks must be in order from rear to front. The train starts stopped.
        if not blocks or not set(blocks) <= self.names:
            raise ValueError("No such block in %s" % blocks)
        for other, train in self.trains.items():
            if other != name and set(blocks) & self.blocks_of(train):
                raise ValueError("Train %s is already there" % other)
        path = [("in", blocks[0])]
        via = []
        for a, b in zip(blocks, blocks[1:]):
            leaving = self._facing(a, b)
            entering = self._facing(b, a)
            if len(leaving) > 1 or len(entering) > 1 or not (leaving or entering):
                raise ValueError("Can't tell which switches join blocks %d and %d" % (a, b))
            if leaving and entering:
                path.append(("out", leaving[0]))
            path.append(("in", b))
            via += leaving + entering
        self.trains[name] = Train(path, via)
        self.unsure -= set(blocks)
        self.waiting = [w for w in self.waiting
                        if not self._covers(("out", w[0])) & set(blocks)]

    def remove(self, name):
        del self.trains[name]

    def confirm(self):
        # The trains are where we think, and every other block is empty
        self.unsure.clear()
        self.waiting.clear()

    # Results

    def state(self, block):
        if block in self.unsure or any(
                block in self._covers(("out", (address, i)))
                for address in self.offline for i in range(len(self.layout[address]))):
            return "unsure"
        if (any(block in self.blocks_of(train) for train in self.trains.values())
                or any(self.switches[s][0] == block for closed in self.closed.values() for s in closed)
                or any(block in self._covers(("out", w[0])) for w in self.waiting)):
            return "occupied"
        return "clear"

    def states(self):
        return {block: self.state(block) for block in sorted(self.names)}
