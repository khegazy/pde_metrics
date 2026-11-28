"""Range of the entropic relaxation factor alpha recorded by candidates_driver.py runs.

Research-grade check (docs/datasets/logs/decaying_isotropic_2d.md, section 8). kinet's entropic
stabiliser writes alpha as mesoscopic/stability_scale when a run is made with --record-stability.
With kinet's entropic equilibrium alpha stays near 2, the plain BGK value; paired with the
polynomial equilibrium the stabiliser has been seen to leave alpha far from 2 and to make the local
viscosity negative, so the range is checked for every kind run. Prints, per run, the minimum and
maximum of alpha over every saved frame and cell.

Usage: python alpha_range.py SUMMARY_JSON [SUMMARY_JSON ...]
"""

from __future__ import annotations

import json
import sys

import h5py
import numpy as np

for summary_path in sys.argv[1:]:
    summary = json.load(open(summary_path))
    for key, rec in summary["runs"].items():
        with h5py.File(rec["path"], "r") as f:
            if "mesoscopic/stability_scale" not in f:
                print(f"{rec['kind']} {summary['grid']}^2 Re {summary['reynolds']:g} {key}: no stability_scale "
                      f"(collision {summary['collision']})")
                continue
            alpha = f["mesoscopic/stability_scale"]
            saved = np.flatnonzero(np.isfinite(f["time/time"][:]))
            lo, hi = np.inf, -np.inf
            for i in saved:
                a = alpha[0, 0, i]
                lo, hi = min(lo, a.min()), max(hi, a.max())
        print(f"{rec['kind']} {summary['grid']}^2 Re {summary['reynolds']:g} {key}: alpha in [{lo:.6f}, {hi:.6f}] "
              f"over {saved.size} frames")
