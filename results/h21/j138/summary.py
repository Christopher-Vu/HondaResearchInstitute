"""Print one row's numbers from its sprint_score report and its two rank-averaged score_views reports."""
import json
import sys

out, row = sys.argv[1], sys.argv[2]
r = json.load(open(f"{out}/report-{row}.json"))["rows"]
fmt = lambda c: f"{c['delta']:+.3f} [{c['interval'][0]:+.3f}, {c['interval'][1]:+.3f}], p {c['p_one_sided']:.3f}"
m = r[row] if row in r else next(v for k, v in r.items() if v["role"] == "method")
print("top10", round(m["mean_best"], 3), {k: round(v, 3) for k, v in m["per_gap"].items()}, "chance", round(m["chance_B1"], 3),
      "recall", m["recall_at_0.5"], "decoy", m["decoy_hit_rate"])
for rival in ("B3_behaviour", "m23", "B3_infraction"):
    print("  top10 minus", rival, fmt(m["vs"][rival]))
for rival in ("B3_behaviour", "m23"):
    s = json.load(open(f"{out}/rankavg-{row}-vs-{rival}.json"))
    named = s["unit_sets"]["named"]["rows"]
    c = named[row]["minus_" + rival]
    print("  rankavg", round(named[row]["rank_averaged"], 3), "minus", rival, f"{c['delta']:+.3f} [{c['interval'][0]:+.3f}, {c['interval'][1]:+.3f}]",
          "| rivals", {k: round(v["rank_averaged"], 3) for k, v in named.items()})
