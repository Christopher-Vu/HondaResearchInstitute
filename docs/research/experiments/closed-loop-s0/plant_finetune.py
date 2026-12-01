"""Fine-tune a released PlanT 2.0 checkpoint (chris-plans EXECUTION-PLAN S0/S5, Lane P). Run from the PlanT dir.

    python plant_finetune.py CKPT DS OUT [key=value ...]     # e.g. model.training.max_epochs=2 lrDecay_epoch=99

lit_train.py's ckpt_path resumes the whole training state (epoch 29, optimiser, scheduler), so a fine-tune from it
would stop at once or continue the authors' schedule. This instead builds LitHFLM from the checkpoint's own saved
config, loads only its weights (strict), and trains with a fresh optimiser. Everything else is lit_train.py's: the
dataset (DS/data, the perfect-expert filter), batch collation, the one-GPU Trainer. Differences, all logged:
  - no Weights & Biases (CSV logger only);
  - the dataset's two hard-coded author paths are pointed at our copies: car_data.npy (parked-car augmentation)
    in this PlanT dir, and the per-route collection log (silent-crash check) at DS/slurm/run_files/logs/; a route
    with no log there skips that check, and the count is printed;
  - the overrides given on the command line (OmegaConf dotlist), and gpus=1, use_caching=False.
"""
import builtins
import io
import os
import sys
from pathlib import Path

import numpy as np
import pytorch_lightning as pl
import torch
from omegaconf import OmegaConf
from pytorch_lightning.loggers import CSVLogger
from torch.utils.data import DataLoader

sys.path.insert(0, os.getcwd())  # PlanT's modules sit in the PlanT dir, not beside this script
import dataset as plant_dataset  # noqa: E402
from lit_module import LitHFLM

AUTHOR_DIR = "/home/geiger/gwb301/code/PlanT_2_cleanup/PlanT"


def unhydra(value, name: str):
    if isinstance(value, dict):
        return {key: unhydra(item, name) for key, item in value.items()}
    if isinstance(value, list):
        return [unhydra(item, name) for item in value]
    return name if isinstance(value, str) and "${hydra:" in value else value


def main() -> None:
    ckpt_path, ds, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    saved = ckpt["hyper_parameters"]["cfg"]
    if not isinstance(saved, dict):
        saved = OmegaConf.to_container(saved, resolve=False)
    # The saved config names Hydra's runtime (`${hydra:...}`, e.g. wandb_name), which only resolves inside a Hydra
    # run (job 42451232); those values are labels, so they become this run's literal name.
    cfg = OmegaConf.create(unhydra(saved, out.name))
    cfg.gpus, cfg.use_caching, cfg.debug = 1, False, False
    cfg = OmegaConf.merge(cfg, OmegaConf.from_dotlist(sys.argv[4:]))
    cfg.model.training.log_path = str(out / "log")
    (out / "config.yaml").write_text(OmegaConf.to_yaml(cfg))

    here = str(Path.cwd())
    np_load, py_open = np.load, builtins.open
    plant_dataset.np.load = lambda p, *a, **k: np_load(str(p).replace(AUTHOR_DIR, here), *a, **k)
    log_root = str(ds / "slurm/run_files/logs")

    missing = []

    def open_log(p, *a, **k):
        if isinstance(p, str) and "/slurm/run_files/logs/" in p:
            p = os.path.join(log_root, os.path.basename(p))
            if not os.path.exists(p):  # the released dataset ships no logs: no silent-crash check for those routes
                missing.append(p)
                return io.StringIO("")
        return py_open(p, *a, **k)

    builtins.open = open_log
    try:
        data = plant_dataset.PlanTDataset(str(ds / "data"), cfg)
    finally:
        builtins.open, np.load = py_open, np_load
    print(f"routes without a collection log (silent-crash check skipped): {len(missing)}")
    loader = DataLoader(data, shuffle=True, pin_memory=True, batch_size=cfg.model.training.batch_size,
                        collate_fn=plant_dataset.generate_batch, num_workers=cfg.model.training.num_workers)

    pl.seed_everything(int(os.environ.get("SEED", "1")))
    model = LitHFLM(cfg=cfg)
    model.load_state_dict(ckpt["state_dict"], strict=True)
    print(f"strict load ok: {sum(p.numel() for p in model.parameters())} parameters from {ckpt_path} "
          f"(epoch {ckpt['epoch']}, step {ckpt['global_step']})")
    torch.set_float32_matmul_precision("high")
    trainer = pl.Trainer(accelerator="gpu", devices=1, logger=[CSVLogger(str(out / "log"), "CSVLogger")],
                         log_every_n_steps=2, max_epochs=cfg.model.training.max_epochs,
                         max_steps=int(os.environ.get("MAX_STEPS", "-1")), default_root_dir=str(out),
                         callbacks=[pl.callbacks.ModelCheckpoint(dirpath=str(out / "checkpoints"), save_last=True)])
    trainer.fit(model, loader)


if __name__ == "__main__":
    main()
