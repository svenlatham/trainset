# Works out which blocks are occupied, by following each train.
#
# A train has a magnet at each end. It is held as the list of blocks it covers,
# from one end to the other, so a short block under the middle of a train is
# occupied even though neither magnet is in it. When a magnet crosses a
# boundary, one end of the list grows or shrinks by a block. It makes no
# difference which end is leading, so reversing needs no special treatment.
#
# "unsure" must be treated as occupied. "clear" means that no train was detected,
# not that a train may enter: allocating blocks to trains is a separate job.


class Train:
    def __init__(self, blocks, via):
        self.blocks = blocks  # from one end to the other
        self.via = via        # the boundaries between them, one fewer


class Blocks:
    def __init__(self, layout, saved=None):
        saved = saved or {}
        self.layout = layout
        # A boundary is known by (Pico address, position in that Pico's list)
        self.joins = {(address, i): pair
                      for address, pairs in layout.items() for i, pair in enumerate(pairs)}
        self.names = {block for pair in self.joins.values() for block in pair}
        self.unsure = self.names - (set(saved.get("known", [])) - set(saved.get("unsure", [])))
        # The last [boot, [[net, faults], ...]] from each Pico
        self.seen = {int(a): s for a, s in saved.get("seen", {}).items()}
        self.busy = {address: [] for address in layout}
        self.offline = set(layout)
        # Crossings not yet matched to a train: [boundary, from, to, rounds waited]
        self.waiting = [[tuple(v), a, b, n] for v, a, b, n in saved.get("waiting", [])
                        if {a, b} == set(self.joins.get(tuple(v), ()))]
        self.trains = {}
        for name, (blocks, via) in saved.get("trains", {}).items():
            via = [tuple(v) for v in via]
            if set(blocks) <= self.names and all(
                    {a, b} == set(self.joins.get(v, ()))
                    for a, b, v in zip(blocks, blocks[1:], via)):
                self.trains[name] = Train(blocks, via)
            else:
                # The layout has been changed under this train
                self.unsure |= set(blocks) & self.names

    def to_save(self):
        return {
            "known": sorted(self.names),
            "unsure": sorted(self.unsure),
            "seen": self.seen,
            "waiting": self.waiting,
            "trains": {name: [t.blocks, t.via] for name, t in self.trains.items()},
        }

    # Reports from the Picos

    def update(self, address, words):
        # words is the reply to STAT, e.g. ["STAT", "5a1f", "0,0,0", "2,1,0"]
        pairs = self.layout[address]
        if words[:1] != ["STAT"] or len(words) != len(pairs) + 2:
            raise ValueError("Pico %d should report %d boundaries, but sent: %s"
                             % (address, len(pairs), " ".join(words)))
        boot = words[1]
        items = [[int(n) for n in word.split(",")] for word in words[2:]]
        last_boot, last = self.seen.get(address, (None, []))
        restarted = boot != last_boot or len(last) != len(items)
        for i, (block_a, block_b) in enumerate(pairs):
            net, _, faults = items[i]
            if restarted or faults != last[i][1]:
                # Magnets may have crossed without being counted
                self._doubt(block_a, block_b)
            if restarted:
                continue
            moved = net - last[i][0]
            start, end = (block_a, block_b) if moved > 0 else (block_b, block_a)
            for _ in range(abs(moved)):
                self.waiting.append([(address, i), start, end, 0])
        self.seen[address] = [boot, [[net, faults] for net, _, faults in items]]
        self.busy[address] = [pair for pair, item in zip(pairs, items) if item[1]]
        self.offline.discard(address)

    def lost(self, address):
        self.offline.add(address)

    def end_round(self):
        # Call once every Pico has been asked. Crossings can be reported out of
        # order, so match whichever fit a train, in the likeliest order.
        while True:
            fits = [fit for fit in (self._fit(c) for c in self.waiting) if fit]
            if not fits:
                break
            _, crossing, train, grow, at_start = min(fits, key=lambda fit: fit[0])
            self._move(crossing, train, grow, at_start)
            self.waiting.remove(crossing)
        if self.offline:
            return  # the crossing before this one may be on a silent Pico
        for crossing in self.waiting:
            if crossing[3]:
                self._doubt(crossing[1], crossing[2])
            crossing[3] += 1
        self.waiting = [c for c in self.waiting if c[3] < 2]

    def _fit(self, crossing):
        # Finds the one train this could be. Returns None, or
        # (rank, crossing, train, whether it grows, whether at the list's start)
        boundary, start, end, _ = crossing
        found = []
        for train in self.trains.values():
            ends = [at_start for at_start in (True, False)
                    if train.blocks[0 if at_start else -1] == start]
            if not ends:
                continue
            for at_start in ends:
                if train.via and train.via[0 if at_start else -1] == boundary:
                    found.append((0, crossing, train, False, at_start))
                    break
            else:
                shared = any(end in t.blocks for t in self.trains.values() if t is not train)
                found.append((2 if shared else 1, crossing, train, True, ends[-1]))
        return found[0] if len(found) == 1 else None

    def _move(self, crossing, train, grow, at_start):
        boundary, _, end, _ = crossing
        if grow:
            train.blocks.insert(0 if at_start else len(train.blocks), end)
            train.via.insert(0 if at_start else len(train.via), boundary)
        else:
            train.blocks.pop(0 if at_start else -1)
            train.via.pop(0 if at_start else -1)

    def _doubt(self, *blocks):
        # Something happened here that we can't explain. Any train nearby may
        # not be where we think it is.
        self.unsure |= set(blocks)
        for train in self.trains.values():
            if set(blocks) & set(train.blocks):
                self.unsure |= set(train.blocks)

    # Corrections by a person

    def place(self, name, blocks):
        # blocks must be in order, from one end of the train to the other
        if not blocks or not set(blocks) <= self.names:
            raise ValueError("No such block in %s" % blocks)
        for other, train in self.trains.items():
            if other != name and set(blocks) & set(train.blocks):
                raise ValueError("Train %s is already there" % other)
        via = []
        for pair in zip(blocks, blocks[1:]):
            joining = [b for b, joined in self.joins.items() if set(joined) == set(pair)]
            if len(joining) != 1:
                raise ValueError("Blocks %d and %d are joined by %d boundaries, not 1"
                                 % (pair + (len(joining),)))
            via += joining
        self.trains[name] = Train(list(blocks), via)
        self.unsure -= set(blocks)
        self.waiting = [c for c in self.waiting if not {c[1], c[2]} & set(blocks)]

    def remove(self, name):
        if name not in self.trains:
            raise ValueError("No train called %s" % name)
        del self.trains[name]

    def confirm(self):
        # The trains are where we think, and every other block is empty
        self.unsure.clear()
        self.waiting.clear()

    # Results

    def state(self, block):
        if block in self.unsure or any(
                block in pair for address in self.offline for pair in self.layout[address]):
            return "unsure"
        if (any(block in train.blocks for train in self.trains.values())
                or any(block in pair for pairs in self.busy.values() for pair in pairs)
                or any(block in crossing[1:3] for crossing in self.waiting)):
            return "occupied"
        return "clear"

    def states(self):
        return {block: self.state(block) for block in sorted(self.names)}
