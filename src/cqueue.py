"""Fixed-capacity circular queue (array based), written from scratch."""


class CircularQueue:
    """FIFO of beneficiaries. Invariant: 0 <= count <= capacity.
    enqueue/dequeue/peek/rotate are all O(1)."""

    def __init__(self, capacity):
        self._cap = capacity
        self._data = [None] * capacity
        self._head = 0
        self._count = 0

    def is_empty(self):
        return self._count == 0

    def is_full(self):
        return self._count == self._cap

    def enqueue(self, item):
        if self.is_full():
            raise OverflowError("queue full")
        self._data[(self._head + self._count) % self._cap] = item
        self._count += 1

    def dequeue(self):
        if self.is_empty():
            raise IndexError("queue empty")
        item = self._data[self._head]
        self._data[self._head] = None
        self._head = (self._head + 1) % self._cap
        self._count -= 1
        return item

    def peek(self):
        return None if self.is_empty() else self._data[self._head]

    def rotate(self):
        """Front member goes to the back (end of a round)."""
        if self.is_empty():
            return None
        item = self.dequeue()
        self.enqueue(item)
        return item

    def to_list(self):
        return [self._data[(self._head + k) % self._cap] for k in range(self._count)]

    def __len__(self):
        return self._count
