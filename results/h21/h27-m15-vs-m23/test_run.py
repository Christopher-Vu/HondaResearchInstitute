import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("d21_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run)


def test_replay_labels_duplicates_and_budget():
    a = [frozenset({f"a{i}", f"x{i}"}) for i in range(8)]
    b = [frozenset({f"b{i}"}) for i in range(8)]
    a[1] = b[0] | {"extra"}  # Jaccard 0.5 with b[0]: kept
    a[2] = frozenset({"b0", "c"})  # differs from b[0]
    b[2] = a[0]  # identical to a kept axis: duplicate
    kept, fate = run.replay({"m15-source": a, "route-L8": b})
    assert [(n, r) for _, n, r in kept] == [("m15-source", 1), ("route-L8", 1), ("m15-source", 2), ("route-L8", 2),
                                            ("m15-source", 3), ("m15-source", 4), ("route-L8", 4),
                                            ("m15-source", 5), ("route-L8", 5), ("m15-source", 6)]
    assert fate[("route-L8", 3)] == "duplicate"
    assert fate[("route-L8", 6)] == "budget" and fate[("m15-source", 7)] == "budget"


def test_terms_sum_to_lead_and_delay_is_zero_on_top10():
    gap = frozenset({"g1", "g2", "g3"})
    src = [(frozenset({"z"}), "m15-source", 1), (gap | {"y"}, "m15-source", 2), (frozenset({"g1"}), "m15-source", 3)]
    m23 = [src[0], (frozenset({"g1", "q"}), "route-L8", 1), src[1]]
    v = run.views(src, m23)
    for score in (run.rank_averaged_best_match, run.top10):
        t = run.terms({k: score(axes, gap) for k, axes in v.items()})
        assert abs(t["dropped"] + t["delay"] + t["route_L8"] - t["G"]) < 1e-12
        assert t["route_L8"] <= 0 and t["delay"] >= 0
    t = run.terms({k: run.top10(axes, gap) for k, axes in v.items()})
    assert t["delay"] == 0
