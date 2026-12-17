"""B3: structure vs naive on n, 10n, 100n members (synthetic replication of
the real group size). Usage: python src/bench.py"""
import time
from njangi import Njangi
from naive import NaiveNjangi

ROUNDS = 3


def workload(n):
    return ["M%d" % i for i in range(n)]


def run_fast(n):
    g = Njangi(capacity=n)
    codes = workload(n)
    t = time.perf_counter()
    for c in codes:
        g.add_member(c)
    for rnd in range(1, ROUNDS + 1):
        for c in codes:
            g.record_payment(c, rnd, 3, 10000)
        g.close_round(rnd)
    return time.perf_counter() - t


def run_naive(n):
    g = NaiveNjangi()
    codes = workload(n)
    t = time.perf_counter()
    for c in codes:
        g.add_member(c)
    for rnd in range(1, ROUNDS + 1):
        for c in codes:
            g.record_payment(c, rnd, 3, 10000)
        g.next_beneficiary(rnd)
    return time.perf_counter() - t


if __name__ == "__main__":
    print("| members | payments | structure (s) | naive (s) | ratio |")
    print("|---|---|---|---|---|")
    for n in (20, 200, 2000):
        a, b = run_fast(n), run_naive(n)
        print("| %d | %d | %.4f | %.4f | x%.1f |" % (n, n * ROUNDS, a, b, b / a))
