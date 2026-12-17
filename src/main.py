"""Replay clean data through the njangi.
Usage: python src/main.py data/members.csv data/payments_clean.csv"""
import csv
import sys
from njangi import Njangi


def run(members_csv, payments_csv, contribution=10000, due_day=5, fine=1000):
    g = Njangi(capacity=40, contribution=contribution, due_day=due_day, fine=fine)
    with open(members_csv, newline="") as f:
        r = csv.reader(f)
        next(r, None)
        for row in r:                      # file is in agreed turn order
            g.add_member(row[0].strip().upper())
    stats = {"OK": 0, "LATE": 0, "DUPLICATE": 0, "UNKNOWN_MEMBER": 0, "BAD_AMOUNT": 0}
    last_round = 0
    with open(payments_csv, newline="") as f:
        r = csv.reader(f)
        next(r, None)
        for row in r:
            code, rnd, day, amount, channel = row[0], int(row[1]), int(row[2]), int(row[3]), row[4]
            status = g.record_payment(code, rnd, day, amount, channel)
            stats[status] += 1
            if rnd > last_round:
                last_round = rnd
    for rnd in range(1, last_round + 1):
        count, pot, fines = g.round_totals(rnd)
        res = g.close_round(rnd)
        miss = g.missing_members(rnd)
        print("Round %d: paid=%d pot=%d fines=%d beneficiary=%s missing=%s"
              % (rnd, count, pot, fines, res[0] if res else None, miss))
    print("Summary:", stats)
    return g, stats


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
