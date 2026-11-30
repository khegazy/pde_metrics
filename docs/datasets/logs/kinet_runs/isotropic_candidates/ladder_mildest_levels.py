"""The mildest degradation-ladder step of each degradation on the isotropic realisations.

Research-grade (kept for the grid choice of the isotropic realisations,
docs/datasets/logs/decaying_isotropic_2d.md, section 8). Reads the three `mse` pilot runs of section 3
of that log (every frame of the default realisation of each Reynolds number, the 128^2 analysis grid,
the default ladder) and prints, per degradation and field, the median over the evaluated frames 150,
200, ..., 550 of the relative L2 distance of its lowest non-degenerate severity level from the clean
field, sqrt(mse_level / mse_anchor): the anchor is the field's spatial mean, so mse_anchor is the
fluctuation's mean square and the distance is relative to the fluctuation's rms, the normalisation of
the convergence distances.

Usage (metrics repository .venv): python ladder_mildest_levels.py RUN_FOLDER [RUN_FOLDER ...]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

EVALUATED = list(range(150, 600, 50))
NOT_A_STEP = ["identity", "mean_field", "uncorrelated", "gaussian_impostor"]

for folder in sys.argv[1:]:
    d = pd.read_csv(Path(folder) / "data" / "results.csv")
    d = d[d["frame_index"].isin(EVALUATED) & d["field"].isin(["density", "velocity", "vorticity"])]
    anchor = d[d["degradation"] == "mean_field"].set_index(["frame_index", "field"])["value"]
    d = d[~d["degradation"].isin(NOT_A_STEP) & ~d["severity_degenerate"].astype(bool)]
    d = d.assign(rel=np.sqrt(d["value"].to_numpy()
                             / anchor.loc[list(zip(d["frame_index"], d["field"]))].to_numpy()))
    mildest = d[d["level"] == d.groupby(["degradation", "field", "frame_index"])["level"].transform("min")]
    table = mildest.groupby(["field", "degradation"])["rel"].median().unstack(0)
    table["nominal severity"] = mildest.groupby("degradation")["severity_nominal"].first()
    print(f"{folder}: {d['dataset'].iloc[0]}")
    print(table.to_string(float_format=lambda x: f"{x:.3g}"))
    print()
