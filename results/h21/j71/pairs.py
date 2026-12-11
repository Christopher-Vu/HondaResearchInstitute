"""Label-free: for each axis, its size, distinct pairs (seed suffix stripped) and most routes from one pair.
Reads only `id` and `pair` from the H21b manifest, never the gap fields."""
import collections
import json
import re
import sys

pair = {r["id"]: re.sub(r"-s\d+$", "", r["pair"]) for r in json.load(open("results/h21/h21b/manifest.json"))}
for a in json.load(open(sys.argv[1]))["axes"]:
    count = collections.Counter(pair[r] for r in a["rollouts"])
    print(len(a["rollouts"]), len(count), max(count.values()), a["name"])
