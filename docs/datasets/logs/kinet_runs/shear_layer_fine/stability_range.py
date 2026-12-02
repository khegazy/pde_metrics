"""Range of the entropic relaxation factor recorded in kinet rollouts (prototype).

Research-grade record (2026-11-28). kinet's entropic stabiliser solves for the relaxation
factor alpha of every cell and step and records it as `mesoscopic/stability_scale` at the saved
steps; alpha = 2 is plain BGK, and the stabiliser is consistent with the entropic equilibrium
only when alpha stays close to 2 (a stabiliser paired with the polynomial equilibrium let it
range from 1 to 10.5 on a forced run, per another agent's measurement of 2026-11-28). For each
rollout: the smallest and largest alpha over every saved frame (or every `every`-th), the
fraction of cells with alpha below 1 or above 2.1, and the frames read.

Usage: python stability_range.py [--every N] ROLLOUT.h5 [ROLLOUT.h5 ...]
"""

from __future__ import annotations

import argparse

import h5py
import numpy as np


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("rollouts", nargs="+")
    p.add_argument("--every", type=int, default=1)
    a = p.parse_args()
    for path in a.rollouts:
        with h5py.File(path, "r") as f:
            ds = f["mesoscopic/stability_scale"]
            slots = np.flatnonzero(np.isfinite(f["time/time_index"][:]))[::a.every]
            lo, hi, outside, cells = np.inf, -np.inf, 0, 0
            for s in slots:
                x = ds[0, 0, int(s)]
                x = x[np.isfinite(x)]
                lo, hi = min(lo, float(x.min())), max(hi, float(x.max()))
                outside += int(((x < 1.0) | (x > 2.1)).sum())
                cells += x.size
        print(f"{path}: alpha in [{lo:.6f}, {hi:.6f}] over {len(slots)} saved frames; "
              f"fraction of cells outside [1, 2.1]: {outside / cells:.2e}", flush=True)


if __name__ == "__main__":
    main()
