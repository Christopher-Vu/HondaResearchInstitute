"""Post hoc, not pre-registered: the paper figure of UniAD's scores against the chance floors in chance.json.

Reads chance.json only and writes plain TikZ (no pgfplots), x in score units:

    python results/h21/chance-floor/figure.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
X_MAX = 0.14
X_TICKS = [round(0.02 * i, 2) for i in range(8)]
X_UNIT_CM = 62
ROW_PITCH = 0.45
PANEL_GAP = 0.55
TITLE_GAP = 0.5
CODE_ROWS = {"caption", "query-mean", "img-mean"}
UNIT_PANELS = {"F2D_PedestriansOnRoad": "PedestriansOnRoad", "F2D_RightConstruction": "RightConstruction"}

CAPTION = (
    r"Blind-model scores against random groups (post hoc). Each dot is a row's score on UniAD. Panel A shows the "
    r"mean over the two primary units. Panels B and C show one unit each, for the four rows whose per-unit scores "
    r"the read prints to two decimals; the bar through each of those dots spans that rounding. At every group "
    r"size, at least 97.5\% of random draws score inside the grey band. The solid line is the chance floor, which "
    r"is the highest mean score over group sizes. The dashed line is the score that at most $0.05/16$ of draws "
    r"reach at the group size that favours chance most, where 16 is the number of dots.")

STYLES = rf"""    x={X_UNIT_CM}cm, y=1cm,
    row/.style={{anchor=east, inner sep=0pt, xshift=-2mm}},
    guide/.style={{draw=black!25, very thin, densely dotted}},
    band/.style={{fill=black!12}},
    floor/.style={{draw=black!75, line width=0.5pt}},
    threshold/.style={{draw=black, line width=0.5pt, dash pattern=on 2pt off 1.5pt}},
    dot/.style={{fill=black}},
    rounding/.style={{draw=black, line width=0.5pt}},
    axis/.style={{draw=black!70, line width=0.4pt}},
    keytext/.style={{anchor=west, inner sep=0pt}},"""


def row_label(name: str) -> str:
    return rf"\code{{{name}}}" if name in CODE_ROWS else name


def x(value: float) -> str:
    if not 0 <= value <= X_MAX:
        raise ValueError(f"{value} is outside the axis range 0 to {X_MAX}")
    return f"{value:.4f}"


def panels(report: dict) -> list[dict]:
    """Panel A from the two-unit null 2, panels B and C from each unit's own null 2."""
    uniad = report["uniad"]
    table = sorted(uniad["table_rows"].items(), key=lambda item: item[1]["line"])
    joint = uniad["null2_joint_tail"]
    out = [{"key": "A", "name": "Two primary units, mean", "band": joint["p97.5_max"],
            "floor": joint["best_size_mean"], "threshold": joint["bonferroni_threshold"],
            "rows": [(name, cell["score"], 0.0) for name, cell in table]}]
    for key, (unit, short) in zip("BC", UNIT_PANELS.items()):
        null2 = uniad["null2_per_unit"][unit]
        failing = uniad["synthetic_pool"]["units"][unit]
        out.append({"key": key, "name": f"{short} ({failing} failing routes)", "band": null2["p97.5_max"],
                    "floor": null2["best_size_mean"], "threshold": null2["bonferroni_threshold"],
                    "rows": [(row, scores[unit], null2["rounding"])
                             for row, scores in uniad["unit_scores"].items()]})
    return out


def tick_text(tick: float) -> str:
    return f"{tick:.2f}" if tick else "0"


def axis_ticks(y: float, labelled: bool) -> list[str]:
    lines = [rf"  \draw[axis] (0,{y:.2f}) -- ({x(X_MAX)},{y:.2f});"]
    for tick in X_TICKS:
        label = f" node[below, inner sep=2pt] {{{tick_text(tick)}}}" if labelled else ""
        lines.append(rf"  \draw[axis] ({x(tick)},{y:.2f}) -- ({x(tick)},{y - 0.08:.2f}){label};")
    return lines


