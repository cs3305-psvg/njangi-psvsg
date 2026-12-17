# Diagram (redraw by hand in the booklet)
```
 payments.csv --> clean.py --> payments_clean.csv --> Njangi.record_payment
                                                        |        |
                                      HashTable members <-+        +-> HashTable payments["code|round"]
                                                                       -> HashTable rounds[round] (count, pot, fines)
 members.csv (turn order) --> CircularQueue order --> peek = beneficiary --> close_round --> rotate
```
