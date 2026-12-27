"""Code audit r49: every number in D55's report.md against D55's results.json, D54's and H28's committed files and the
seed-55 recount. Prints each number token with the sources whose value, rounded as printed, gives it; unmatched tokens are
listed for a hand check.

    python results/h21/code-audit-20261226-r49/report_check.py
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
REPORT = REPO / "results/h21/d55-h28-rival-size-null/report.md"
d55 = json.loads((REPO / "results/h21/d55-h28-rival-size-null/results.json").read_text())
d54 = json.loads((REPO / "results/h21/d54-h28-size-null/results.json").read_text())
h28 = json.loads((REPO / "results/h28/read-s27-31.json").read_text())
order_free = json.loads((REPO / "results/h28/order-free-s27-31.json").read_text())
mine = json.loads((HERE / "recount-seed55.json").read_text())


def flatten(prefix: str, x, out: dict) -> None:
    if isinstance(x, dict):
        for k, v in x.items():
            flatten(f"{prefix}.{k}", v, out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            flatten(f"{prefix}[{i}]", v, out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out[prefix] = float(x)


values: dict[str, float] = {}
for name, src in (("d55", d55), ("d54", d54), ("h28", h28), ("h28_order_free", order_free), ("recount55", mine)):
    flatten(name, src, values)
for row in ("B3_behaviour", "B3_infraction"):  # derived numbers the report prints
    for m in ("rank_averaged", "top10"):
        q = d55["readings"][row][m]["null"]["quantiles"]
        values[f"derived {row} {m} 95% range"] = q["97.5"] - q["2.5"]
values["derived locked interval width"] = h28["caption_minus"]["B3_behaviour"]["interval"][1] - \
    h28["caption_minus"]["B3_behaviour"]["interval"][0]
values["derived caption real over null median"] = d54["readings"]["rank_averaged"]["places"]["caption"]["value"] / \
    d54["readings"]["rank_averaged"]["null"]["quantiles"]["50"]
values["derived d54 caption top10 margin"] = d54["readings"]["top10"]["members_part"]


def renders(token: str, value: float) -> bool:
    t = token.replace(",", "")
    sci = "e" in t
    if sci:
        return float(t) * 0.5 < abs(value) < float(t) * 1.5
    places = len(t.split(".")[1]) if "." in t else 0
    target = float(t.lstrip("+"))
    if t.startswith("-"):
        return round(value, places) == target
    if t.startswith("+"):
        return round(value, places) == target and value > 0
    candidates = {round(value, places), round(abs(value), places)}
    if value != 0 and places == 0 and abs(value) < 1:  # a share printed as a count of 10,000
        candidates.add(round(value * 10_000))
    return target in candidates


NUMBER = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?(?:e[+-]?\d+)?")
unmatched = []
for n, line in enumerate(REPORT.read_text().splitlines(), 1):
    if line.startswith(("OMP_", "```")):
        continue
    for hit in NUMBER.finditer(line):
        token = hit.group()
        before = line[max(0, hit.start() - 1):hit.start()]
        if before.isalpha() or before in ("_", "/", "-"):
            continue
        if re.fullmatch(r"\d{1,2}", token) or token in ("2026", "10,000", "1e-4", "0.01", "1e-12"):
            continue
        sources = [k for k, v in values.items() if renders(token, v)]
        if sources:
            print(f"{n:>3} {token:>10}  {sources[0]}" + (f"  (+{len(sources) - 1} more)" if len(sources) > 1 else ""))
        else:
            unmatched.append((n, token, line.strip()[:110]))
print("\nunmatched, for a hand check:")
for n, token, text in unmatched:
    print(f"{n:>3} {token:>10}  {text}")
