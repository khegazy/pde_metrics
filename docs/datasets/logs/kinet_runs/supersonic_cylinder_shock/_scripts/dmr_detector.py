"""Where the repository's shock detector flags the stored double Mach reflection (prototype, diagnostic only).

Reads kinet_double_mach_reflection's three evaluated frames through the dataset's own reader window
(x < 3.2 of [0, 4] x [0, 1], 384 x 120 cells), applies shock_mask (threshold 1.805, imported), and
draws, per frame: the pressure (log scale) with the flagged cells, and the detector's two-neighbour
ratio (larger of the two axes) on a colour scale cut at 1.805, so that compression fronts the
detector does not flag stay visible. Also prints, per frame, the flagged count and the count of
cells with ratio in [1.2, 1.805) where the velocity divergence is negative (compressive fronts the
detector misses).
"""
import sys
import h5py
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, BoundaryNorm

sys.path.insert(0, ".")
from metrics.shock_set_distance.metric import shock_mask

path = sys.argv[1]
out = sys.argv[2]
with h5py.File(path, "r") as f:
    P = f["pressure"][0, 0, :, :384, :]
    U = f["velocity"][0, :, :, :384, :]
    t = f["time"][:]
dx = 1 / 120
fig, axes = plt.subplots(3, 2, figsize=(16, 9), constrained_layout=True)
for row, fr in enumerate((1, 2, 3)):
    p = P[fr]
    m = shock_mask(p)
    q = np.pad(p, 1, mode="edge")
    rx = np.maximum(q[2:, 1:-1], q[:-2, 1:-1]) / np.minimum(q[2:, 1:-1], q[:-2, 1:-1])
    ry = np.maximum(q[1:-1, 2:], q[1:-1, :-2]) / np.minimum(q[1:-1, 2:], q[1:-1, :-2])
    r = np.maximum(rx, ry)
    div = np.gradient(U[0, fr], dx, axis=0) + np.gradient(U[1, fr], dx, axis=1)
    weak = (r >= 1.2) & (r < 1.805) & (div < 0)
    print(f"frame {fr} t={t[fr]:.4f}: flagged {m.sum()}, compressive cells with ratio 1.2-1.805 not flagged {weak.sum()}, "
          f"max ratio {r.max():.1f}")
    ext = (0, 3.2, 0, 1)
    ax = axes[row, 0]
    ax.imshow(p.T, origin="lower", extent=ext, norm=LogNorm(), cmap="gray")
    yy, xx = np.nonzero(m.T)
    ax.scatter((xx + 0.5) * dx, (yy + 0.5) * dx, s=1, c="red", label="flagged")
    yy, xx = np.nonzero(weak.T)
    ax.scatter((xx + 0.5) * dx, (yy + 0.5) * dx, s=1, c="cyan", label="compressive, ratio 1.2-1.805")
    ax.set_title(f"t = {t[fr]:.3f}: pressure (log), flagged (red), missed compressive fronts (cyan)")
    ax.legend(loc="upper left", markerscale=6, fontsize=7)
    ax = axes[row, 1]
    im = ax.imshow(r.T, origin="lower", extent=ext, cmap="viridis",
                   norm=BoundaryNorm([1, 1.05, 1.1, 1.2, 1.4, 1.6, 1.805, 2.5, 5, 200], 256))
    ax.set_title("two-neighbour pressure ratio (detector threshold 1.805)")
    fig.colorbar(im, ax=ax, shrink=0.8)
fig.savefig(out, dpi=110)
