"""Turn a TF++ checkpoint's config.json into train.py flags, and check its weights load strictly.

train.py builds its config from flags, not from config.json, and loads `--load_file` with strict=False, so a flag
left at train.py's default would silently change the model or drop weights. This prints every train.py flag the
checkpoint's config.json sets, minus the ones the caller overrides.

  python tfpp_args.py flags <ckpt dir> <train.py> [--skip name ...]   # one flag per line
  python tfpp_args.py check <ckpt dir> <model .pth> <train.py>        # strict load, run with team_code on the path
"""
import json
import re
import sys
from pathlib import Path


def train_flags(train_py: Path) -> list[str]:
    return re.findall(r"add_argument\(\s*'--(\w+)'", train_py.read_text())


def flags(ckpt: Path, train_py: Path, skip: set[str]) -> list[str]:
    config = json.loads((ckpt / "config.json").read_text())
    out = []
    for name in train_flags(train_py):
        if name in skip or name not in config:
            continue
        value = config[name]
        if isinstance(value, bool):
            value = int(value)
        if isinstance(value, (list, dict)) or value is None:
            raise ValueError(f"config.json {name}={value!r} has no flag form; pass it in --skip and set it by hand")
        out += [f"--{name}", str(value)]
    return out


def check(ckpt: Path, weights: Path, train_py: Path) -> None:
    """Also lists config.json values that no flag sets and that differ from GlobalConfig's default: those are what a
    flag-built training config would get wrong."""
    import jsonpickle
    import torch
    from config import GlobalConfig
    from model import LidarCenterNet
    saved = jsonpickle.decode((ckpt / "config.json").read_text()).__dict__
    default = GlobalConfig().__dict__
    named = set(train_flags(train_py))
    for key in sorted(set(saved) - named):
        if key in default and repr(default[key]) != repr(saved[key]):
            print(f"no flag, differs from default: {key} = {str(saved[key])[:80]} (default {str(default[key])[:80]})")
    config = GlobalConfig()
    config.__dict__.update(saved)
    net = LidarCenterNet(config)
    net.load_state_dict(torch.load(weights, map_location="cpu"), strict=True)
    print(f"strict load ok: {sum(p.numel() for p in net.parameters())} parameters")


if __name__ == "__main__":
    if sys.argv[1] == "flags":
        skip = set(sys.argv[sys.argv.index("--skip") + 1:]) if "--skip" in sys.argv else set()
        print("\n".join(flags(Path(sys.argv[2]), Path(sys.argv[3]), skip)))
    elif sys.argv[1] == "check":
        check(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        raise SystemExit(__doc__)
