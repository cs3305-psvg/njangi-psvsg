"""The intern's solution (baseline): alphabetically sorted array, scanned
fully at each payment and re-sorted to pick the beneficiary."""


def _insertion_sort(a):
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0 and a[j] > x:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x


class NaiveNjangi:
    def __init__(self, contribution=10000, due_day=5, fine=1000):
        self.contribution, self.due_day, self.fine = contribution, due_day, fine
        self.members = []    # alphabetical
        self.payments = []   # tuples (code, round, day, amount)

    def add_member(self, code):
        self.members.append(code)
        _insertion_sort(self.members)

    def record_payment(self, code, rnd, day, amount, channel="cash"):
        found = False
        for m in self.members:            # full scan, no early exit
            if m == code:
                found = True
        if not found:
            return "UNKNOWN_MEMBER"
        dup = False
        for p in self.payments:           # full scan of ALL payments
            if p[0] == code and p[1] == rnd:
                dup = True
        if dup:
            return "DUPLICATE"
        self.payments.append((code, rnd, day, amount))
        return "LATE" if day > self.due_day else "OK"

    def next_beneficiary(self, rnd):
        copy = list(self.members)
        _insertion_sort(copy)             # re-sorted at each pick
        return copy[(rnd - 1) % len(copy)] if copy else None
