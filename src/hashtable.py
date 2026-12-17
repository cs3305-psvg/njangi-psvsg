"""Hash table with separate chaining, written from scratch (no dict/set)."""


class _Node:
    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, nxt=None):
        self.key = key
        self.value = value
        self.next = nxt


class HashTable:
    """Keys are converted to str. Average O(1) put/get/remove.

    Invariant: size / capacity <= 0.75 (table doubles when exceeded),
    so chains stay short on average.
    """

    def __init__(self, capacity=16):
        self._cap = capacity
        self._buckets = [None] * capacity
        self._size = 0

    @staticmethod
    def _hash(key):
        h = 5381  # djb2
        for ch in str(key):
            h = ((h * 33) + ord(ch)) & 0xFFFFFFFF
        return h

    def _index(self, key):
        return self._hash(key) % self._cap

    def put(self, key, value):
        """Insert or overwrite. Returns True if the key is new."""
        i = self._index(key)
        node = self._buckets[i]
        while node is not None:
            if node.key == key:
                node.value = value
                return False
            node = node.next
        self._buckets[i] = _Node(key, value, self._buckets[i])
        self._size += 1
        if self._size > 0.75 * self._cap:
            self._resize()
        return True

    def get(self, key, default=None):
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def contains(self, key):
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return True
            node = node.next
        return False

    def remove(self, key):
        i = self._index(key)
        prev, node = None, self._buckets[i]
        while node is not None:
            if node.key == key:
                if prev is None:
                    self._buckets[i] = node.next
                else:
                    prev.next = node.next
                self._size -= 1
                return True
            prev, node = node, node.next
        return False

    def keys(self):
        out = []
        for head in self._buckets:
            node = head
            while node is not None:
                out.append(node.key)
                node = node.next
        return out

    def _resize(self):
        new_cap = self._cap * 2
        new_buckets = [None] * new_cap
        for head in self._buckets:
            node = head
            while node is not None:
                nxt = node.next
                j = self._hash(node.key) % new_cap
                node.next = new_buckets[j]
                new_buckets[j] = node
                node = nxt
        self._cap = new_cap
        self._buckets = new_buckets

    def __len__(self):
        return self._size
