# Adaptation (part C: group grows to 60, arrears, swapped turns, member leaves)
Written during C1/C2. Starting points:
- Growth to 60: raise queue capacity (one constant); hash table already resizes.
- Arrears: record_payment accepts amount = k x C and credits k rounds.
- Swap turns / leaving member: circular queue cannot reorder in O(1); needs a linked list or position index.
