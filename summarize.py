"""Summarize a CSV from chase.c without discarding outliers."""
from collections import defaultdict, Counter
import csv
import sys
import statistics as st
groups = defaultdict(list)
orders = Counter()
for row in csv.DictReader(sys.stdin):
    key = int(row["rows"]), int(row["stride_B"])
    groups[key].append(float(row["ns_per_load"]))
    orders[key, int(row["order"])] += 1
if set(groups) != {(n,d) for n in (8,9,12,13,16,17) for d in (4032,4096,4160)}:
    raise ValueError("incomplete case coverage")
print("rows,stride_B,samples,q1_ns,median_ns,q3_ns")
for key, xs in sorted(groups.items()):
    if len(xs) != 24 or any(orders[key,o]!=8 for o in (1,2,3)):
        raise ValueError("incomplete or unbalanced run")
    q = st.quantiles(xs,n=4,method="inclusive")
    print(*key,len(xs),*(f"{v:.4f}" for v in q),sep=",")
