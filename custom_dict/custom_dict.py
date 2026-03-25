class SentinelObject:
    """Tombstone marker for deleted slots."""
    pass


SENTINEL = SentinelObject()


class DictPair:
    __slots__ = ["key", "value"]

    def __init__(self, key, value):
        self.key = key
        self.value = value


class CustomDictionary:
    def __init__(self):
        self.size = 0
        self.numPairs = 8
        self.pairs = [None] * self.numPairs
        self.DEFAULT_LOAD_FACTOR = 0.7

    def hash(self, key):
        return hash(key) % self.numPairs

    def rehash(self):
        old_pairs = self.pairs
        self.numPairs *= 2
        self.pairs = [None] * self.numPairs
        self.size = 0
        for pair in old_pairs:
            if pair is not None and pair is not SENTINEL:
                self.__setitem__(pair.key, pair.value)

    def __setitem__(self, key, value):
        if (self.size + 1) / self.numPairs >= self.DEFAULT_LOAD_FACTOR:
            self.rehash()

        hash_index = self.hash(key)
        start_index = hash_index
        first_sentinel = None

        while True:
            slot = self.pairs[hash_index]

            if slot is None:
                insert_at = first_sentinel if first_sentinel is not None else hash_index
                self.pairs[insert_at] = DictPair(key, value)
                self.size += 1
                return
            elif slot is SENTINEL:
                if first_sentinel is None:
                    first_sentinel = hash_index
            elif slot.key == key:
                slot.value = value
                return

            hash_index = (hash_index + 1) % self.numPairs
            if hash_index == start_index:
                if first_sentinel is not None:
                    self.pairs[first_sentinel] = DictPair(key, value)
                    self.size += 1
                return

    def __getitem__(self, key):
        hash_index = self.hash(key)
        start_index = hash_index

        while True:
            slot = self.pairs[hash_index]

            if slot is None:
                raise KeyError(f"The key {key} was not found")
            elif slot is not SENTINEL and slot.key == key:
                return slot.value

            hash_index = (hash_index + 1) % self.numPairs
            if hash_index == start_index:
                raise KeyError(f"The key {key} was not found")

    def __delitem__(self, key):
        hash_index = self.hash(key)
        start_index = hash_index

        while True:
            slot = self.pairs[hash_index]

            if slot is None:
                raise KeyError(f"The key {key} was not found")
            elif slot is not SENTINEL and slot.key == key:
                self.pairs[hash_index] = SENTINEL
                self.size -= 1
                return

            hash_index = (hash_index + 1) % self.numPairs
            if hash_index == start_index:
                raise KeyError(f"The key {key} was not found")

    def __contains__(self, key):
        hash_index = self.hash(key)
        start_index = hash_index

        while True:
            slot = self.pairs[hash_index]

            if slot is None:
                return False
            elif slot is not SENTINEL and slot.key == key:
                return True

            hash_index = (hash_index + 1) % self.numPairs
            if hash_index == start_index:
                return False

    def __len__(self):
        return self.size

    def __repr__(self):
        items = []
        for slot in self.pairs:
            if slot is not None and slot is not SENTINEL:
                items.append(f"{slot.key!r}: {slot.value!r}")
        return "CustomDictionary({" + ", ".join(items) + "})"
