"""Decision 6's five grid tests of the double Mach reflection, each read against what the exact
solution reads on the same cells, for the three stored runs.

Usage (the repository's environment, from the repository root, which imports the shock detector
and ``rmse``):
    PYTHONPATH=. python -B docs/datasets/logs/kinet_runs/shocks_2d/_scripts/grid_tests_dmr.py [RESULTS.csv]

RESULTS.csv is the ``data/results.csv`` of an ``rmse`` run on ``kinet_double_mach_reflection``;
with it, test (e) is also compared with the change the mildest usable level of every degradation
axis makes (judgement 021's test for the shear layer). The three stored files are read from CFS: the 1920 x 480 run block-averaged by 4 (the
dataset), the 960 x 240 run block-averaged by 2 and the native 480 x 120 run, at their three
evaluated times, in the evaluated window x < 3.2.

What each test reads on the exact solution, and so what is subtracted:

(a) the smallest density and pressure against the unshocked state (1.4, 1), next to the largest
    departure from that state in the still gas beyond x = 3.2, which is round-off;
(b) the incident shock's foot, the right-most 4.7 crossing of ``check_dmr.front``, minus Eq. (1)
    of the page, minus what the same estimator reads on the exact viscous shock at that row's
    own offset within a cell;
(c) the 10 %-to-90 % width of ``check_dmr.width``, minus what it reads on the exact viscous shock
    placed so that its foot reads the measured foot, so that a lag is not counted as width;
(d) the largest |rho - 8| / 8 in the gas the exact solution holds at the post-shock state
    (``compare_dmr.uniform_region``), and whether the shock detector of the shock-set metrics
    (``shock_mask``) flags any cell there;
(e) the RMS difference between successive grids, the observed order from the three grids
    (Roy 2005, J. Comput. Phys. 205, 131, Eq. 18) and the finest run's estimated error
    (Roy 2005, Eq. 22; Eq. 25 with a factor of safety of 3).

"The exact viscous shock" is the steady one-dimensional Navier-Stokes shock of the incident
shock's states with the run's constant dynamic viscosity 0.01, Prandtl number 0.71 and
gamma = 1.4 (the run's ``config.yaml``; NeurDE's relaxation time is ``1/2 + mu / p`` with ``mu``
constant), integrated from the downstream saddle point, its mass centre on Eq. (1). It is averaged
over each stored cell of the slanted front exactly in x and on 400 sub-rows in y. Rows: every
stored row from y = 0.6 to 0.9 (72 to 108), whose offsets within a cell cover [0, 1) because the
front moves 1/sqrt(3) of a cell per row; check_dmr's four rows are 72, 84, 96 and 108.
Prototype quality: a measurement for one decision.
"""

import math
import sys

import h5py
import numpy as np
import pandas as pd
from check_dmr import LEVEL, front, width
from compare_dmr import WINDOW, fields, frames, uniform_region
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from metrics.rmse.metric import rmse
from metrics.shock_set_distance.metric import shock_mask

DIR = "/global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/"
RUNS = {"1920x480 by 4": "N480_coarse-480-120.h5", "960x240 by 2": "N240_coarse-480-120.h5",
        "native 480x120": "N120.h5"}                       # finest first
GAMMA, PRANDTL, MU = 1.4, 0.71, 0.01                       # the run's config.yaml
PRE, POST = (1.4, 1.0), (8.0, 116.5)                       # (density, pressure) either side
H, NX = 1 / 120, 480
X = (np.arange(NX) + 0.5) * H
ROWS = np.arange(72, 109)
CHECKED = (72, 84, 96, 108)
ETA = (np.arange(400) + 0.5) / 400
THICKNESSES = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0)   # stored cells, the response's model shocks
R3 = math.sqrt(3.0)


