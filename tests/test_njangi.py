import os, sys, csv, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from hashtable import HashTable
from cqueue import CircularQueue
from njangi import Njangi, OK, LATE, DUPLICATE, UNKNOWN_MEMBER, BAD_AMOUNT
from clean import clean_row, clean_file
from naive import NaiveNjangi


def group(n=3, **kw):
    g = Njangi(capacity=kw.pop("capacity", 5), **kw)
    for i in range(n):
        g.add_member("M%d" % i)
    return g


class TestHashTable(unittest.TestCase):
    def test_put_get_remove(self):
        h = HashTable()
        self.assertTrue(h.put("a", 1)); self.assertFalse(h.put("a", 2))
        self.assertEqual(h.get("a"), 2); self.assertTrue(h.remove("a"))
        self.assertIsNone(h.get("a")); self.assertFalse(h.remove("a"))

    def test_resize_keeps_everything(self):
        h = HashTable(4)
        for i in range(500):
            h.put("k%d" % i, i)
        self.assertEqual(len(h), 500)
        for i in range(500):
            self.assertEqual(h.get("k%d" % i), i)


class TestQueue(unittest.TestCase):
    def test_wraparound_and_full(self):
        q = CircularQueue(3)
        for x in "abc": q.enqueue(x)
        self.assertTrue(q.is_full()); self.assertRaises(OverflowError, q.enqueue, "d")
        self.assertEqual(q.dequeue(), "a"); q.enqueue("d")
        self.assertEqual(q.to_list(), ["b", "c", "d"])

    def test_empty(self):
        q = CircularQueue(2)
        self.assertIsNone(q.peek()); self.assertIsNone(q.rotate())
        self.assertRaises(IndexError, q.dequeue)


class TestNjangi(unittest.TestCase):
    def test_empty_group(self):                       # edge: empty
        g = Njangi()
        self.assertIsNone(g.next_beneficiary()); self.assertIsNone(g.close_round(1))
        self.assertEqual(g.round_totals(1), (0, 0, 0))

    def test_full_group_rejects_new_member(self):     # edge: full
        g = group(3, capacity=3)
        self.assertFalse(g.add_member("M9"))

    def test_duplicate_member_code(self):
        g = group(2)
        self.assertFalse(g.add_member("M0"))

    def test_duplicate_payment_not_counted(self):     # edge: duplicate
        g = group()
        self.assertEqual(g.record_payment("M0", 1, 2, 10000), OK)
        self.assertEqual(g.record_payment("M0", 1, 2, 10000), DUPLICATE)
        self.assertEqual(g.round_totals(1), (1, 10000, 0))

    def test_late_boundary(self):                     # edge: definition of late
        g = group(due_day=5, fine=1000)
        self.assertEqual(g.record_payment("M0", 1, 5, 10000), OK)
        self.assertEqual(g.record_payment("M1", 1, 6, 10000), LATE)
        self.assertEqual(g.round_totals(1), (2, 20000, 1000))

    def test_unknown_and_bad_amount(self):
        g = group()
        self.assertEqual(g.record_payment("ZZ", 1, 1, 10000), UNKNOWN_MEMBER)
        self.assertEqual(g.record_payment("M0", 1, 1, 5000), BAD_AMOUNT)
        self.assertFalse(g.has_paid("M0", 1))

    def test_tie_same_day_first_processed_wins_order_kept(self):  # edge: tie
        g = group()
        g.record_payment("M2", 1, 3, 10000); g.record_payment("M0", 1, 3, 10000)
        self.assertEqual(g.next_beneficiary(), "M0")   # turn order, not payment order

    def test_rotation_full_cycle(self):
        g = group(3)
        seen = [g.close_round(r)[0] for r in (1, 2, 3, 4)]
        self.assertEqual(seen, ["M0", "M1", "M2", "M0"])

    def test_partial_pot_and_missing(self):
        g = group(3)
        g.record_payment("M1", 1, 1, 10000)
        self.assertEqual(g.close_round(1), ("M0", 10000, 1))
        self.assertEqual(sorted(g.missing_members(1)), ["M0", "M2"])
        self.assertNotIn("M1", g.missing_members(1))


class TestClean(unittest.TestCase):
    def test_rows(self):
        self.assertEqual(clean_row(["m1", "1", "3", "10 000", "MoMo"])[0], ["M1", 1, 3, 10000, "momo"])
        self.assertEqual(clean_row(["", "1", "3", "10000", "cash"])[1], "MISSING_MEMBER")
        self.assertEqual(clean_row(["M1", "1", "3", "", "cash"])[1], "MISSING_VALUE")
        self.assertEqual(clean_row(["M1", "x", "3", "10000", "cash"])[1], "BAD_FORMAT")

    def test_file_duplicates(self):
        d = tempfile.mkdtemp()
        src = os.path.join(d, "raw.csv")
        with open(src, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["member_code", "round", "day", "amount", "channel"])
            w.writerow(["M1", 1, 2, 10000, "cash"]); w.writerow(["M1", 1, 4, 10000, "cash"])
            w.writerow(["M2", 1, 2, "", "cash"])
        self.assertEqual(clean_file(src, os.path.join(d, "c.csv"), os.path.join(d, "r.csv")), (1, 2))


class TestNaiveFlaw(unittest.TestCase):
    def test_alphabetical_order_is_wrong_order(self):
        n = NaiveNjangi()
        for c in ("M2", "M10", "M1"):   # agreed order: M2, M10, M1
            n.add_member(c)
        g = group(0)
        for c in ("M2", "M10", "M1"):
            g.add_member(c)
        self.assertEqual(g.next_beneficiary(), "M2")
        self.assertNotEqual(n.next_beneficiary(1), "M2")   # naive picks M1


if __name__ == "__main__":
    unittest.main()
