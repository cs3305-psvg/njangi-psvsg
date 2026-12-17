# Hypotheses (first commit, before any code)

1. Group size N = 20 now; capacity 40 (case study says 12 to 40). Reason: one array size for the queue, never resized.
2. Contribution C = 10,000 FCFA exactly per member per round (monthly). A different amount is rejected as BAD_AMOUNT. Reason: partial payments cannot be settled without a rule.
3. Due date = day 5 of the month. **Late** = paid strictly after day 5 (day 5 itself is on time). Fine = 1,000 FCFA flat per late payment, kept in the group fund, not in the pot.
4. **Duplicate** = same member code and same round already recorded (even with another channel/date). First record wins, the other is rejected and logged.
5. **Tie**: two payments the same day are processed in file (notebook) order; the beneficiary never depends on payment order, only on the agreed turn order.
6. **Empty group**: no beneficiary (None). **Full group**: new member refused. **Nobody paid**: round closes with pot = 0 and everyone listed as missing.
7. Pot paid = sum of valid contributions of that round (not the theoretical 200,000); missing members stay listed.
8. Members are identified by anonymous codes (M01...). Cash and Mobile Money are treated identically.
