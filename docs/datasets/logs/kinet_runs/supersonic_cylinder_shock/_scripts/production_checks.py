"""Checks of the production run of kinet_supersonic_cylinder beyond bow_shock_check.py (prototype).

Three parts, each printed as plain text:

* ``stability FINE.h5``: every recorded frame of the fine grouped rollout (2000 x 1200): whether
  any value of density, velocity, temperature or pressure is non-finite, and the range of density
  and temperature over the whole run.
* ``drift FLAT.h5``: on the converted file, in the dataset's window, the rms difference of each
  frame from the last over the last frame's spatial standard deviation, per field (density,
  pressure, the velocity's two components together), and the cells ``shock_mask`` flags in the
  window at each frame.
* ``reproduce FLAT.h5 NPZ``: the converted frame at the exploration's fine step 4000 (frame 100)
  against the exploration's kept frame of the same configuration (block mean 4 x 4 of
  ``ff_n2000_re1200_bgk`` at step 4000): the largest absolute difference over the largest value.

Usage (repository .venv): python production_checks.py {stability,drift,reproduce} PATH [NPZ]
"""

from __future__ import annotations

import sys

import h5py
import numpy as np

from metrics.shock_set_distance.metric import shock_mask

WINDOW = (slice(0, 144), slice(6, 294))  # configs/dataset/kinet_supersonic_cylinder.yaml
FINE_STEPS_PER_FRAME = 40  # io.save_every_n and the coarse-graining's temporal_factor


def stability(path: str) -> None:
    with h5py.File(path, "r") as f:
        slots = np.flatnonzero(np.isfinite(f["time/time_index"][:]))
        steps = f["time/time_index"][slots]
        lo = {"density": np.inf, "temperature": np.inf}
        hi = {"density": -np.inf, "temperature": -np.inf}
        bad = []
        for slot, step in zip(slots, steps):
            for name in ("density", "velocity", "temperature", "pressure"):
                a = f[f"observables/{name}"][0, :, int(slot)]
                if not np.isfinite(a).all():
                    bad.append((int(step), name))
                if name in lo:
                    lo[name] = min(lo[name], float(a.min()))
                    hi[name] = max(hi[name], float(a.max()))
    print(f"{len(slots)} recorded frames, steps {int(steps[0])} to {int(steps[-1])}")
    print(f"non-finite (step, field): {bad if bad else 'none'}")
    for name in lo:
        print(f"{name}: min {lo[name]:.4f} max {hi[name]:.4f}")


def drift(path: str) -> None:
    with h5py.File(path, "r") as f:
        n = f["time_index"].shape[0]
        last = {k: f[k][0, :, n - 1][(slice(None), *WINDOW)] for k in ("density", "pressure", "velocity")}
        for t in range(0, n, 10):
            parts = []
            for k, ref in last.items():
                a = f[k][0, :, t][(slice(None), *WINDOW)]
                parts.append(f"{k} {np.sqrt(np.mean((a - ref) ** 2)) / ref.std():.1e}")
            flagged = int(shock_mask(f["pressure"][0, 0, t][WINDOW]).sum())
            print(f"frame {t:3d} (fine step {FINE_STEPS_PER_FRAME * t:4d}): "
                  + ", ".join(parts) + f"; flagged in the window {flagged}")


def reproduce(path: str, npz: str) -> None:
    kept = np.load(npz)
    with h5py.File(path, "r") as f:
        t = int(kept["fine_step"]) // FINE_STEPS_PER_FRAME
        if f["time_index"][t] != t:
            raise ValueError("the converted file does not hold one frame per 40 fine steps")
        for k in ("density", "pressure", "velocity"):
            a = f[k][0, :, t]
            d = np.abs(a - kept[k]).max() / np.abs(kept[k]).max()
            print(f"frame {t} vs kept step {int(kept['fine_step'])}: {k} max |diff| / max {d:.1e}")


if __name__ == "__main__":
    {"stability": stability, "drift": drift, "reproduce": reproduce}[sys.argv[1]](*sys.argv[2:])
