"""Mock-paper figures, drawn only from numbers already in the repo.

Every cell is copied as the exact string the source prints, and the script refuses to draw if a string is
missing from its source line. Run from anywhere:

    python docs/mock-paper/figures/make_figures.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TABLE = REPO / "docs/research/comparison-table.md"
CHANCE = REPO / "results/h21/chance-floor/chance.json"
CHANCE_REPORT = REPO / "results/h21/chance-floor/report.md"
SCORE_P = REPO / "results/closed-loop/score-P.json"
SCORE_T = REPO / "results/closed-loop/score-T.json"
SITE_DATA = REPO / "dashboard/src/data/transfer.json"
POSTER = REPO / "poster"
H27_READ = REPO / "results/h27/read.json"

ACCENT = "#0a7d94"
INK = "#1d2433"
MUTED = "#8a93a6"
FAINT = "#d5d9e2"

ROWS = ["caption", "query-mean", "img-mean", "m23", "m40", "B3-infraction", "B7-pool"]
TABLE_KEYS = {"caption": "**caption**", "query-mean": "`query-mean`", "img-mean": "`img-mean`", "m23": "m23",
              "m40": "m40", "B3-infraction": "B3-infraction", "B7-pool": "B7-pool"}

# Row minus B3-behaviour, primary units, as printed. SimLingo and TF++ come from the interim table (their outcomes
# were read before scoring); UniAD and pooled from the final read.
FOREST = {
    "SimLingo": ["+0.038 [0.006, 0.077]", "+0.026 [−0.023, 0.089]", "−0.010 [−0.033, 0.030]", "+0.019 [−0.036, 0.089]",
                 "+0.023 [−0.049, 0.097]", "+0.016 [−0.011, 0.051]", "−0.055 [−0.106, 0.001]"],
    "TF++": ["+0.103 [0.033, 0.143]", "−0.019 [−0.052, −0.004]", "−0.002 [−0.046, 0.038]", "−0.003 [−0.042, 0.032]",
             "−0.020 [−0.055, −0.005]", "+0.040 [0.013, 0.076]", "−0.044 [−0.086, −0.019]"],
    "UniAD (blind)": ["+0.048 [0.010, 0.114]", "+0.049 [−0.006, 0.138]", "+0.040 [−0.019, 0.160]",
                      "−0.009 [−0.025, −0.002]", "−0.002 [−0.012, 0.003]", "+0.015 [0.002, 0.042]",
                      "−0.016 [−0.045, 0.005]"],
    "Pooled": ["+0.065 [0.030, 0.095]", "+0.010 [−0.019, 0.039]", "−0.005 [−0.026, 0.025]", "+0.002 [−0.030, 0.036]",
               "−0.000 [−0.038, 0.033]", "+0.023 [0.005, 0.046]", "−0.042 [−0.071, −0.018]"],
}

# Absolute primary-unit scores. SimLingo: chance-floor report section A; UniAD: report section C.
ABSOLUTE = {
    "SimLingo": {"caption": "0.169", "query-mean": "0.157", "img-mean": "0.121", "m23": "0.150", "m40": "0.154",
                 "B3-infraction": "0.147", "B7-pool": "0.076", "B3-behaviour": "0.131"},
    "UniAD": {"caption": "0.077", "query-mean": "0.078", "img-mean": "0.069", "m23": "0.020", "m40": "0.027",
              "B3-infraction": "0.044", "B7-pool": "0.013", "B3-behaviour": "0.029"},
}

NUMBER = re.compile(r"[+−-]?\d+\.\d+")


def as_float(text: str) -> float:
    return float(text.replace("−", "-"))


def parse_cell(cell: str) -> tuple[float, float, float]:
    estimate, low, high = (as_float(x) for x in NUMBER.findall(cell))
    return estimate, low, high


def require_in_table() -> None:
    lines = TABLE.read_text().splitlines()
    final = [line for line in lines[:20] if line.startswith("| ")]
    interim_start = next(i for i, line in enumerate(lines) if line.startswith("## Primary units"))
    interim = [line for line in lines[interim_start:interim_start + 20] if line.startswith("| ")]
    for i, row in enumerate(ROWS):
        key = TABLE_KEYS[row]
        final_line = next(line for line in final if line.split("|")[1].strip().startswith(key))
        interim_line = next(line for line in interim if line.split("|")[1].strip().startswith(key))
        cells = [c.strip() for c in final_line.split("|")[1:-1]]
        for model, column in (("UniAD (blind)", 1), ("Pooled", 4)):
            assert FOREST[model][i].replace("**", "") == cells[column].replace("**", ""), (row, model, cells[column])
        for model in ("SimLingo", "TF++"):
            assert FOREST[model][i] in interim_line.replace("**", ""), (row, model)


def require_absolutes() -> None:
    report = CHANCE_REPORT.read_text()
    section_a = report[report.index("## A. SimLingo"):report.index("## B.")]
    section_c = report[report.index("## C. UniAD"):]
    for row, value in ABSOLUTE["SimLingo"].items():
        name = f"`{row}`" if row in ("query-mean", "img-mean") else row
        assert re.search(rf"\| {re.escape(name)}[^|]*\| {value} \|", section_a), ("SimLingo", row)
    for row, value in ABSOLUTE["UniAD"].items():
        name = f"`{row}`" if row in ("query-mean", "img-mean") else row
        assert re.search(rf"\| {re.escape(name)} \| [^|]+ \| {value} \|", section_c), ("UniAD", row)


def save(fig, name: str) -> None:
    fig.savefig(HERE / f"{name}.pdf")
    fig.savefig(POSTER / f"{name}.svg")


def style() -> None:
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral"], "mathtext.fontset": "stix", "font.size": 8.5,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "svg.fonttype": "none",
    })


def row_color(row: str) -> str:
    return ACCENT if row == "caption" else INK


def random_floors() -> dict[str, float]:
    floors = json.loads(CHANCE.read_text())
    return {"SimLingo": floors["simlingo"]["null2"]["best_size_mean"],
            "UniAD": floors["uniad"]["null2"]["best_size_mean"]}


def forest() -> None:
    floor = random_floors()  # TF++ and the pooled score have none
    fig, axes = plt.subplots(1, 4, figsize=(6.75, 2.35), sharey=True)
    for ax, (model, cells) in zip(axes, FOREST.items()):
        ax.axvline(0, color=MUTED, lw=0.6, zorder=0)
        for y, (row, cell) in enumerate(zip(ROWS, cells)):
            estimate, low, high = parse_cell(cell)
            excludes_zero = low > 0 or high < 0
            color = row_color(row)
            ax.plot([low, high], [y, y], color=color, lw=1.1, solid_capstyle="butt")
            ax.plot(estimate, y, "o", ms=3.6, color=color, mfc=color if excludes_zero else "white", mew=1.0)
        name = model.removesuffix(" (blind)")
        if name in floor:
            ax.plot(floor[name] - as_float(ABSOLUTE[name]["B3-behaviour"]), len(ROWS), "^", ms=4, color=INK, mew=0)
        ax.set_title(model, fontsize=9, color=INK)
        ax.set_xlim(-0.12, 0.17)
        ax.set_xticks([-0.1, 0, 0.1])
        ax.tick_params(length=2.5)
    axes[0].set_yticks(range(len(ROWS) + 1), ROWS + ["random groups"])
    axes[0].invert_yaxis()
    for ax in axes:
        ax.spines["left"].set_visible(ax is axes[0])
        if ax is not axes[0]:
            ax.tick_params(left=False)
    fig.supxlabel("Score minus B3-behaviour (95% pair-bootstrap interval)", fontsize=8.5, y=-0.04)
    save(fig, "fig-forest")
    plt.close(fig)


def spread_labels(ends: dict[str, float], gap: float) -> dict[str, float]:
    placed: dict[str, float] = {}
    previous = float("-inf")
    for row, y in sorted(ends.items(), key=lambda item: item[1]):
        placed[row] = max(y, previous + gap)
        previous = placed[row]
    return placed


def transfer() -> dict[str, tuple[float, float]]:
    floor = random_floors()
    fig, ax = plt.subplots(figsize=(3.25, 2.6))
    ax.plot([-0.08, 1], [1, 1], color=MUTED, lw=0.6, ls=(0, (3, 2)), zorder=0)
    tuned = {"m23", "m40"}
    rows = ROWS + ["B3-behaviour"]
    ends = {row: as_float(ABSOLUTE["UniAD"][row]) / floor["UniAD"] for row in rows}
    for row in rows:
        left = as_float(ABSOLUTE["SimLingo"][row]) / floor["SimLingo"]
        color = ACCENT if row == "caption" else (INK if row in tuned else MUTED)
        width = 1.6 if row in tuned or row == "caption" else 0.9
        ax.plot([0, 1], [left, ends[row]], "-o", color=color, lw=width, ms=3)
    for row, y in spread_labels(ends, gap=0.21).items():
        ax.text(1.05, y, row, va="center", fontsize=10, color=row_color(row))
    ax.set_xlim(-0.08, 1.55)
    ax.set_xticks([0, 1], ["SimLingo\n(search pool)", "UniAD\n(blind)"])
    ax.set_ylabel("Score relative to random groups")
    ax.set_ylim(0, 3)
    ax.set_yticks([0, 1, 2, 3], ["0", "random", "2×", "3×"])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    save(fig, "fig-transfer")
    plt.close(fig)
    return {row: (as_float(ABSOLUTE["SimLingo"][row]) / floor["SimLingo"],
                  as_float(ABSOLUTE["UniAD"][row]) / floor["UniAD"]) for row in ROWS + ["B3-behaviour"]}


def closed_loop() -> str:
    lanes = [("PlanT 2.0", SCORE_P, "o")] + ([("TF++", SCORE_T, "s")] if SCORE_T.exists() else [])
    names = {"A0": "Released", "A1": "Generic data", "A2": "Caption-targeted", "A3": "Hazard-targeted"}
    labels = ["Caption-targeted", "Hazard-targeted", "Generic data"]
    fig, ax = plt.subplots(figsize=(3.25, 1.5))
    ax.axvline(0, color=MUTED, lw=0.6, zorder=0)
    offsets = [0.0] if len(lanes) == 1 else [-0.16, 0.16]
    lines, bounds = [], [-8.0, 14.0]
    for (lane, path, marker), dy in zip(lanes, offsets):
        score = json.loads(path.read_text())
        results = [score["H1"], score["descriptive"]["A3_vs_A0"], score["descriptive"]["A1_vs_A0"]]
        for y, (name, result) in enumerate(zip(labels, results)):
            low, high = result["ci95"]
            bounds = [min(bounds[0], low - 1), max(bounds[1], high + 1)]
            color = ACCENT if name == "Caption-targeted" else INK
            ax.plot([low, high], [y + dy, y + dy], color=color, lw=1.1, solid_capstyle="butt")
            ax.plot(result["estimate"], y + dy, marker, ms=3.6, color=color, mfc="white", mew=1.0)
        rates = ", ".join(f"{names[a]} {100 * score['arms'][a]['failure_rate']:.1f}%" for a in names)
        lines.append(f"{lane}: {rates}")
    ax.set_yticks(range(3), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Fewer failures than released (points, 95% CI)")
    ax.set_xlim(*bounds)
    if len(lanes) > 1:
        handles = [plt.Line2D([], [], ls="", marker=m, ms=3.6, color=INK, mfc="white", mew=1.0, label=lane)
                   for lane, _, m in lanes]
        ax.legend(handles=handles, frameon=False, fontsize=8.5, loc="lower right", bbox_to_anchor=(1, 1), ncol=2,
                  handletextpad=0.3)
    save(fig, "fig-closed-loop")
    plt.close(fig)
    return "\n".join(lines)


KIND = {"caption": "caption", "query-mean": "window-mean", "img-mean": "window-mean", "m23": "search", "m40": "search",
        "B3-infraction": "baseline", "B7-pool": "baseline", "B3-behaviour": "baseline"}


def site_data(ratios: dict[str, tuple[float, float]]) -> None:
    floors = json.loads(CHANCE.read_text())
    rows = [{"id": row, "kind": KIND[row], "simlingo": as_float(ABSOLUTE["SimLingo"][row]),
             "uniad": as_float(ABSOLUTE["UniAD"][row]), "simlingoRatio": round(left, 3), "uniadRatio": round(right, 3)}
            for row, (left, right) in ratios.items()]
    data = {"label": "post hoc, not pre-registered",
            "source": "results/h21/chance-floor/report.md sections A and C; floors from chance.json null2",
            "floors": {"simlingo": round(floors["simlingo"]["null2"]["best_size_mean"], 4),
                       "uniad": round(floors["uniad"]["null2"]["best_size_mean"], 4)},
            "rows": rows}
    if H27_READ.exists():
        h27 = json.loads(H27_READ.read_text())
        data["freshSeeds"] = {"source": "results/h27/read.json", "result": h27["result"], "routes": h27["routes"],
                              "ratios": {k: round(v, 3) for k, v in h27["ratios"].items()}}
    written_by_hand = json.loads(SITE_DATA.read_text())  # blocks for later fresh-seed reads that this script does not know
    SITE_DATA.write_text(json.dumps(written_by_hand | data, indent=2) + "\n")


def main() -> None:
    require_in_table()
    require_absolutes()
    style()
    forest()
    ratios = transfer()
    rates = closed_loop()
    site_data(ratios)
    for row, (left, right) in ratios.items():
        print(f"{row:14s} SimLingo {left:.2f}x  UniAD {right:.2f}x")
    print(rates)


if __name__ == "__main__":
    main()
