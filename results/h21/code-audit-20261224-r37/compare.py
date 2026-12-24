"""Audit r37: the independent scores (score.json, "h27" draw stream) against every stored H28 file and every number
results/h28/report.md prints. A cell off by more than 0.002 is a finding; printed numbers are compared after rounding.

    python results/h21/code-audit-20261224-r37/compare.py > results/h21/code-audit-20261224-r37/compare.txt
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
H28 = REPO / "results/h28"
MINE = json.loads((Path(__file__).with_name("score.json")).read_text())["h27"]
TOL = 0.002
rows = []


def triple(cell: dict) -> list[float]:
    return [cell["delta"], *cell["interval"]]


def add(label: str, mine: list[float], theirs: list[float], printed: bool = False) -> None:
    off = max(abs(a - b) for a, b in zip(mine, theirs))
    tol = TOL + (0.0005 if printed else 0.0)
    rows.append((label, mine, theirs, off, "ok" if off <= tol else "FINDING"))


def stored() -> None:
    for pool in MINE:
        for tag, folder in (("r1", H28), ("r2", H28 / "round2")):
            read = json.loads((folder / f"read-{pool}.json").read_text())
            cap, b3 = read["rows"]["caption"], read["rows"]["B3_behaviour"]
            add(f"{tag} {pool} caption score (read)", [MINE[pool]["scores"][tag]], [cap["rank_averaged"]])
            add(f"{tag} {pool} B3-behaviour score (read)", [MINE[pool]["scores"]["B3_behaviour"]], [b3["rank_averaged"]])
            add(f"{tag} {pool} caption - B3-behaviour (read)", triple(MINE[pool]["caption_minus_B3_behaviour"][tag]),
                triple(cap["minus_B3_behaviour"]))
            rows.append((f"{tag} {pool} word (read)", MINE[pool]["caption_minus_B3_behaviour"][tag]["word"], read["result"], 0.0,
                         "ok" if MINE[pool]["caption_minus_B3_behaviour"][tag]["word"] == read["result"] else "FINDING"))
            for unit, cell in read["without_unit"].items():
                add(f"{tag} {pool} without {unit} (read)", triple(MINE[pool]["without_unit"][f"{tag}:{unit}"]), triple(cell))
            if tag == "r1":
                for rival, cell in read["caption_minus"].items():
                    if rival != "B3_behaviour":
                        add(f"r1 {pool} caption - {rival} (read)", triple(MINE[pool]["r1_minus"][rival]), triple(cell))
            free = json.loads((folder / f"order-free-{pool}.json").read_text())["top10"]["rows"]["caption"]
            add(f"{tag} {pool} order-free caption score", [MINE[pool]["order_free"][tag]["score"]], [free["score"]])
            add(f"{tag} {pool} order-free caption - B3-behaviour", triple(MINE[pool]["order_free"][tag]["minus_B3_behaviour"]),
                triple(free["minus_B3_behaviour"]))
            add(f"{tag} {pool} order-free caption - m23", triple(MINE[pool]["order_free"][tag]["minus_m23"]), triple(free["minus_m23"]))
    both = json.loads((H28 / "round2/read-both-s27-31.json").read_text())["rows"]["caption"]["minus_B3_behaviour"]
    add("both s27-31 caption - B3-behaviour (read)", triple(MINE["s27-31"]["caption_minus_B3_behaviour"]["both"]), triple(both))
    check = json.loads((H28 / "check.json").read_text())["pools"]
    for pool in MINE:
        for tag, row in (("r1", "caption"), ("r2", "caption_round2")):
            orders = check[pool]["orders"][row]
            mine = MINE[pool]["orders_point"][tag]
            add(f"{tag} {pool} random order (check.json)", [mine["random_order"]], [orders["random_order"][0]], True)
            add(f"{tag} {pool} best order (check.json)", [mine["best_order"]], [orders["best_order"]], True)
            add(f"{tag} {pool} order-free (check.json)", [mine["order_free"]], [orders["order_free"][0]], True)
        if "F2D_Animals" in MINE[pool]["units"]:
            for tag, row in (("r1", "caption"), ("r2", "caption_round2")):
                add(f"{tag} {pool} order-free without Animals (check.json)",
                    triple(MINE[pool]["order_free"][f"{tag}:without_Animals"]),
                    check[pool]["order_free_minus_behaviour_without_unit"][row]["F2D_Animals"], True)


PRINTED = [  # (report.md line, label, pool, key path into MINE[pool], printed triple)
    (4, "primary lead", "s27-31", ("caption_minus_B3_behaviour", "r1"), [0.021, -0.027, 0.062]),
    (15, "main table primary", "s27-31", ("caption_minus_B3_behaviour", "r1"), [0.021, -0.027, 0.062]),
    (16, "main table s27-29", "s27-29", ("caption_minus_B3_behaviour", "r1"), [0.051, -0.061, 0.121]),
    (17, "main table s30-31", "s30-31", ("caption_minus_B3_behaviour", "r1"), [0.056, 0.013, 0.111]),
    (21, "minus B3-infraction", "s27-31", ("r1_minus", "B3_infraction"), [0.000, -0.038, 0.036]),
    (21, "minus m23", "s27-31", ("r1_minus", "m23"), [-0.048, -0.108, 0.021]),
    (21, "minus query-mean", "s27-31", ("r1_minus", "query-mean"), [-0.027, -0.083, 0.027]),
    (22, "without CustomObstacles", "s27-31", ("without_unit", "r1:F2D_CustomObstacles"), [-0.010, -0.068, 0.043]),
    (23, "without FullyBlocked", "s27-31", ("without_unit", "r1:F2D_FullyBlocked"), [0.002, -0.034, 0.053]),
    (24, "s30-31 without CustomObstacles", "s30-31", ("without_unit", "r1:F2D_CustomObstacles"), [0.012, -0.031, 0.076]),
    (24, "s30-31 without FullyBlocked", "s30-31", ("without_unit", "r1:F2D_FullyBlocked"), [0.054, -0.002, 0.119]),
    (30, "round 2 primary", "s27-31", ("caption_minus_B3_behaviour", "r2"), [0.023, -0.014, 0.067]),
    (31, "round 2 s27-29", "s27-29", ("caption_minus_B3_behaviour", "r2"), [0.045, -0.067, 0.112]),
    (32, "round 2 s30-31", "s30-31", ("caption_minus_B3_behaviour", "r2"), [0.046, 0.002, 0.101]),
    (34, "12-run median", "s27-31", ("caption_minus_B3_behaviour", "both"), [0.022, -0.021, 0.064]),
    (48, "order-free primary", "s27-31", ("order_free", "r1", "minus_B3_behaviour"), [0.106, 0.033, 0.174]),
    (48, "order-free primary r2", "s27-31", ("order_free", "r2", "minus_B3_behaviour"), [0.093, 0.033, 0.162]),
    (49, "order-free s27-29", "s27-29", ("order_free", "r1", "minus_B3_behaviour"), [0.053, -0.102, 0.141]),
    (49, "order-free s27-29 r2", "s27-29", ("order_free", "r2", "minus_B3_behaviour"), [0.049, -0.073, 0.143]),
    (50, "order-free s30-31", "s30-31", ("order_free", "r1", "minus_B3_behaviour"), [0.118, 0.047, 0.218]),
    (50, "order-free s30-31 r2", "s30-31", ("order_free", "r2", "minus_B3_behaviour"), [0.103, 0.031, 0.202]),
    (52, "order-free minus m23", "s27-31", ("order_free", "r1", "minus_m23"), [0.027, -0.078, 0.126]),
    (53, "order-free without Animals", "s27-31", ("order_free", "r1:without_Animals"), [0.069, -0.009, 0.131]),
    (53, "order-free without Animals r2", "s27-31", ("order_free", "r2:without_Animals"), [0.053, -0.005, 0.110]),
]
PRINTED_SCORES = [(15, "s27-31", "r1", 0.167), (15, "s27-31", "B3_behaviour", 0.147), (16, "s27-29", "r1", 0.200),
                  (16, "s27-29", "B3_behaviour", 0.150), (17, "s30-31", "r1", 0.228), (17, "s30-31", "B3_behaviour", 0.172),
                  (59, "s27-31", "r1", 0.167), (60, "s27-31", "r2", 0.170), (61, "s27-29", "r1", 0.200), (62, "s30-31", "r1", 0.228)]
PRINTED_ORDERS = [(59, "s27-31", "r1", 0.182, 0.257, 0.297), (60, "s27-31", "r2", 0.172, 0.246, 0.283),
                  (61, "s27-29", "r1", 0.160, 0.234, 0.255), (62, "s30-31", "r1", 0.218, 0.308, 0.343)]


def printed() -> None:
    for line, label, pool, path, numbers in PRINTED:
        cell = MINE[pool]
        for key in path:
            cell = cell[key]
        add(f"report.md:{line} {label}", [round(x, 3) for x in triple(cell)], numbers, True)
    for line, pool, row, value in PRINTED_SCORES:
        add(f"report.md:{line} {pool} {row} score", [round(MINE[pool]["scores"][row], 3)], [value], True)
    for line, pool, tag, random, best, free in PRINTED_ORDERS:
        mine = MINE[pool]["orders_point"][tag]
        add(f"report.md:{line} {pool} {tag} random, best, order-free",
            [round(mine["random_order"], 3), round(mine["best_order"], 3), round(mine["order_free"], 3)], [random, best, free], True)
    primary, ranked = MINE["s27-31"]["orders_point"]["r1"], MINE["s27-31"]["scores"]["r1"]
    add("report.md:66 locked to order-free, out of reach, best-order gain",
        [round(primary["order_free"] - ranked, 3), round(primary["order_free"] - primary["best_order"], 3),
         round(primary["best_order"] - ranked, 3)], [0.129, 0.040, 0.090], True)


if __name__ == "__main__":
    stored()
    printed()
    for label, mine, theirs, off, verdict in rows:
        print(f"{verdict:8s} {off:.4f}  {label}: mine {mine} stored/printed {theirs}")
    print(f"{len(rows)} cells, {sum(r[4] != 'ok' for r in rows)} off by more than {TOL}, "
          f"largest difference {max(r[3] for r in rows):.4f}")
