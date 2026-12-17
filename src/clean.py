"""Clean data/payments_raw.csv -> payments_clean.csv + rejects.csv (with reasons).
Usage: python src/clean.py data/payments_raw.csv data/payments_clean.csv data/rejects.csv
Raw columns: member_code,round,day,amount,channel"""
import csv
import sys
from hashtable import HashTable


def clean_row(row):
    """Returns (cleaned_row, None) or (None, reason)."""
    if len(row) < 5:
        return None, "MISSING_COLUMNS"
    code, rnd, day, amount, channel = [c.strip() for c in row[:5]]
    if code == "":
        return None, "MISSING_MEMBER"
    if rnd == "" or day == "" or amount == "":
        return None, "MISSING_VALUE"
    amount = amount.replace(" ", "").replace(",", "").replace(".", "")
    if not (rnd.isdigit() and day.isdigit() and amount.isdigit()):
        return None, "BAD_FORMAT"
    if not (1 <= int(day) <= 31):
        return None, "BAD_DAY"
    channel = channel.lower() if channel else "unknown"
    return [code.upper(), int(rnd), int(day), int(amount), channel], None


def clean_file(src, dst, rej):
    seen = HashTable()
    kept = rejected = 0
    with open(src, newline="") as f, open(dst, "w", newline="") as g, \
            open(rej, "w", newline="") as h:
        r, w, x = csv.reader(f), csv.writer(g), csv.writer(h)
        next(r, None)  # header
        w.writerow(["member_code", "round", "day", "amount", "channel"])
        x.writerow(["line", "reason", "original"])
        for n, row in enumerate(r, start=2):
            out, why = clean_row(row)
            if out is not None:
                key = out[0] + "|" + str(out[1])
                if seen.contains(key):
                    out, why = None, "DUPLICATE_ROW"
                else:
                    seen.put(key, True)
            if out is None:
                x.writerow([n, why, "|".join(row)])
                rejected += 1
            else:
                w.writerow(out)
                kept += 1
    return kept, rejected


if __name__ == "__main__":
    k, rj = clean_file(sys.argv[1], sys.argv[2], sys.argv[3])
    print("kept", k, "rejected", rj)
