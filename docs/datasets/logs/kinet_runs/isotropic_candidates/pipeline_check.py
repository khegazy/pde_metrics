"""Check each converted realisation against the convergence run of the same key on its grid.

Research-grade check (docs/datasets/logs/decaying_isotropic_2d.md, section 8). The realisation
pipeline (run_realisations_job.sh) and the convergence runs (convergence_checks.py) simulate the same
key on grid N with different save cadences (every N / 256 steps and every 50 frames' worth). This
compares the converted file, at every 5th frame, with the block mean of the convergence run over
N / 256 x N / 256 cells, in density and velocity,
and prints the largest absolute difference: zero means the GPU run did not depend on its save cadence
and kinet's coarse graining is exactly that block mean. Runs in the metrics repository's .venv, which
has no kinet, so the block mean is written out here rather than imported from candidates_driver.py.

Usage: python pipeline_check.py CONVERGENCE_DIR GRID KEY:RE [KEY:RE ...]   (the realisations are read
from DATA/sys_Re-<RE>_Ma-1en1_sim<GRID>/)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

DATA = "/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids"

convergence, grid = Path(sys.argv[1]), int(sys.argv[2])
factor = grid // 256
for key, re_key in (arg.split(":") for arg in sys.argv[3:]):
    found = [sp for sp in (convergence / key / f"Re-{re_key}" / f"grid{grid}" / "summary.json",
                           convergence / f"Re-{re_key}" / f"grid{grid}" / "summary.json") if sp.exists()]
    rec = json.loads(found[0].read_text())["runs"][key]
    worst, compared = 0.0, 0
    with h5py.File(rec["path"], "r") as run, h5py.File(f"{DATA}/sys_Re-{re_key}_Ma-1en1_sim{grid}/{key}.h5", "r") as flat:
        index = {int(s): i for i, s in enumerate(run["time/time"][:]) if np.isfinite(s)}
        for frame in range(0, 1001, 5):
            for name in ("density", "velocity"):
                fine = (run[f"initial_conditions/observables/{name}"][0, :, 0] if frame == 0
                        else run[f"observables/{name}"][0, :, index[10 * factor * frame]])
                coarse = fine.reshape(*fine.shape[:-2], 256, factor, 256, factor).mean(axis=(-3, -1))
                worst = max(worst, float(np.abs(coarse - flat[name][0, :, frame]).max()))
                compared += 1
    print(f"{re_key} {key}: converted file against the {factor} x {factor} block mean of the convergence grid{grid} run, "
          f"density and velocity at every 5th frame ({compared} comparisons): max abs difference {worst:.3g}")