def viscous_shock() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(n, C(n), rho(n)) of the Navier-Stokes shock along its normal n, positive into the
    pre-shock gas, with its mass centre at n = 0: C is the integral of the density, anchored so
    that it equals the sharp shock's (8 n for n < 0, 1.4 n for n > 0) beyond the profile."""
    cp = GAMMA / (GAMMA - 1.0)                           # p = rho T, so R = 1
    kappa = MU * cp / PRANDTL
    u1 = 10.0 * math.sqrt(GAMMA * PRE[1] / PRE[0])       # Mach 10 in the shock's frame
    m = PRE[0] * u1
    u2, t1, t2 = m / POST[0], PRE[1] / PRE[0], POST[1] / POST[0]
    momentum, energy = m * u1 + PRE[1], m * (cp * t1 + u1 ** 2 / 2)

    def rhs(_, state):
        u, temp = state
        q = m * u + m * temp / u - momentum               # (4/3) mu u'
        return [q / (4 / 3 * MU), (m * (cp * temp + u * u / 2) - u * q - energy) / kappa]

    jac = np.empty((2, 2))
    for k, step in enumerate(np.eye(2) * 1e-7):
        jac[:, k] = (np.subtract(rhs(0, np.array([u2, t2]) + step), rhs(0, np.array([u2, t2]) - step))
                     / 2e-7)
    values, vectors = np.linalg.eig(jac)
    v = vectors[:, np.argmin(values.real)].real            # the stable direction of the saddle
    v = v if v[0] > 0 else -v
    sol = solve_ivp(rhs, [0.0, -0.05], np.array([u2, t2]) + 1e-8 * v, rtol=1e-11, atol=1e-13,
                    max_step=1e-6)
    n, rho = -sol.t, m / sol.y[0]                          # n increasing, post-shock to pre-shock
    if abs(rho[0] - POST[0]) > 1e-6 or abs(rho[-1] - PRE[0]) > 1e-6:
        raise RuntimeError(f"the shock profile did not reach its end states: {rho[0]}, {rho[-1]}")
    cum = np.concatenate([[0.0], np.cumsum(np.diff(n) * 0.5 * (rho[1:] + rho[:-1]))])
    # Mass centre n0: the sharp shock at n0 holds the profile's mass,
    # 8 (n0 - n[0]) + 1.4 (n[-1] - n0) = cum[-1].
    n0 = (cum[-1] + POST[0] * n[0] - PRE[0] * n[-1]) / (POST[0] - PRE[0])
    n = n - n0
    return n, cum + POST[0] * n[0], rho


def row_average(a: float, j: int, shock: tuple[np.ndarray, ...] | None) -> np.ndarray:
    """The density averaged over each cell of row ``j`` for the front x = a + y / sqrt(3), post-shock
    on its left: sharp if ``shock`` is None, else the viscous profile (``viscous_shock``)."""
    front_x = a + (j + ETA[:, None]) * H / R3                        # (sub-rows, 1)
    # Normal coordinate, positive into the pre-shock gas, at each cell face; a cell's mean density
    # is the difference of the integral C(n) across it, times dx/dn = 2/sqrt(3), over its width.
    n = (np.arange(NX + 1)[None, :] * H - front_x) * (R3 / 2)
    cum = np.where(n < 0, POST[0] * n, PRE[0] * n)
    if shock is not None:
        inside = (n > shock[0][0]) & (n < shock[0][-1])
        cum[inside] = np.interp(n[inside], shock[0], shock[1])
    return (np.diff(cum, axis=1) * (2 / R3) / H).mean(axis=0)


def at_foot(foot: float, j: int, shock: tuple[np.ndarray, ...] | None) -> float:
    """The front parameter ``a`` whose shock, averaged onto row ``j``, reads ``foot``."""
    a0 = foot - (j + 0.5) * H / R3
    return brentq(lambda a: front(X, row_average(a, j, shock)) - foot, a0 - H, a0 + H, xtol=1e-14)


