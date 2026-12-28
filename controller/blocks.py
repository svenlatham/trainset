# Works out which blocks are occupied, by counting the magnets in each.
# A block is only "clear" when we are certain. "unsure" must be treated as
# occupied.


class Blocks:
    def __init__(self, layout, saved=None):
        saved = saved or {}
        self.layout = layout
        names = {block for pairs in layout.values() for pair in pairs for block in pair}
        counts = {int(b): n for b, n in saved.get("counts", {}).items()}
        self.counts = {block: counts.get(block, 0) for block in names}
        self.unsure = (set(saved.get("unsure", [])) | (names - set(counts))) & names
        # The last [boot, [[net, faults], ...]] from each Pico
        self.seen = {int(a): s for a, s in saved.get("seen", {}).items()}
        self.busy = {address: [] for address in layout}
        self.offline = set(layout)

    def to_save(self):
        return {"counts": self.counts, "unsure": sorted(self.unsure), "seen": self.seen}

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
            if restarted:
                # Trains may have moved without being counted
                self.unsure |= {block_a, block_b}
                continue
            if faults != last[i][1]:
                self.unsure |= {block_a, block_b}
            moved = net - last[i][0]
            self._add(block_a, -moved)
            self._add(block_b, moved)
        self.seen[address] = [boot, [[net, faults] for net, _, faults in items]]
        self.busy[address] = [pair for pair, item in zip(pairs, items) if item[1]]
        self.offline.discard(address)

    def _add(self, block, number):
        self.counts[block] += number
        if self.counts[block] < 0:
            # More magnets left than we knew about
            self.counts[block] = 0
            self.unsure.add(block)

    def lost(self, address):
        self.offline.add(address)

    def set(self, block, magnets):
        if block not in self.counts or magnets < 0:
            raise ValueError("No such block or count: %s=%s" % (block, magnets))
        self.counts[block] = magnets
        self.unsure.discard(block)

    def confirm(self):
        # The saved positions have been checked by eye
        self.unsure.clear()

    def state(self, block):
        if block in self.unsure or any(
                block in pair for address in self.offline for pair in self.layout[address]):
            return "unsure"
        if self.counts[block] or any(block in pair for pairs in self.busy.values() for pair in pairs):
            return "occupied"
        return "clear"

    def states(self):
        return {block: self.state(block) for block in sorted(self.counts)}
