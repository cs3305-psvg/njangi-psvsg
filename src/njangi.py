"""Njangi core: hash table (member + payment lookup) + circular queue (turn order)."""
from hashtable import HashTable
from cqueue import CircularQueue

OK = "OK"
LATE = "LATE"
DUPLICATE = "DUPLICATE"
UNKNOWN_MEMBER = "UNKNOWN_MEMBER"
BAD_AMOUNT = "BAD_AMOUNT"


class Member:
    def __init__(self, code):
        self.code = code


class Payment:
    def __init__(self, code, rnd, day, amount, channel, fine):
        self.code, self.rnd, self.day = code, rnd, day
        self.amount, self.channel, self.fine = amount, channel, fine


class RoundTotals:
    def __init__(self):
        self.count = 0
        self.pot = 0
        self.fines = 0


class Njangi:
    """Parameters are the real rules of the group (see docs/HYPOTHESES.md)."""

    def __init__(self, capacity=40, contribution=10000, due_day=5, fine=1000):
        self.contribution = contribution
        self.due_day = due_day
        self.fine = fine
        self.members = HashTable()    # code -> Member
        self.payments = HashTable()   # "code|round" -> Payment
        self.rounds = HashTable()     # str(round) -> RoundTotals
        self.order = CircularQueue(capacity)  # agreed rotating order

    # --- membership -------------------------------------------------
    def add_member(self, code):
        """False if duplicate code or group full."""
        if self.members.contains(code) or self.order.is_full():
            return False
        self.members.put(code, Member(code))
        self.order.enqueue(code)
        return True

    # --- the most frequent operation: record a payment --------------
    def record_payment(self, code, rnd, day, amount, channel="cash"):
        """O(1) average. Returns a status constant."""
        if not self.members.contains(code):
            return UNKNOWN_MEMBER
        if amount != self.contribution:
            return BAD_AMOUNT
        key = code + "|" + str(rnd)
        if self.payments.contains(key):
            return DUPLICATE
        late = day > self.due_day          # paying ON the due day is not late
        fine = self.fine if late else 0
        self.payments.put(key, Payment(code, rnd, day, amount, channel, fine))
        rt = self.rounds.get(str(rnd))
        if rt is None:
            rt = RoundTotals()
            self.rounds.put(str(rnd), rt)
        rt.count += 1
        rt.pot += amount
        rt.fines += fine
        return LATE if late else OK

    def has_paid(self, code, rnd):
        return self.payments.contains(code + "|" + str(rnd))

    def round_totals(self, rnd):
        rt = self.rounds.get(str(rnd))
        return (0, 0, 0) if rt is None else (rt.count, rt.pot, rt.fines)

    def missing_members(self, rnd):
        """Who has not paid round rnd (O(n), run once per round)."""
        return [c for c in self.order.to_list() if not self.has_paid(c, rnd)]

    # --- beneficiary ------------------------------------------------
    def next_beneficiary(self):
        return self.order.peek()      # None if the group is empty

    def close_round(self, rnd):
        """Pay the pot to the front member and rotate. O(1).
        Returns (beneficiary, pot, payers) or None if empty group."""
        bene = self.order.peek()
        if bene is None:
            return None
        count, pot, _ = self.round_totals(rnd)
        self.order.rotate()
        return (bene, pot, count)
