"""Full pressure jump against the detector's two-neighbour ratio on the DMR fronts it does not flag (prototype).

Frame 3 (t = 0.2) of kinet_double_mach_reflection, window x < 3.2 (384 x 120 cells, dx = 1/120).
Full jump: the pressure six cells either side of the cell of largest ratio, along the axis named.
Usage (repository root): python dmr_jumps.py PATH
"""
import sys
import h5py
import numpy as np
sys.path.insert(0, ".")
from metrics.shock_set_distance.metric import shock_mask

p = h5py.File(sys.argv[1], "r")["pressure"][0, 0, 3, :384, :]
m = shock_mask(p)
q = np.pad(p, 1, mode="edge")
r = np.maximum(np.maximum(q[2:, 1:-1], q[:-2, 1:-1]) / np.minimum(q[2:, 1:-1], q[:-2, 1:-1]),
               np.maximum(q[1:-1, 2:], q[1:-1, :-2]) / np.minimum(q[1:-1, 2:], q[1:-1, :-2]))
print("Reflected shock between the two triple points (columns, front near y 0.39-0.45):")
for x in (2.3, 2.4, 2.5, 2.6, 2.7):
    i = int(x * 120); rc = r[i, 30:70]; j = 30 + int(np.argmax(rc))
    lo, hi = p[i, j - 6], p[i, j + 6]
    print(f"  x={x}: y={(j + .5) / 120:.3f} two-neighbour ratio {r[i, j]:.3f} flagged {m[i, 30:70].any()} full jump {max(lo, hi) / min(lo, hi):.2f}")
cnt = fl = 0; rr = []
for i in range(int(0.3 * 120), int(2.1 * 120)):
    j = int(np.argmax(r[i, 6:100])) + 6
    cnt += 1; fl += m[i, j - 2:j + 3].any(); rr.append(r[i, j])
rr = np.array(rr)
print(f"Reflected arc, columns x 0.3-2.1: {cnt} columns, {fl} with a flagged cell at the front; ratio min {rr.min():.3f} median {np.median(rr):.3f} max {rr.max():.3f}")
i = 180; j = int(np.argmax(r[i, 6:100])) + 6
print(f"  arc at x=1.5: y={(j + .5) / 120:.3f} ratio {r[i, j]:.3f}; full jump {p[i, j - 6] / p[i, j + 6]:.2f}")
jy = int(0.28 * 120); k = int(np.argmax(r[240:312, jy])) + 240
print(f"Secondary front below the kink at y=0.28: x={(k + .5) / 120:.3f} ratio {r[k, jy]:.3f} flagged {m[k - 2:k + 3, jy].any()} full jump {max(p[k - 6, jy], p[k + 6, jy]) / min(p[k - 6, jy], p[k + 6, jy]):.2f}")