def vertical(style: str, value: float, top: float, bottom: float) -> str:
    return rf"  \draw[{style}] ({x(value)},{top:.2f}) -- ({x(value)},{bottom:.2f});"


def panel_lines(panel: dict, top: float) -> tuple[list[str], float]:
    """One panel drawn downwards from `top`; returns its lines and the y of its baseline."""
    first = top - TITLE_GAP
    bottom = first - ROW_PITCH * (len(panel["rows"]) - 0.5)
    lines = [f"  % panel {panel['key']}",
             rf"  \node[anchor=base west, inner sep=0pt] at (0,{top - 0.12:.2f}) "
             rf"{{\textbf{{{panel['key']}}}\enspace {panel['name']}}};",
             rf"  \fill[band] (0,{first + ROW_PITCH / 2:.2f}) rectangle ({x(panel['band'])},{bottom:.2f});"]
    ys = [first - ROW_PITCH * i for i in range(len(panel["rows"]))]
    for (name, _, _), y in zip(panel["rows"], ys):
        lines.append(rf"  \draw[guide] (0,{y:.2f}) -- ({x(X_MAX)},{y:.2f});")
        lines.append(rf"  \node[row] at (0,{y:.2f}) {{{row_label(name)}}};")
    lines.append(vertical("floor", panel["floor"], first + ROW_PITCH / 2, bottom))
    lines.append(vertical("threshold", panel["threshold"], first + ROW_PITCH / 2, bottom))
    for (_, score, rounding), y in zip(panel["rows"], ys):
        if rounding:
            lines.append(rf"  \draw[rounding] ({x(score - rounding)},{y:.2f}) -- ({x(score + rounding)},{y:.2f});")
        lines.append(rf"  \fill[dot] ({x(score)},{y:.2f}) circle[radius=1.4pt];")
    return lines, bottom


def key_lines(y: float) -> list[str]:
    """Band swatch at the axis origin, then each entry placed after the previous text so none can overlap."""
    return ["  % key",
            rf"  \fill[band] (0,{y - 0.1:.2f}) rectangle ({x(0.006)},{y + 0.1:.2f});",
            rf"  \node[keytext] (key band) at ({x(0.008)},{y:.2f}) {{97.5\% of random draws}};",
            r"  \draw[floor] ([xshift=5mm]key band.east) ++(0,-1mm) -- ++(0,2mm);",
            r"  \node[keytext] (key floor) at ([xshift=6.5mm]key band.east) {chance floor};",
            r"  \draw[threshold] ([xshift=5mm]key floor.east) ++(0,-1mm) -- ++(0,2mm);",
            r"  \node[keytext] at ([xshift=6.5mm]key floor.east) {bar for 16 comparisons};"]


def render(report: dict) -> str:
    body, top = [], 0.0
    for panel in panels(report):
        lines, bottom = panel_lines(panel, top)
        body += lines + axis_ticks(bottom, labelled=panel["key"] == "C")
        top = bottom - PANEL_GAP
    body.append(rf"  \node[anchor=north] at ({x(X_MAX / 2)},{bottom - 0.55:.2f}) {{rank-averaged best match}};")
    body += key_lines(bottom - 1.2)
    return "\n".join([
        "% generated by results/h21/chance-floor/figure.py from chance.json; do not edit",
        f"% {report['label']}: the caption must say so",
        r"\begin{figure}[tbp]", r"\centering", r"\footnotesize", r"\begin{tikzpicture}[",
        STYLES, "  ]", *body, r"\end{tikzpicture}", rf"\caption{{{CAPTION}}}", r"\label{fig:chance}",
        r"\end{figure}", ""])


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--chance", type=Path, default=HERE / "chance.json")
    parser.add_argument("--output", type=Path, default=REPO / "docs/paper/fig-chance.tex")
    args = parser.parse_args(argv)
    args.output.write_text(render(json.loads(args.chance.read_text())))


if __name__ == "__main__":
    main()