def tanh_shock(thickness: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """``viscous_shock``'s triple for a tanh profile whose 10-90 % width along a row is
    ``thickness`` stored cells: a model of a numerically spread shock, used only to read what the
    width excess means as a thickness."""
    scale = thickness * H * (R3 / 2) / (2 * math.atanh(0.8))
    n = np.linspace(-12 * scale, 12 * scale, 4001)
    mid, half = (PRE[0] + POST[0]) / 2, (POST[0] - PRE[0]) / 2
    return n, mid * n - half * scale * np.logaddexp(n / scale, -n / scale), mid - half * np.tanh(n / scale)


def excess_over_sharp(shock: tuple[np.ndarray, ...], j: int = 72) -> np.ndarray:
    """The width excess over the sharp shock of ``shock`` on row ``j``, at 100 offsets within a cell."""
    out = []
    for c in (np.arange(100) + 0.5) / 100:
        row = row_average(2.0 + c * H, j, shock)
        out.append((width(X, row) - width(X, row_average(at_foot(front(X, row), j, None), j, None))) / H)
    return np.array(out)


def pooled(values: np.ndarray) -> str:
    """Mean, standard error and range over the rows."""
    return (f"{values.mean():+.3f} +- {values.std(ddof=1) / math.sqrt(values.size):.3f} "
            f"(range {values.min():+.3f} to {values.max():+.3f})")


def main(results: str | None) -> None:
    shock = viscous_shock()
    levels = PRE[0] + np.array([0.1, 0.9]) * (POST[0] - PRE[0])
    print("The exact viscous shock: 10-90 % density thickness along a row "
          f"{np.ptp(np.interp(levels, shock[2][::-1], shock[0][::-1])) * 2 / R3 / H:.3f} stored cells; "
          f"its 4.7 crossing lies {np.interp(LEVEL, shock[2][::-1], shock[0][::-1]) * 2 / R3 / H:+.3f} "
          "stored cells (along a row) from its mass centre")
    data = {}
    for label, name in RUNS.items():
        with h5py.File(DIR + name, "r") as f:
            slots, times = frames(f)
            data[label] = [(float(t), fields(f, int(slot))) for slot, t in zip(slots[1:], times[1:])]
    # The exact shocks on the stored cells, on every row and at every stored time: the viscous one
    # read as a measured field gives a width excess of zero up to the root finding; the sharp one
    # gives decision 8's spread of the plain readings.
    perfect, sharp_foot, sharp_width, viscous_width, viscous_foot = [], [], [], [], []
    for t, _ in data[next(iter(RUNS))]:
        a_exact = 1 / 6 + 20 * t / R3
        for j in ROWS:
            exact, sharp = row_average(a_exact, j, shock), row_average(a_exact, j, None)
            refit = row_average(at_foot(front(X, exact), j, shock), j, shock)
            perfect.append((width(X, exact) - width(X, refit)) / H)
            sharp_foot.append((front(X, sharp) - a_exact - (j + 0.5) * H / R3) / H)
            sharp_width.append(width(X, sharp) / H)
            viscous_width.append(width(X, exact) / H)
            viscous_foot.append((front(X, exact) - a_exact - (j + 0.5) * H / R3) / H)
    print(f"A perfect (viscous) field: width excess at most {np.abs(perfect).max():.1e} cells. The sharp "
          f"shock on the same rows: foot {min(sharp_foot):+.3f} to {max(sharp_foot):+.3f} cells from Eq. (1), "
          f"width {min(sharp_width):.2f} to {max(sharp_width):.2f} cells, above 1.5 on "
          f"{sum(w > 1.5 for w in sharp_width)} of {len(sharp_width)}; the viscous shock: foot "
          f"{min(viscous_foot):+.3f} to {max(viscous_foot):+.3f}, width {min(viscous_width):.2f} to "
          f"{max(viscous_width):.2f}, above 1.5 on {sum(w > 1.5 for w in viscous_width)}")
    w = round(WINDOW * NX)
    print("\n(a) smallest value against the unshocked state, relative, in the window; still gas beyond x = 3.2")
    for label, frames_ in data.items():
        for t, q in frames_:
            print(f"  {label:15s} t={t:.4f}: density {q['density'][:w].min() / PRE[0] - 1:+.2e}, "
                  f"pressure {q['pressure'][:w].min() / PRE[1] - 1:+.2e}; still gas within "
                  f"{max(np.abs(q['density'][w:] / PRE[0] - 1).max(), np.abs(q['pressure'][w:] / PRE[1] - 1).max()):.1e}")
    print("\n(c) the estimator's response: width excess over the sharp shock at 100 offsets within a cell")
    offsets = np.linspace(0.0, 1.0, 4001)
    sharp_curve = np.array([width(X, row_average(2.0 + c * H, 72, None)) / H for c in offsets])
    print(f"  the sharp shock's width against its offset: continuous, changing by at most "
          f"{np.abs(np.diff(sharp_curve)).max() / (offsets[1] - offsets[0]):.1f} cells per cell of offset")
    viscous = excess_over_sharp(shock)
    print(f"  the exact viscous shock: mean {viscous.mean():+.3f}, range {viscous.min():+.3f} to {viscous.max():+.3f}")
    response = []
    for thickness in THICKNESSES:
        e = excess_over_sharp(tanh_shock(thickness)) if thickness else np.zeros(1)
        response.append(e.mean())
        print(f"  a tanh shock {thickness:.2f} cells wide (10-90 % along a row): mean {e.mean():+.3f}, "
              f"range {e.min():+.3f} to {e.max():+.3f}")
    print("\n(b), (c) on rows 72 to 108 (y = 0.604 to 0.904), in stored cells; the checked rows listed")
    for label, frames_ in data.items():
        for t, q in frames_:
            a_exact = 1 / 6 + 20 * t / R3
            lag, lag_net, wid, exc, exc_sharp, sharp_at_exact = (np.empty(ROWS.size) for _ in range(6))
            for n, j in enumerate(ROWS):
                rho = q["density"][:, j]
                xs = a_exact + (j + 0.5) * H / R3
                foot = front(X, rho)
                lag[n] = (foot - xs) / H
                lag_net[n] = lag[n] - (front(X, row_average(a_exact, j, shock)) - xs) / H
                wid[n] = width(X, rho) / H
                exc[n] = wid[n] - width(X, row_average(at_foot(foot, j, shock), j, shock)) / H
                exc_sharp[n] = wid[n] - width(X, row_average(at_foot(foot, j, None), j, None)) / H
                sharp_at_exact[n] = width(X, row_average(a_exact, j, None)) / H
            k = np.searchsorted(ROWS, CHECKED)
            print(f"  {label:15s} t={t:.4f}")
            print("    checked rows: lag " + ", ".join(f"{v:+.2f}" for v in lag[k])
                  + "; net lag " + ", ".join(f"{v:+.2f}" for v in lag_net[k])
                  + "; width " + ", ".join(f"{v:.2f}" for v in wid[k])
                  + "; sharp shock at Eq. (1) reads " + ", ".join(f"{v:.2f}" for v in sharp_at_exact[k])
                  + "; width excess " + ", ".join(f"{v:+.2f}" for v in exc[k]))
            print(f"    all 37 rows: net lag {pooled(lag_net)}; width excess {pooled(exc)}; "
                  f"excess over the sharp shock {pooled(exc_sharp)}, as a tanh shock "
                  f"{np.interp(exc_sharp.mean(), response, THICKNESSES):.2f} cells wide")
    print("\n(d) the gas the exact solution holds at the post-shock state")
    for label, frames_ in data.items():
        for t, q in frames_:
            region = uniform_region(q["density"], t)
            p = q["pressure"]
            ratio = max(np.max(np.maximum(p[2:], p[:-2]) / np.minimum(p[2:], p[:-2])
                               * region[1:-1]),
                        np.max(np.maximum(p[:, 2:], p[:, :-2]) / np.minimum(p[:, 2:], p[:, :-2])
                               * region[:, 1:-1]))
            print(f"  {label:15s} t={t:.4f}: max |rho - 8|/8 {np.abs(q['density'][region] / POST[0] - 1).max():.4f}, "
                  f"max |p - 116.5|/116.5 {np.abs(p[region] / POST[1] - 1).max():.4f}, largest pressure "
                  f"ratio across a cell {ratio:.3f}, cells the detector flags {int(shock_mask(p)[region].sum())}")
    print("\n(e) RMS difference between successive grids in the window (all components)")
    labels = list(RUNS)
    for n in range(3):
        rms = {}
        for field in ("density", "pressure", "velocity"):
            fine, mid, coarse = (data[lab][n][1][field][..., :w, :].reshape(-1, w, 120) for lab in labels)
            d12, d23 = rmse(fine, mid), rmse(mid, coarse)
            order = math.log(d23 / d12) / math.log(2.0)                 # Roy (2005) Eq. (18)
            estimate = d12 / (2.0 ** order - 1.0)                        # Roy (2005) Eq. (22), absolute
            rms[field] = estimate
            print(f"  t={data[labels[0]][n][0]:.4f} {field:8s}: |960-1920| {d12:.4f} "
                  f"({d12 / math.sqrt(np.mean(fine ** 2)):.2%} of the field's RMS), |480-960| {d23:.4f}, "
                  f"observed order {order:.2f}, the finest run's estimated error {estimate:.4f} "
                  f"({estimate / math.sqrt(np.mean(fine ** 2)):.2%}), with a factor of safety 3 {3 * estimate:.4f}")
        if results:
            ladder = pd.read_csv(results)
            usable = ladder[(ladder.level >= 1) & ~ladder.severity_degenerate.astype(bool)
                            & (ladder.frame_index == n + 1) & (ladder.metric == "rmse")]
            mild = usable.loc[usable.groupby(["degradation", "field"])["level"].idxmin()]
            for field, estimate in rms.items():
                rows = mild[mild.field == field].set_index("degradation").value
                below = sorted(rows[rows < estimate].index)
                print(f"      {field}: mildest levels whose rmse is below the estimate: "
                      + (", ".join(f"{d} {rows[d]:.4f}" for d in below) or "none"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
