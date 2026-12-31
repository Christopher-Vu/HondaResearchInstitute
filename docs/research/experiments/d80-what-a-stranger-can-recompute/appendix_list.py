"""List every numeric expression in the lettered appendices of the mock paper, in drawing order (D80).

Usage: python appendix_list.py            (prints one JSON object a line)
The list is built from main.tex alone. Which expressions count as our measurements is judged by hand,
in this order, by the rule in protocol.md; appendix-draw.jsonl holds those judgements.
"""

import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
LINES = (ROOT / "docs/mock-paper/neurips/main.tex").read_text().split("\n")
FIRST = next(i for i, t in enumerate(LINES) if t.startswith("\\section{Full comparison"))
LAST = next(i for i, t in enumerate(LINES) if t.startswith("\\section*{NeurIPS paper checklist}"))

NUMBER = r"([+\-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|[+\-]?\d+(?:\.\d+)?%?)"
BEFORE, AFTER = r"(?<![\w.~^/])", r"(?![\w~]|\.\d)"
SHAPES = [  # tried in this order; a character is used once
    ("estimate", BEFORE + NUMBER + rf"[\s,;(]*(?:points)?[\s,(]*\[\s*{NUMBER}\s*,\s*{NUMBER}\s*\]"),
    ("interval", rf"\[\s*{NUMBER}\s*,\s*{NUMBER}\s*\]"),
    ("range", BEFORE + NUMBER + " to " + NUMBER + " of " + NUMBER + AFTER),
    ("of", BEFORE + NUMBER + r"(?: of (?:the |its |their |behaviour's |all )?| / )" + NUMBER + AFTER),
    ("range", BEFORE + NUMBER + " to " + NUMBER + AFTER),
    ("single", BEFORE + NUMBER + AFTER),
]
NAMES = [  # dates and names that hold digits
    r"\b20\d\d-\d\d-\d\d\b", r"\b\d\d:\d\d\b", r"\bH\d+b?\b", r"\bD\d+\b", r"\br\d+\b", r"\b[mj]\d+\b",
    r"\b[AB]\d+\b", r"\b[Ss]eeds? \d+(?:(?:,| and| to| or|, and) \d+)*", r"\bparts? \d(?:(?:,| and| to) \d)*",
    r"\blayer \d+", r"[Tt]op-?\d+", r"PlanT ?2\.0", r"Leaderboard ?2\.0", r"Opus ?5\.5", r"\[95%\]",
    r"[Nn]ull ?\d", r"\bTown\d+", r"DINOv2", r"10\^\{-\d\}", r"Bench2Drive|Fail2Drive", r"\\\w+",
]
DROPPED = (r"\\(?:citep|citet|ref|label|code|setlength|includegraphics|cmidrule|begin|end|resizebox|vspace)"
           r"(?:\[[^\]]*\])?(?:\([^)]*\))?(?:\{(?:[^{}]|\{[^{}]*\})*\})*")


def plain(line: str) -> str:
    """One source line without comments, layout commands and mathematical markup."""
    if line.lstrip().startswith("%"):
        return ""
    line = re.split(r"(?<!\\)%", line)[0]
    for old, new in [("\\%", "%"), ("{,}", ","), ("$-$", "-"), ("~", " "), ("\\,", " "), ("\\$", "USD ")]:
        line = line.replace(old, new)
    line = re.sub(r"\\d?ci[ab]?\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}", r"\1 [\2, \3]", line)
    line = re.sub(r"\\multicolumn\{\d+\}\{[^{}]*(?:\{\})?[^{}]*\}", " ", line)
    line = re.sub(r"\\code\{([a-z-]+)\}", r"\1", line)
    line = re.sub(DROPPED, " ", line)
    line = re.sub(r"\\textsuperscript\{[^}]*\}|\\\\\[[^\]]*\]", " ", line)
    for _ in range(2):
        line = re.sub(r"\\(?:mathbf|boldsymbol|emph|textbf|mbox)\{([^{}]*)\}", r"\1", line)
    return line.replace("$", "").replace("---", " ").replace("--", " to ")


def expressions() -> list[dict]:
    text, at = "", []
    for number in range(FIRST, LAST):
        piece = plain(LINES[number]) + " "
        text += piece
        at += [number + 1] * len(piece)
    masked = text
    for name in NAMES:
        masked = re.sub(name, lambda m: "~" * len(m.group(0)), masked)
    found, used = [], [False] * len(masked)
    for shape, pattern in SHAPES:
        for m in re.finditer(pattern, masked):
            if any(used[m.start():m.end()]):
                continue
            used[m.start():m.end()] = [True] * (m.end() - m.start())
            context = text[max(0, m.start() - 90):m.start()] + "<<" + text[m.start():m.end()] + ">>" + text[m.end():m.end() + 70]
            found.append((m.start(), {"line": at[m.start()], "shape": shape, "values": list(m.groups()),
                                      "context": re.sub(r"\s+", " ", context)}))
    return [entry for _, entry in sorted(found, key=lambda pair: pair[0])]


if __name__ == "__main__":
    entries = expressions()
    order = np.random.default_rng([80, 1]).permutation(len(entries))
    for turn, index in enumerate(order, 1):
        print(json.dumps({"turn": turn, "index": int(index), "of": len(entries), **entries[index]}))
