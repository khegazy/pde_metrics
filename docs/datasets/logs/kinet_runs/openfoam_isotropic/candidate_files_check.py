"""Score the converted OpenFOAM candidate files against their realisations, beside the kinet reruns.

Research-grade (kept for the OpenFOAM candidate of dataset_specs/BUILD_ORDER.md step 25). Reads, for
each realisation key, the files the metrics read from the candidates folder on CFS: reference.h5 (the
realisation at frames 0, 50, ..., 1000) and every <kind>.h5 asked for, and computes at each of those
frames the quantities of ../isotropic_candidates/candidates_checks.py (same functions: relative L2
distances d_u and d_w with their saturation levels, energy and enstrophy), each candidate on the
realisation's 256^2 grid (a 512^2 kinet rerun block-averaged, as kinet's coarse graining reduced the
realisation) or on its own coarser grid (the realisation block-averaged to it). Frames are matched on
the clock `time` (domain crossings), which every file holds. The tables are candidates_checks.render's,
and below them, at each evaluated frame (the realisation's 150, 200, ..., 550), for how many keys the
first kind named is farther from the realisation than each other kind.

Usage (kinet's environment): python candidate_files_check.py FOLDER RE KINDS RESULT_PREFIX
  FOLDER: .../sys_Re-<re>_Ma-1en1_sim512_candidates; RE: 12p5k, 25k or 50k (its five evaluated keys);
  KINDS: comma list, the candidate under test first (e.g. openfoam,control,re0.9,grid256,bgk)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "isotropic_candidates"))
from candidates_checks import EVALUATED, distances, ordering, render  # noqa: E402
from candidates_driver import REF_GRID, REFERENCES, block_average  # noqa: E402

STRIDE = 50  # realisation frames between the frames a candidate file holds


def main() -> None:
    folder, re_key, kinds, prefix = Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(","), sys.argv[4]
    per = {}
    for key in REFERENCES[re_key][1]:
        with h5py.File(folder / key / "reference.h5", "r") as fr:
            clock = fr["time"][:]
            for kind in kinds:
                entry = {"reached_last_step": True, "last_saved_step": None, "stop_reason": None,
                         "error": None, "series": {}}
                with h5py.File(folder / key / f"{kind}.h5", "r") as fc:
                    if not np.allclose(fc["time"][:], clock, rtol=1e-12, atol=1e-15):
                        raise SystemExit(f"{folder / key / kind}.h5: its clock is not the realisation's")
                    grid = fc["velocity"].shape[-1]
                    for t in range(len(clock)):
                        uc = block_average(fc["velocity"][0, :, t], max(grid // REF_GRID, 1))
                        ur = block_average(fr["velocity"][0, :, t], max(REF_GRID // grid, 1))
                        entry["series"][STRIDE * t] = {k: float(f"{v:.5g}")
                                                       for k, v in distances(uc, ur).items()}
                per.setdefault(key, {})[kind] = entry
    result = {"frames": [STRIDE * t for t in range(len(clock))], "evaluated_frames": EVALUATED,
              "definitions": "candidates_checks.py", "Re": {re_key: per}}
    result["ordering"] = ordering(result)
    test, others = kinds[0], kinds[1:]
    lines = [render(result, tuple(kinds)),
             f"-- {test} farther from the realisation than each other kind: keys where it is / keys"]
    for q in ("u", "w"):
        for kind in others:
            cells = [f"{F}:{sum(per[k][test]['series'][F][f'd_{q}'] > per[k][kind]['series'][F][f'd_{q}'] for k in per)}"
                     f"/{len(per)}" for F in EVALUATED]
            lines.append(f"   d_{q} {test} > {kind:8s} " + " ".join(cells))
    lines.append(f"-- per key, {test}: d_u / d_w at frames 0, 50, 150, 350, 550, 1000; E and Z ratios at 150 and 550")
    for key in per:
        s = per[key][test]["series"]
        lines.append(f"   {key}: " + " ".join(f"{F}:{s[F]['d_u']:.3g}/{s[F]['d_w']:.3g}" for F in (0, 50, 150, 350, 550, 1000))
                     + "; " + " ".join(f"F{F} E {s[F]['E_c'] / s[F]['E_r']:.4f} Z {s[F]['Z_c'] / s[F]['Z_r']:.4f}"
                                       for F in (150, 550)))
    Path(prefix + ".json").write_text(json.dumps(result, separators=(",", ":")))
    Path(prefix + ".txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
