"""Numerical dissipation of the OpenFOAM runs: measured energy decay against 2 nu Z.

Research-grade (kept for the grid and time-step study of dataset_specs/BUILD_ORDER.md step 25). For
incompressible flow on a periodic domain the kinetic energy E = <|u|^2> / 2 obeys dE/dt = -2 nu Z
exactly, with Z = <w^2> / 2 the enstrophy (cell means; multiply the momentum equation by u and
integrate, the advection and pressure terms vanishing on a periodic box). The ratio
-dE/dt / (2 nu Z), from two saved frames and Z averaged over them, is therefore 1 for a solution
without numerical dissipation and above 1 by the fraction the scheme removes. Each run is read on its
own grid, vorticity as the spectral curl (per cell of the 256^2 grid), nu the rollout's own
(normalization_plan.lattice.nu_l). For kinet's realisation, which is weakly compressible, stored on
256^2 and records no viscosity, the same ratio is shown with the last run's nu, for comparison only.

Usage (kinet's environment): python energy_budget.py OUT_DIR KEY RE KIND [KIND ...]
  OUT_DIR/Re-<RE>/<KIND>/<KEY>/rollout.h5 for each kind; prints one line per run and the realisation.

Its inputs are no longer on disk: the OpenFOAM rollouts were deleted once the candidate files were
made, and the 512^2 realisation files (DATA/sys_Re-25k_Ma-1en1_sim512/<key>.h5) when the realisations
were rebuilt on 1024^2. What it printed, checks/energy_budget.txt, stands as the record; rerunning it
needs the runs regenerated (run_job.sh) and, for the kinet line, a realisation file to compare with.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "isotropic_candidates"))
from candidates_checks import curl  # noqa: E402
from candidates_driver import DATA  # noqa: E402

PAIRS = [(10, 20), (140, 160), (540, 560)]  # realisation frames over which dE/dt is taken


def ratios(velocity_at, nu: float) -> str:
    """-dE/dt / (2 nu Z) over each pair of frames, for a function returning the velocity of a frame."""
    out = []
    for a, b in PAIRS:
        try:
            ua, ub = velocity_at(a), velocity_at(b)
        except KeyError:
            continue
        e = [0.5 * np.mean(np.sum(u**2, 0)) for u in (ua, ub)]
        z = [0.5 * np.mean(curl(u) ** 2) for u in (ua, ub)]
        out.append(f"F{a}-{b}: {-(e[1] - e[0]) / (10 * (b - a)) / (nu * (z[0] + z[1])):.3f}")
    return "; ".join(out)


def main() -> None:
    out_dir, key, re_key, kinds = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
    for kind in kinds:
        with h5py.File(out_dir / f"Re-{re_key}" / kind / key / "rollout.h5", "r") as f:
            nu = json.loads(f.attrs["normalization_plan"])["lattice"]["nu_l"]
            index = {int(v): i for i, v in enumerate(f["time/time_index"][:]) if np.isfinite(v)}
            print(f"{kind:28s} -dE/dt / (2 nu Z) = "
                  + ratios(lambda F: f["observables/velocity"][0, :, index[10 * F]], nu))
    with h5py.File(f"{DATA}/sys_Re-{re_key}_Ma-1en1_sim512/{key}.h5", "r") as f:
        print(f"{'kinet realisation (256^2)':28s} -dE/dt / (2 nu Z) = "
              + ratios(lambda F: f["velocity"][0, :, F], nu))


if __name__ == "__main__":
    main()
