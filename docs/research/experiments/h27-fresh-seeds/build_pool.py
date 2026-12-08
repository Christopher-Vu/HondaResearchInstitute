"""Pool H27's fresh seeds 27 and 28 into one cache, frames file, window cache, routes and manifest.

H21b's pool builder (results/savio/f2d-h21b/pooled/build_pool.py, 2026-11-19) with four changes only: paths and seeds
come from arguments, the padded speed width is the widest seed's rather than H21b's fixed 1492, dtype checks compare
with the first seed rather than seed 24, and the manifest's pair drops the -sNN suffix (prereg A1), as the H21b
robustness rescores used. Stops without writing method inputs when a stated check fails.

    python build_pool.py --root REPO --src results/savio/f2d-h27 --seeds 27 28 --out-cache POOL --out-res RES
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ARGS = argparse.ArgumentParser()
ARGS.add_argument("--root", type=Path, required=True)
ARGS.add_argument("--src", type=Path, required=True)
ARGS.add_argument("--seeds", type=int, nargs="+", required=True)
ARGS.add_argument("--out-cache", type=Path, required=True)
ARGS.add_argument("--out-res", type=Path, required=True)
ARGS.add_argument("--manifest-pattern", default="configs/rollout/f2d-h27-s{seed}.manifest.json")
OPTS = ARGS.parse_args()
ROOT = OPTS.root
sys.path.insert(0, str(ROOT / "docs/research/experiments/f2d-dev-simlingo"))
from cache_pool import order_key  # noqa: E402

SEEDS = tuple(OPTS.seeds)
SRC = OPTS.src
OUT_CACHE = OPTS.out_cache
OUT_RES = OPTS.out_res
SEED_SUFFIX = re.compile(r"-s\d+$")
CACHE_ROUTE_KEYS = (
    "route_id", "meta", "ego_speed", "step", "all_tokens", "driving_queries", "vision_bridge",
)
FRAMES_ROUTE_KEYS = ("route_id", "meta", "ego_speed", "frames", "n_frames")
FRAMES_SHARED_KEYS = ("layers", "site")
MANIFESTS = tuple(ROOT / OPTS.manifest_pattern.format(seed=seed) for seed in SEEDS)

CHECKS: dict = {}


def fail(message: str) -> None:
    CHECKS["status"] = "FAILED"
    CHECKS["failure"] = message
    (OUT_CACHE / "checks.json").write_text(json.dumps(CHECKS, indent=1) + "\n")
    print(message, file=sys.stderr)
    raise SystemExit(1)


def load_npz(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as archive:
        return {key: archive[key].copy() for key in archive.files}


def classify(archive: dict[str, np.ndarray], n_routes: int) -> tuple[set[str], set[str]]:
    route, other = set(), set()
    for key, array in archive.items():
        if array.ndim >= 1 and array.shape[0] == n_routes:
            route.add(key)
        else:
            other.add(key)
    return route, other


def pad_right(array: np.ndarray, width: int) -> np.ndarray:
    if array.shape[1] == width:
        return array
    if array.shape[1] > width:
        fail(f"array width {array.shape[1]} exceeds {width}")
    return np.pad(array, ((0, 0), (0, width - array.shape[1])), constant_values=np.nan)


def reorder(archive: dict[str, np.ndarray], keys: tuple[str, ...]) -> dict[str, np.ndarray]:
    ids = [str(value) for value in archive["route_id"].tolist()]
    order = np.array(sorted(range(len(ids)), key=lambda i: order_key(ids[i])), dtype=np.int64)
    out = dict(archive)
    for key in keys:
        out[key] = archive[key][order]
    return out


def main() -> None:
    OUT_CACHE.mkdir(parents=True, exist_ok=True)
    OUT_RES.mkdir(parents=True, exist_ok=True)
    caches, frames = {}, {}
    for seed in SEEDS:
        caches[seed] = load_npz(SRC / f"s{seed}/cache.npz")
        frames[seed] = load_npz(SRC / f"s{seed}/frames.npz")

    layouts = []
    for seed in SEEDS:
        n_cache = caches[seed]["route_id"].shape[0]
        n_frames = frames[seed]["route_id"].shape[0]
        if n_cache != n_frames:
            fail(f"seed {seed}: cache routes {n_cache} != frames routes {n_frames}")
        cache_route, cache_other = classify(caches[seed], n_cache)
        frames_route, frames_other = classify(frames[seed], n_frames)
        if cache_route != set(CACHE_ROUTE_KEYS) or cache_other:
            fail(f"seed {seed}: cache keys route={sorted(cache_route)} other={sorted(cache_other)}")
        if frames_route != set(FRAMES_ROUTE_KEYS) or frames_other != set(FRAMES_SHARED_KEYS):
            fail(f"seed {seed}: frames keys route={sorted(frames_route)} other={sorted(frames_other)}")
        if not np.array_equal(caches[seed]["route_id"], frames[seed]["route_id"]):
            fail(f"seed {seed}: cache and frames route_id differ")
        if not np.array_equal(caches[seed]["meta"], frames[seed]["meta"]):
            fail(f"seed {seed}: cache and frames meta differ")
        for key, array in {**caches[seed], **frames[seed]}.items():
            layouts.append({
                "seed": seed,
                "key": key,
                "shape": list(array.shape),
                "dtype": str(array.dtype),
            })
        speed_w = caches[seed]["ego_speed"].shape[1]
        step_w = caches[seed]["step"].shape[1]
        if speed_w != step_w:
            fail(f"seed {seed}: ego_speed width {speed_w} != step width {step_w}")
        if caches[seed]["ego_speed"].dtype != np.float32 or caches[seed]["step"].dtype != np.float32:
            fail(f"seed {seed}: ego_speed/step dtype is not float32")
        if frames[seed]["ego_speed"].shape[1] != 50:
            fail(f"seed {seed}: frames ego_speed width {frames[seed]['ego_speed'].shape[1]} != 50")
    CHECKS["layouts"] = layouts

    shared = {}
    for key in FRAMES_SHARED_KEYS:
        values = [frames[seed][key] for seed in SEEDS]
        if not all(np.array_equal(values[0], value) for value in values[1:]):
            fail(f"frames {key} differs across seeds: {[value.tolist() for value in values]}")
        shared[key] = values[0]
    CHECKS["layers"] = [int(value) for value in shared["layers"].tolist()]
    CHECKS["site"] = str(shared["site"].item() if shared["site"].shape == () else shared["site"])

    widths = {seed: int(caches[seed]["ego_speed"].shape[1]) for seed in SEEDS}
    CHECKS["speed_widths"] = widths
    WIDTH = max(widths.values())

    pooled_cache = {
        key: np.concatenate([caches[seed][key] for seed in SEEDS], axis=0)
        for key in CACHE_ROUTE_KEYS
        if key not in ("ego_speed", "step")
    }
    pooled_cache["ego_speed"] = np.concatenate(
        [pad_right(caches[seed]["ego_speed"], WIDTH) for seed in SEEDS], axis=0
    )
    pooled_cache["step"] = np.concatenate(
        [pad_right(caches[seed]["step"], WIDTH) for seed in SEEDS], axis=0
    )
    pooled_frames = {
        key: np.concatenate([frames[seed][key] for seed in SEEDS], axis=0) for key in FRAMES_ROUTE_KEYS
    }
    pooled_frames["layers"] = shared["layers"]
    pooled_frames["site"] = shared["site"]

    for key in CACHE_ROUTE_KEYS:
        if key in ("route_id", "meta"):
            continue
        if pooled_cache[key].dtype != caches[SEEDS[0]][key].dtype:
            fail(f"cache {key} dtype changed from {caches[SEEDS[0]][key].dtype} to {pooled_cache[key].dtype}")
    for key in FRAMES_ROUTE_KEYS:
        if key in ("route_id", "meta"):
            continue
        if pooled_frames[key].dtype != frames[SEEDS[0]][key].dtype:
            fail(f"frames {key} dtype changed from {frames[SEEDS[0]][key].dtype} to {pooled_frames[key].dtype}")
    if pooled_cache["ego_speed"].shape != (sum(caches[s]["route_id"].shape[0] for s in SEEDS), WIDTH):
        fail(f"pooled ego_speed shape {pooled_cache['ego_speed'].shape}")
    if pooled_cache["step"].dtype != np.float32 or pooled_cache["ego_speed"].dtype != np.float32:
        fail("pooled ego_speed/step dtype is not float32")

    # Padding must keep each seed's real prefix and put NaN on the right.
    offset = 0
    for seed in SEEDS:
        n = caches[seed]["route_id"].shape[0]
        width = widths[seed]
        block = pooled_cache["ego_speed"][offset:offset + n]
        if not np.array_equal(block[:, :width], caches[seed]["ego_speed"], equal_nan=True):
            fail(f"seed {seed}: ego_speed prefix changed by padding")
        if width < WIDTH and not np.isnan(block[:, width:]).all():
            fail(f"seed {seed}: ego_speed right pad is not all NaN")
        block = pooled_cache["step"][offset:offset + n]
        if not np.array_equal(block[:, :width], caches[seed]["step"], equal_nan=True):
            fail(f"seed {seed}: step prefix changed by padding")
        if width < WIDTH and not np.isnan(block[:, width:]).all():
            fail(f"seed {seed}: step right pad is not all NaN")
        offset += n

    before_ids = [str(value) for value in pooled_cache["route_id"].tolist()]
    before_meta = [str(value) for value in pooled_cache["meta"].tolist()]
    pooled_cache = reorder(pooled_cache, CACHE_ROUTE_KEYS)
    pooled_frames = reorder(pooled_frames, FRAMES_ROUTE_KEYS)
    after_ids = [str(value) for value in pooled_cache["route_id"].tolist()]
    after_meta = [str(value) for value in pooled_cache["meta"].tolist()]
    frame_ids = [str(value) for value in pooled_frames["route_id"].tolist()]
    frame_meta = [str(value) for value in pooled_frames["meta"].tolist()]
    if sorted(after_ids) != sorted(before_ids) or sorted(after_meta) != sorted(before_meta):
        fail("reorder changed route_id or meta strings")
    if after_ids != frame_ids or after_meta != frame_meta:
        fail("pooled cache and frames route_id or meta differ after reorder")
    if len(after_ids) != len(set(after_ids)):
        fail("duplicate route ids in the pooled cache")
    if any(order_key(after_ids[i]) > order_key(after_ids[i + 1]) for i in range(len(after_ids) - 1)):
        fail("pooled rows are not sorted by order_key")

    # Every stored meta string must still parse. Promotion is lossless only if none grew or shrank.
    meta_by_id = {}
    failing = {}
    for route_id, meta_text in zip(after_ids, after_meta):
        try:
            meta = json.loads(meta_text)
        except json.JSONDecodeError as exc:
            fail(f"meta for {route_id} does not parse: {exc}")
        if "success" not in meta:
            fail(f"meta for {route_id} has no success")
        meta_by_id[route_id] = meta
        failing[route_id] = not bool(meta["success"])
    CHECKS["dtypes"] = {
        "cache": {key: str(pooled_cache[key].dtype) for key in CACHE_ROUTE_KEYS},
        "frames": {key: str(pooled_frames[key].dtype) for key in (*FRAMES_ROUTE_KEYS, *FRAMES_SHARED_KEYS)},
    }
    CHECKS["shapes"] = {
        "cache": {key: list(pooled_cache[key].shape) for key in CACHE_ROUTE_KEYS},
        "frames": {key: list(pooled_frames[key].shape) for key in (*FRAMES_ROUTE_KEYS, *FRAMES_SHARED_KEYS)},
    }

    counts = []
    routes_by_seed: dict[int, list[str]] = {}
    raw_lines: list[str] = []
    seen_routes: set[str] = set()
    for seed in SEEDS:
        ids = []
        n_fail = 0
        for line in (SRC / f"s{seed}/routes.jsonl").read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            route_id = str(row["id"])
            if route_id not in meta_by_id:
                continue
            if route_id in seen_routes:
                fail(f"route id {route_id} appears in more than one routes.jsonl")
            if row.get("success") is None:
                fail(f"route {route_id} has no success in routes.jsonl")
            if (not bool(row["success"])) != failing[route_id]:
                fail(f"route {route_id}: routes.jsonl success {row['success']} != cache meta success {not failing[route_id]}")
            seen_routes.add(route_id)
            ids.append(route_id)
            raw_lines.append(line)
            n_fail += int(failing[route_id])
        routes_by_seed[seed] = ids
        counts.append({"seed": seed, "routes": len(ids), "failing": n_fail})
    missing = sorted(set(after_ids) - seen_routes)
    if missing:
        fail(f"{len(missing)} cache ids are absent from routes.jsonl, first {missing[:5]}")
    CHECKS["counts"] = counts
    CHECKS["pooled_routes"] = len(after_ids)
    CHECKS["pooled_failing"] = int(sum(failing.values()))

    manifest = []
    for path in MANIFESTS:
        manifest.extend(json.loads(path.read_text()))
    if any("base_id" not in entry for entry in manifest):
        fail("a manifest entry has no base_id")
    manifest = [entry | {"pair": SEED_SUFFIX.sub("", entry["base_id"])} for entry in manifest]
    manifest_ids = [str(entry["id"]) for entry in manifest]
    if len(manifest_ids) != len(set(manifest_ids)):
        fail("a route id appears twice in the manifests")
    missing_manifest = sorted(set(after_ids) - set(manifest_ids))
    if missing_manifest:
        fail(f"{len(missing_manifest)} cache ids are absent from the manifests, first {missing_manifest[:5]}")
    by_id = {str(entry["id"]): entry for entry in manifest}
    seed_of = {route_id: seed for seed, ids in routes_by_seed.items() for route_id in ids}
    gap_failures: dict[str, dict[str, int]] = {}
    for seed, ids in routes_by_seed.items():
        per_gap: dict[str, int] = defaultdict(int)
        for route_id in ids:
            if not failing[route_id]:
                continue
            entry = by_id[route_id]
            if entry["role"] != "pilot_slice":
                continue
            for gap in entry["practice_gaps"]:
                per_gap[gap] += 1
        gap_failures[str(seed)] = dict(sorted(per_gap.items()))
    pair_seeds: dict[str, set[int]] = defaultdict(set)
    for route_id in after_ids:
        pair_seeds[by_id[route_id]["pair"]].add(seed_of[route_id])
    CHECKS["gap_failures_per_seed"] = gap_failures
    CHECKS["manifest_entries"] = len(manifest)
    CHECKS["distinct_pairs"] = len(pair_seeds)
    CHECKS["pairs_with_routes_from_more_than_one_seed"] = sum(len(seeds) > 1 for seeds in pair_seeds.values())

    layers = [int(value) for value in pooled_frames["layers"].tolist()]
    block = pooled_frames["frames"]

    def wmean(window: int) -> np.ndarray:
        with np.errstate(invalid="ignore"):
            return np.nanmean(block[:, :, -window:].astype(np.float32), axis=2)

    w6 = wmean(6)
    ref = pooled_cache["driving_queries"][:, 1][:, layers].astype(np.float32)
    diff = np.abs(w6 - ref)
    finite = np.isfinite(diff)
    max_abs = float(diff[finite].max()) if finite.any() else None
    rel = diff / (np.abs(ref) + 1e-3)
    max_rel = float(rel[finite].max()) if finite.any() else None
    rounded = w6.astype(np.float16)
    stored = pooled_cache["driving_queries"][:, 1][:, layers]
    both_nan = np.isnan(rounded) & np.isnan(stored)
    mismatch = (rounded != stored) & ~both_nan
    CHECKS["w6"] = {
        "max_abs": max_abs,
        "max_rel": max_rel,
        "ref_mean_abs": float(np.nanmean(np.abs(ref))),
        "nan_rebuild": int(np.isnan(w6).sum()),
        "nan_stored": int(np.isnan(ref).sum()),
        "allclose_atol_2e-2_rtol_1e-2": bool(np.allclose(w6, ref, atol=2e-2, rtol=1e-2)),
        "float16_mismatches": int(mismatch.sum()),
        "compared": int(w6.size),
    }
    print("w6 vs cache window:", json.dumps(CHECKS["w6"]))
    if not CHECKS["w6"]["allclose_atol_2e-2_rtol_1e-2"]:
        fail(
            "W=6 rebuild does not match the cache window slot "
            f"(max abs {max_abs}, max rel {max_rel}, nan rebuild {CHECKS['w6']['nan_rebuild']}, "
            f"nan stored {CHECKS['w6']['nan_stored']})"
        )

    w50 = wmean(50)
    dq = pooled_cache["driving_queries"].astype(np.float32).copy()
    dq[:, 1] = np.nan
    dq[:, 1][:, layers] = w50
    landed = np.allclose(dq[:, 1][:, layers], w50, atol=0.0, rtol=0.0, equal_nan=True)
    CHECKS["w50_assignment"] = "derive.py chained setitem" if landed else "explicit index"
    if not landed:
        dq[:, 1] = np.nan
        dq[:, 1, np.array(layers, dtype=np.int64), :] = w50
        if not np.allclose(dq[:, 1][:, layers], w50, atol=0.0, rtol=0.0, equal_nan=True):
            fail("W=50 window assignment did not land in driving_queries")
    window_cache = dict(pooled_cache)
    window_cache["driving_queries"] = dq.astype(np.float16)
    if window_cache["driving_queries"].dtype != pooled_cache["driving_queries"].dtype:
        fail("cache-w50 driving_queries dtype is not the cache dtype")
    for key, array in pooled_cache.items():
        if key == "driving_queries":
            continue
        if window_cache[key] is not array and not np.array_equal(window_cache[key], array, equal_nan=True):
            fail(f"cache-w50 changed {key}")
    CHECKS["w50_nan_rows"] = int(np.isnan(w50).any(axis=(1, 2)).sum())
    CHECKS["w50_float16_mismatches_vs_rounded_mean"] = int(
        np.sum((window_cache["driving_queries"][:, 1][:, layers] != w50.astype(np.float16))
               & ~(np.isnan(window_cache["driving_queries"][:, 1][:, layers]) & np.isnan(w50)))
    )

    np.savez(OUT_CACHE / "cache.npz", **pooled_cache)
    np.savez(OUT_CACHE / "frames.npz", **pooled_frames)
    np.savez_compressed(OUT_CACHE / "cache-w50.npz", **window_cache)
    (OUT_RES / "routes.jsonl").write_text("\n".join(raw_lines) + "\n")
    (OUT_RES / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")

    # Reload and confirm the saved archives match what was checked.
    saved_cache = load_npz(OUT_CACHE / "cache.npz")
    saved_frames = load_npz(OUT_CACHE / "frames.npz")
    if [str(v) for v in saved_cache["route_id"].tolist()] != after_ids:
        fail("saved cache route_id does not match the checked order")
    if [str(v) for v in saved_frames["route_id"].tolist()] != after_ids:
        fail("saved frames route_id does not match the checked order")
    if saved_cache["ego_speed"].shape[1] != WIDTH or saved_cache["step"].shape[1] != WIDTH:
        fail(f"saved cache speed/step width is not {WIDTH}")

    CHECKS["status"] = "OK"
    (OUT_CACHE / "checks.json").write_text(json.dumps(CHECKS, indent=1) + "\n")
    print(json.dumps({
        "status": "OK",
        "routes": CHECKS["pooled_routes"],
        "failing": CHECKS["pooled_failing"],
        "counts": counts,
        "dtypes": CHECKS["dtypes"],
        "w6": CHECKS["w6"],
        "w50_nan_rows": CHECKS["w50_nan_rows"],
        "w50_assignment": CHECKS["w50_assignment"],
        "distinct_pairs": CHECKS["distinct_pairs"],
        "pairs_with_routes_from_more_than_one_seed": CHECKS["pairs_with_routes_from_more_than_one_seed"],
        "gap_failures_per_seed": gap_failures,
    }))


if __name__ == "__main__":
    main()
