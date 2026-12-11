"""Label-free: best-match Jaccard of each axis in one axis file against another's axes (route ids only)."""
import json
import sys

axes = lambda p: [set(a["rollouts"]) for a in json.load(open(p))["axes"]]
a, b = axes(sys.argv[1]), axes(sys.argv[2])
print([round(max(len(x & y) / len(x | y) for y in b), 2) for x in a])
