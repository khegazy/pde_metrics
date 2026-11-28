"""Distances between OpenFOAM runs read straight from their case folders, for runs without a rollout.

Research-grade (kept for the grid and time-step study of dataset_specs/BUILD_ORDER.md step 25). A run
stopped before its end step (the 1024^2 run, made in debug-job chunks) writes no rollout, so
convergence_checks.py cannot read it; this compares the written U of any runs, each reduced by block
mean to the 256^2 stored grid and the 128^2 analysis grid, with the definitions of convergence_checks
(relative L2 distance d_u = ||u_a - u_b|| / ||u_b||, d_w of the spectral curl, b the second run),
the statistics ratios E, Z, S, F of convergence_checks.statistics on the stored grid, and the energy
spectrum's band ratios a/b (convergence_checks.spectrum and its bands) on the stored grid and on each
run's own grid up to the coarser run's Nyquist wavenumber, with each run's tail E(N/2) / max E(k).

Usage (kinet's environment): python pair_distances.py STEPS CASE_A CASE_B [CASE_A CASE_B ...]
  STEPS: comma list of times (steps of the 256^2 grid, frame F is 10 F) written by every case
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "isotropic_candidates"))
from candidates_checks import curl  # noqa: E402
from candidates_driver import block_average  # noqa: E402
from convergence_checks import BANDS, NATIVE_BANDS, spectrum, statistics  # noqa: E402
from foam_case import BOX, cell_index, velocity_at  # noqa: E402


def native(case: Path, step: str) -> np.ndarray:
    """The case's velocity at a written time on its own grid."""
    cells = json.loads((case / "case_parameters.json").read_text())["cells"]
    return velocity_at(case, step, cell_index(case, cells), cells)


def bands(sa: np.ndarray, sb: np.ndarray, edges: list) -> str:
    """Band energy ratios a/b of two spectra, for the bands within both."""
    return " ".join(f"{lo}-{hi}:{sa[lo:hi + 1].sum() / sb[lo:hi + 1].sum():.3f}"
                    for lo, hi in edges if np.sqrt(2) * hi < min(len(sa), len(sb)))


def main() -> None:
    steps, cases = sys.argv[1].split(","), [Path(c) for c in sys.argv[2:]]
    for a, b in zip(cases[::2], cases[1::2]):
        print(f"== {a.parent.parent.name}/{a.name} | {b.parent.parent.name}/{b.name}")
        print("frame   d_u, d_w (256^2)        d_u, d_w (128^2)        ratio a/b of E Z S F (256^2)")
        spectra = []
        for step in steps:
            na, nb = native(a, step), native(b, step)
            ua, ub = block_average(na, na.shape[-1] // BOX), block_average(nb, nb.shape[-1] // BOX)
            sn = [spectrum(x, round(x.shape[-1] / np.sqrt(2)) + 1) for x in (na, nb)]
            spectra.append(f"{int(float(step)) // 10:5d}   stored [{bands(spectrum(ua), spectrum(ub), BANDS)}]   "
                           f"own grids [{bands(*sn, NATIVE_BANDS)}]   tails "
                           + " ".join(f"{s[round((len(s) - 1) / np.sqrt(2))] / s.max():.2e}" for s in sn))
            cells = []
            for factor in (1, 2):
                xa, xb = block_average(ua, factor), block_average(ub, factor)
                cells.append(f"{np.linalg.norm(xa - xb) / np.linalg.norm(xb):.3e} "
                             f"{np.linalg.norm(curl(xa) - curl(xb)) / np.linalg.norm(curl(xb)):.3e}")
            sa, sb = statistics(ua), statistics(ub)
            print(f"{int(float(step)) // 10:5d}   {cells[0]}   {cells[1]}   "
                  + " ".join(f"{sa[q] / sb[q]:.4f}" for q in ("E", "Z", "S", "F")))
        print("frame   energy spectrum, band ratio a/b; tail E(N/2) / max E(k) of a and b on their own grids")
        print("\n".join(spectra))


if __name__ == "__main__":
    main()
