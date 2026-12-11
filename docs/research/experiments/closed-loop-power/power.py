"""Power of the closed-loop H1 test (docs/prereg-closed-loop.md §7) as a function of eval seeds, from base outcomes.

Reads only the base model's (A0's) outcomes in its discovery pool, never a fine-tuned model's. For each targeted route
the base failure rate is drawn from a Jeffreys Beta posterior on its pool rollouts. A fine-tuned arm that removes a
share `reduction` of the base failures is simulated on fresh seeds, paired with A0 on (route, seed), and tested as the
pre-registration tests it: one-sided route-cluster bootstrap of the mean paired difference in failure rate.

Two things the base outcomes cannot tell are varied. `rho` is how strongly the arm's and the base's outcomes on the same
(route, seed) move together (a Gaussian copula; 0 is independent). `spread` is how the reduction falls on routes:
`even` cuts every route's rate by the same share, `half` cuts a random half of the routes by twice the share (at most
all of it) and leaves the rest unchanged, so the mean reduction stays close to the stated one.

With --comparator R (round 2), the baseline of the test is not A0 but another fine-tuned arm that removes a share R
of the base failures evenly (the hazard or generic arm), so `reduction` is the tested arm's share and the test is
arm-vs-arm. --reductions overrides the grid of tested shares.

  python power.py --routes routes.jsonl --targeted targeted-T.txt [--seeds 5 10 15 20 30] [--output power.json]
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from scipy.stats import norm

REDUCTIONS = (0.1, 0.2, 0.3, 0.5)
ALPHAS = (0.05, 0.025)
RHOS = (0.0, 0.5)
SPREADS = ("even", "half")


def route_number(record_id: str) -> int | None:
    """Pool ids are <seed:3><kind:2><route:3>; kind 01 is a generalisation route, whose file is <1000 + route>.xml."""
    match = re.fullmatch(r"\d{3}01(\d{3})", record_id)
    return 1000 + int(match.group(1)) if match else None


def targeted_numbers(path: Path) -> list[int]:
    return [int(re.search(r"_(\d+)\.xml$", line).group(1)) for line in path.read_text().split() if line.strip()]


def base_counts(routes_jsonl: Path, numbers: list[int]) -> dict[int, tuple[int, int]]:
    """Failing and scored rollouts per targeted route. A record without `success` (skipped, lost) is not scored."""
    counts = {n: [0, 0] for n in numbers}
    for line in routes_jsonl.read_text().splitlines():
        record = json.loads(line)
        number = route_number(str(record.get("id", "")))
        if number in counts and "success" in record and not record.get("scenario_skipped"):
            counts[number][0] += not record["success"]
            counts[number][1] += 1
    return {n: (f, t) for n, (f, t) in counts.items()}


def one_sided_p(differences: np.ndarray, rng: np.random.Generator, draws: int) -> float:
    """Route-cluster bootstrap: resample routes (rows) with all their seeds; p = share of draws with mean <= 0."""
    route_means = differences.mean(axis=1)
    picks = rng.integers(0, len(route_means), size=(draws, len(route_means)))
    return float((route_means[picks].mean(axis=1) <= 0).mean())


def arm_rates(base_rate: np.ndarray, reduction: float, spread: str, rng: np.random.Generator) -> np.ndarray:
    if spread == "even":
        return base_rate * (1 - reduction)
    helped = rng.permutation(len(base_rate)) < len(base_rate) // 2
    return np.where(helped, base_rate * (1 - min(1.0, 2 * reduction)), base_rate)


def simulate(fails: np.ndarray, totals: np.ndarray, seeds: int, reduction: float, rho: float, spread: str,
             rng: np.random.Generator, draws: int, comparator: float = 0.0) -> float:
    base_rate = rng.beta(fails + 0.5, totals - fails + 0.5) * (1 - comparator)
    shape = (len(base_rate), seeds)
    z_base = rng.standard_normal(shape)
    z_arm = rho * z_base + np.sqrt(1 - rho ** 2) * rng.standard_normal(shape)
    base = norm.cdf(z_base) < base_rate[:, None]
    arm_share = (reduction - comparator) / (1 - comparator)  # the arm's cut, relative to the comparator's rates
    arm = norm.cdf(z_arm) < arm_rates(base_rate, arm_share, spread, rng)[:, None]
    return one_sided_p(base.astype(float) - arm, rng, draws)


def power_table(fails, totals, seeds_list, sims, draws, seed, comparator=0.0, reductions=REDUCTIONS) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows = []
    for rho in RHOS:
        for spread in SPREADS:
            for reduction in reductions:
                for seeds in seeds_list:
                    p = np.array([simulate(fails, totals, seeds, reduction, rho, spread, rng, draws, comparator)
                                  for _ in range(sims)])
                    rows.append({"rho": rho, "spread": spread, "reduction": reduction, "comparator": comparator,
                                 "seeds": seeds,
                                 **{f"power_at_{a}": float((p < a).mean()) for a in ALPHAS}})
    return rows


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--routes", type=Path, required=True)
    parser.add_argument("--targeted", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=[5, 10, 15, 20, 30])
    parser.add_argument("--sims", type=int, default=400)
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--comparator", type=float, default=0.0)
    parser.add_argument("--reductions", type=float, nargs="+", default=list(REDUCTIONS))
    args = parser.parse_args(argv)
    counts = base_counts(args.routes, targeted_numbers(args.targeted))
    missing = [n for n, (_, t) in counts.items() if t == 0]
    if missing:
        raise SystemExit(f"no scored pool rollout for routes {missing}")
    fails = np.array([f for f, _ in counts.values()], dtype=float)
    totals = np.array([t for _, t in counts.values()], dtype=float)
    report = {"routes": len(counts), "pool_rollouts": int(totals.sum()), "pool_failures": int(fails.sum()),
              "pool_failure_rate": float(fails.sum() / totals.sum()),
              "per_route": {str(n): {"failed": f, "scored": t} for n, (f, t) in counts.items()},
              "sims": args.sims, "draws": args.draws, "seed": args.seed,
              "power": power_table(fails, totals, args.seeds, args.sims, args.draws, args.seed, args.comparator,
                                  args.reductions)}
    text = json.dumps(report, indent=1)
    if args.output:
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
