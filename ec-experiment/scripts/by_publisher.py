#!/usr/bin/env python3
"""What the request limit costs the node that serves: from the pairs.csv of analyze_devnet.py --full, per arm and
class of the node that published the first aggregate of a committee, the time for the other nodes to hold it.

    by_publisher.py <dir with pairs.csv> [arm ...]

A node "holds" the aggregate when it has rebuilt the proof from its chunks (rebuilt_ms). Per arm and publisher
class: the first aggregates published, the median and the 95th percentile over the pairs of an aggregate and
another node, the median and the 95th percentile over the aggregates of the time until the last node holds it, and
the pairs where a node never rebuilt it.
"""
import csv, sys, os
from collections import defaultdict

def pct(v, q):
    v = sorted(v)
    return v[max(0, -(-len(v) * q // 100) - 1)] if v else float("nan")

want = set(sys.argv[2:])
times, last, never = defaultdict(list), defaultdict(dict), defaultdict(int)
with open(os.path.join(sys.argv[1], "pairs.csv")) as f:
    for r in csv.DictReader(f):
        if r["first"] != "1" or (want and r["arm"] not in want):
            continue
        k = (r["arm"], r["origin_class"])
        agg = (r["run"], r["slot"], r["committee"])
        if r["rebuilt_ms"] == "":
            never[k] += 1
            last[k][agg] = float("inf")
            continue
        t = float(r["rebuilt_ms"]) / 1000
        times[k].append(t)
        last[k][agg] = max(last[k].get(agg, 0), t)
arms = sorted({k[0] for k in times}, key=lambda a: (len(a), a))
print(f"{'arm':12} {'publisher':10} {'first aggregates':>16} {'half':>7} {'95%':>7} {'last node: median':>18} {'95%':>7} {'never':>6}")
for a in arms:
    for c in ("small", "large", "super"):
        k = (a, c)
        if k not in times:
            continue
        l = list(last[k].values())
        print(f"{a:12} {c:10} {len(l):16d} {pct(times[k], 50):7.2f} {pct(times[k], 95):7.2f} {pct(l, 50):18.2f} {pct(l, 95):7.2f} {never[k]:6d}")
