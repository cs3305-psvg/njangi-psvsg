Anonymity code: PSVSG

# njangi-psvsg: a rotating savings group (njangi) with well-chosen data structures

## 1. Context
Real njangi of 20 members, 10,000 FCFA each per month, so a pot of P = N x C = 200,000 FCFA.
The secretary keeps a notebook; disputes on "who paid when" are frequent. The program records
payments, flags late and duplicate payments, computes fines, and keeps the agreed order of beneficiaries.
Data: see `data/SOURCES.md`. Assumptions: `docs/HYPOTHESES.md`. Diagrams: `docs/`.

## 2. Model (same as booklet A1/A2)
Entities: Member, Payment, Round, Beneficiary order. Most frequent operation: **record payment**
(member lookup + duplicate check, about N times per month). Most costly error: a wrong/duplicate
record (trust, money).

## 3. Structure (written by me, no dict/set/heapq/deque/sorted)
| Need | Structure | File | Cost |
|---|---|---|---|
| member lookup, duplicate check "code\|round" | hash table, separate chaining, djb2, doubles at load 0.75 | `src/hashtable.py` | O(1) avg |
| agreed rotating order of beneficiaries | circular queue (array) | `src/cqueue.py` | O(1) peek / rotate |
| rules and orchestration | `Njangi` class | `src/njangi.py` | - |
Baseline (intern): `src/naive.py`.

Invariants: (1) at most one payment per (member, round); (2) queue front = next beneficiary,
and rotation keeps all members exactly once; (3) size/capacity <= 0.75 in the hash table.

## 3b. Run
```
python src/clean.py data/payments_raw.csv data/payments_clean.csv data/rejects.csv
python src/main.py data/members.csv data/payments_clean.csv
python -m unittest discover -s tests -v      # tests
python src/bench.py                           # B3 measurements
```

## 4. Complexities
| Operation | Naive (intern) | Mine |
|---|---|---|
| record payment | O(n + P) (two full scans) | O(1) avg |
| duplicate check | O(P) | O(1) avg |
| pick beneficiary | O(n^2) (re-sort, insertion) | O(1) |
| missing members of a round | O(n) | O(n) |
n = members, P = payments recorded so far.
Justification: the hash table touches one bucket (short chain thanks to the load factor);
the queue only moves two indices.

## 5. Measurements (B3): n, 10n, 100n members, 3 rounds, synthetic replication of the real group
| members | payments | structure (s) | naive (s) | ratio |
|---|---|---|---|---|
| 20 | 60 | 0.0002 | 0.0001 | x0.3 |
| 200 | 600 | 0.0022 | 0.0049 | x2.3 |
| 2000 | 6000 | 0.0247 | 0.4769 | x19.3 |

Reading: at the real size (n = 20) both are instant (naive is as fast), so a simple structure is
*acceptable* for 20 people; the gap grows with n (about x20 at 100n and it keeps growing, naive is quadratic).
My choice matters most for correctness (agreed order, O(1) duplicate detection) and for growth to 60+ members.
Numbers vary by machine: rerun `python src/bench.py` and paste your own table.

## 6. History / results / limits
Results: tests pass (16). Limits: swap of turns, arrears, member leaving are NOT supported by the
queue as is (see part C and `ADAPTATION.md`). Fixed capacity 40 (max group size in the case study).
