"""What check_dmr.py's estimators read on an exact, infinitely thin incident shock averaged onto
the cells: the 10 %-to-90 % width and the error of the foot (the 4.7 crossing), in cells.

Usage: python3 -B exact_shock_width.py

The shock is the straight front x_s(y) = c + y / sqrt(3) of the double Mach reflection (Kemm
2014, arXiv:1404.6510, Sect. 4.2 set-up), with density 8 behind and 1.4 ahead. Each cell of a
row is given the mean density over its area, computed on 200 x 200 sub-samples, for 100 offsets
c of the front within a cell and 10 offsets of the row, and the row is read with the same linear
interpolation between cell centres as check_dmr.py. Prototype quality: one calibration.
"""

import numpy as np

LEVEL, HI, LO = 4.7, 1.4 + 0.9 * 6.6, 1.4 + 0.1 * 6.6


def cross(x: np.ndarray, rho: np.ndarray, level: float) -> float:
    """The right-most crossing of ``level``, interpolated between cell centres."""
    above = rho >= level
    i = np.flatnonzero(above[:-1] & ~above[1:])[-1]
    return float(x[i] + (rho[i] - level) * (x[i + 1] - x[i]) / (rho[i] - rho[i + 1]))


widths, feet = [], []
sub = (np.arange(200) + 0.5) / 200
x = np.arange(20) + 0.5
for c in np.linspace(0, 1, 101)[:-1]:
    for y0 in np.linspace(0, 1, 11)[:-1]:
        front = 10 + c + (y0 + sub) / np.sqrt(3)
        rho = np.array([np.mean(np.where((j + sub)[None, :] < front[:, None], 8.0, 1.4))
                        for j in range(20)])
        widths.append(cross(x, rho, LO) - cross(x, rho, HI))
        feet.append(cross(x, rho, LEVEL) - (10 + c + (y0 + 0.5) / np.sqrt(3)))
widths, feet = np.array(widths), np.array(feet)
print(f"10-90 % width: min {widths.min():.2f} mean {widths.mean():.2f} max {widths.max():.2f} cells; "
      f"foot error: min {feet.min():+.3f} max {feet.max():+.3f} cells ({widths.size} cases)")
