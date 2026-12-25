#!/usr/bin/env python3
"""Cyclic one-line-per-row traces, true LRU, no dependencies."""
from collections import OrderedDict, Counter
from math import gcd
from argparse import ArgumentParser
import csv
import json
import sys


def check(rows, stride, passes, sets, ways, line):
    if min(rows, stride, passes, sets, ways, line) < 1:
        raise ValueError("all parameters must be positive integers")
    if stride % line:
        raise ValueError("stride must be an integer multiple of the line size")


def predict(rows, stride, passes=128, sets=64, ways=8, line=64):
    """O(1) closed form independent of the simulator."""
    check(rows, stride, passes, sets, ways, line)
    period = sets // gcd(sets, stride // line)
    q, r = divmod(rows, period)
    # r sets hold q+1 lines, period-r hold q. Ignore unvisited sets.
    repeated = (q + 1) * r * (q + 1 > ways) + q * (period - r) * (q > ways)
    return dict(period=period, visited=min(rows, period),
                overloaded_lines=repeated, predicted=rows + (passes - 1) * repeated)


def touch(lru, tag, capacity):
    if tag in lru:
        lru.move_to_end(tag)
        return True
    if len(lru) == capacity:
        lru.popitem(last=False)
    lru[tag] = None
    return False


def measure(rows, stride, passes=128, sets=64, ways=8, line=64):
    """Simulate both caches from cold; classify only actual target misses."""
    check(rows, stride, passes, sets, ways, line)
    banks = [OrderedDict() for _ in range(sets)]
    shadow = OrderedDict()
    counts = Counter()
    seen = set()
    for _ in range(passes):
        for row in range(rows):
            block = row * stride // line
            hit = touch(banks[block % sets], block, ways)
            fa_hit = touch(shadow, block, sets * ways)
            if hit:
                counts["hits"] += 1
            elif block not in seen:
                counts["cold"] += 1
            elif fa_hit:
                counts["conflict"] += 1
            else:
                counts["capacity"] += 1
            seen.add(block)
    return dict(rows=rows, stride_B=stride, passes=passes, sets=sets, ways=ways,
                line_B=line, accesses=rows * passes, hits=counts["hits"],
                cold=counts["cold"], conflict=counts["conflict"],
                capacity=counts["capacity"], misses=rows * passes - counts["hits"])


def experiment(*args):
    d = {**measure(*args), **predict(*args)}
    if d["misses"] != d["predicted"]:
        raise RuntimeError("model and simulation disagree")
    return d


def main():
    parser = ArgumentParser(description=__doc__)
    for name, value in (("rows", 9), ("passes", 128), ("sets", 64),
                        ("ways", 8), ("line", 64)):
        parser.add_argument("--" + name, type=int, default=value)
    parser.add_argument("--stride", nargs="+", type=int, default=[4032, 4096, 4160])
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    try:
        cases = [experiment(args.rows, s, args.passes, args.sets, args.ways, args.line)
                 for s in args.stride]
    except ValueError as exc:
        parser.error(str(exc))
    if args.csv:
        w = csv.DictWriter(sys.stdout, fieldnames=cases[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(cases)
    else:
        print(json.dumps(cases, indent=2))


if __name__ == "__main__":
    main()
