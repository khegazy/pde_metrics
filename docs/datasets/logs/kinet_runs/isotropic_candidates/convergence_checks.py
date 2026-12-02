"""Grid convergence of the decaying 2D isotropic runs on the stored 256^2 grid.

Research-grade (kept for reproducing the grid choice of the isotropic realisations,
docs/datasets/logs/decaying_isotropic_2d.md, section 8). Reads the runs that candidates_driver.py
made of one realisation on several grids (kinds control = 256^2, grid512, grid1024), all started from
the realisation's stored step-0 fields (block-averaged or Fourier-interpolated to the grid, so every
grid starts from one physical field), and the archived realisation itself (CFS, read-only).

Every run is reduced to the stored grid by the block mean kinet's coarse graining applies (exact cell
averages over factor x factor cells; a 256^2 run is taken as it is), and vorticity is the spectral curl
of that velocity per 256^2 cell (candidates_checks.curl). At reference frames F (solver step 10 F at
256^2, 10 F N / 256 on grid N) it writes:

* for each pair of grids, the relative L2 distances d_u = ||u_a - u_b|| / ||u_b|| and d_w (b the finer),
  and d_rho for the density fluctuation (each density less its own mean, over the norm of b's),
  on the stored grid and, as d_u128 and d_w128, on the 128^2 analysis grid of the datasets (a further
  2 x 2 block mean, as the metrics repository's remap takes it);
* for each run, energy E = <|u|^2> / 2, enstrophy Z = <w^2> / 2, vorticity skewness <w^3> / <w^2>^1.5
  and flatness <w^4> / <w^2>^2 (cell means), and at the evaluated frames the energy spectrum in integer
  shells |k| = 1, ..., 181 (E(k) = sum over the shell of |u_hat|^2 / 2, normalised by N^4), on the stored
  grid and, as spectra_native, on the run's own grid, where shells up to 128 carry no block-mean filter:
  the 2 x 2 and 4 x 4 block means of one field differ by up to 17% per axis in amplitude at |k| = 128.
  The native spectrum runs to the run's own grid corner, so energy piling up below its Nyquist
  wavenumber N / 2 (the grid-scale ripple of a scheme with too little dissipation) shows as a band
  ratio above one against a finer run and as the tail E(N / 2) / max E(k).

Usage: python convergence_checks.py OUT_DIR RESULT_PREFIX [KINDS [REFERENCES]]   (writes RESULT_PREFIX.json
and .txt; a run's summary is read from OUT_DIR/<key>/Re-<re>/<kind>/ or OUT_DIR/Re-<re>/<kind>/, the
driver's --out being OUT_DIR/<key> or OUT_DIR). KINDS is a comma list of the runs to compare, coarsest
first, so the last is the one the others are measured against (default control,grid512,grid1024).
REFERENCES is a folder of flat files <key>.h5 with {re} for the Reynolds-number tag, set beside the
runs as "kinet" (default: the archive, DATA/sys_Re-<re>_Ma-1en1, as "archived").
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from candidates_checks import EVALUATED, curl  # noqa: E402
from candidates_driver import DATA, REF_GRID, REFERENCES, block_average  # noqa: E402

GRIDS = ("control", "grid512", "grid1024")
FRAMES = list(range(0, 1001, 5))
REPORT = [0, 5, 10, 20, 50, 100] + EVALUATED + [600, 800, 1000]
BANDS = [(1, 8), (9, 32), (33, 64), (65, 96), (97, 128), (129, 181)]
NATIVE_BANDS = BANDS[:5] + [(129, 192), (193, 256), (257, 384), (385, 512)]


def spectrum(u: np.ndarray, shells: int = 182) -> np.ndarray:
    """Energy in integer shells |k| = 0, ..., shells - 1 of a periodic (2, N, N) velocity, sum |u_hat|^2 / (2 N^4)."""
    n = u.shape[-1]
    k = np.fft.fftfreq(n, d=1.0 / n)
    shell = np.rint(np.hypot(*np.meshgrid(k, k, indexing="ij"))).astype(int)
    power = 0.5 * np.sum(np.abs(np.fft.fft2(u)) ** 2, axis=0) / n**4
    return np.bincount(shell.ravel(), weights=power.ravel(), minlength=shells)[:shells]


def statistics(u: np.ndarray) -> dict:
    """Energy, enstrophy, vorticity skewness and flatness of a (2, 256, 256) velocity."""
    w = curl(u)
    w2 = np.mean(w**2)
    return {"E": float(0.5 * np.mean(np.sum(u**2, 0))), "Z": float(0.5 * w2),
            "S": float(np.mean(w**3) / w2**1.5), "F": float(np.mean(w**4) / w2**2)}


def load(out_dir: Path, re_key: str, key: str, kinds: tuple = GRIDS,
         references: str | None = None) -> tuple[dict, dict, dict]:
    """Velocity and density on the stored grid at every saved reference frame, per run (and the archived
    realisation, or the one in REFERENCES), and each run's spectrum on its own grid, to its corner, at the
    evaluated frames."""
    runs, native, density = {}, {}, {}
    for kind in kinds:
        found = [sp for sp in (out_dir / key / f"Re-{re_key}" / kind / "summary.json",
                               out_dir / f"Re-{re_key}" / kind / "summary.json") if sp.exists()]
        rec = json.loads(found[0].read_text())["runs"].get(key) if found else None
        if rec is None or not rec["reached_last_step"]:
            continue
        grid = rec["grid"]
        frames, rho = {}, {}
        with h5py.File(rec["path"], "r") as f:
            index = {int(v): i for i, v in enumerate(f["time/time"][:]) if np.isfinite(v)}
            for F in FRAMES:
                step = 10 * F * grid // REF_GRID
                if step == 0:
                    u = f["initial_conditions/observables/velocity"][0, :, 0]
                    r = f["initial_conditions/observables/density"][0, 0, 0]
                elif step in index:
                    u = f["observables/velocity"][0, :, index[step]]
                    r = f["observables/density"][0, 0, index[step]]
                else:
                    continue
                frames[F] = block_average(u, grid // REF_GRID)
                rho[F] = block_average(r, grid // REF_GRID)
                if F in EVALUATED:
                    native.setdefault(kind, {})[F] = spectrum(u, round(grid / np.sqrt(2)) + 1).tolist()
        runs[kind], density[kind] = frames, rho
    folder = f"{DATA}/sys_Re-{re_key}_Ma-1en1" if references is None else references.format(re=re_key)
    name = "archived" if references is None else "kinet"
    with h5py.File(f"{folder}/{key}.h5", "r") as f:
        stored = [F for F in FRAMES if F < f["velocity"].shape[2]]
        runs[name] = {F: f["velocity"][0, :, F] for F in stored}
        density[name] = {F: f["density"][0, 0, F] for F in stored}
    return runs, native, density


def main() -> None:
    out_dir, prefix = Path(sys.argv[1]), sys.argv[2]
    kinds = tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else GRIDS
    references = sys.argv[4] if len(sys.argv) > 4 else None
    result = {"frames": FRAMES, "definitions": __doc__.split("\n\n")[1:3], "Re": {}}
    for re_key, (_, keys) in REFERENCES.items():
        for key in keys:
            runs, native, density = load(out_dir, re_key, key, kinds, references)
            if len([k for k in runs if k in kinds]) < 2:
                continue
            entry = {"pairs": {}, "stats": {}, "spectra": {}, "spectra_native": native}
            names = [k for k in ("archived", "kinet") + kinds if k in runs]
            for a, b in combinations(names, 2):
                series = {}
                for F in FRAMES:
                    if F in runs[a] and F in runs[b]:
                        series[F] = {}
                        for suffix, factor in (("", 1), ("128", 2)):
                            ua, ub = block_average(runs[a][F], factor), block_average(runs[b][F], factor)
                            wa, wb = curl(ua), curl(ub)
                            series[F][f"d_u{suffix}"] = float(np.linalg.norm(ua - ub) / np.linalg.norm(ub))
                            series[F][f"d_w{suffix}"] = float(np.linalg.norm(wa - wb) / np.linalg.norm(wb))
                            ra = block_average(density[a][F], factor)
                            rb = block_average(density[b][F], factor)
                            ra, rb = ra - ra.mean(), rb - rb.mean()
                            series[F][f"d_rho{suffix}"] = float(np.linalg.norm(ra - rb) / np.linalg.norm(rb))
                entry["pairs"][f"{a}|{b}"] = series
            for name in names:
                entry["stats"][name] = {F: statistics(u) for F, u in runs[name].items()}
                entry["spectra"][name] = {F: spectrum(runs[name][F]).tolist() for F in EVALUATED + [0]
                                          if F in runs[name]}
            result["Re"].setdefault(re_key, {})[key] = entry
    Path(prefix + ".json").write_text(json.dumps(result, separators=(",", ":")))
    Path(prefix + ".txt").write_text(render(result))
    print(render(result))


def render(result: dict) -> str:
    """Text tables per realisation: pair distances, statistics ratios, spectrum band ratios and tails."""
    lines = []
    for re_key, per in result["Re"].items():
        for key, e in per.items():
            lines.append(f"== Re {re_key}, realisation {key}")
            pairs = list(e["pairs"])
            for suffix, grid in (("", "the stored grid"), ("128", "the 128^2 analysis grid")):
                lines.append(f"-- relative L2 distance on {grid}, d_u / d_w / d_rho (pair a|b, b the finer)")
                lines.append("frame " + "".join(f"{p:>40s}" for p in pairs))
                for F in REPORT:
                    cells = [" / ".join(f"{e['pairs'][p][F][q + suffix]:.3e}" for q in ("d_u", "d_w", "d_rho"))
                             if F in e["pairs"][p] else "-" for p in pairs]
                    lines.append(f"{F:5d} " + "".join(f"{c:>40s}" for c in cells))
            names = list(e["stats"])
            finest = names[-1]
            lines.append(f"-- statistics: value on the finest grid ({finest}) and each run's ratio to it")
            for F in [0] + EVALUATED:
                if F not in e["stats"][finest]:
                    continue
                ref = e["stats"][finest][F]
                row = " ".join(f"{q}={ref[q]:.5g}" for q in ("E", "Z", "S", "F"))
                ratios = "; ".join(f"{n}: " + " ".join(f"{q} {e['stats'][n][F][q] / ref[q]:.4f}"
                                                         for q in ("E", "Z", "S", "F"))
                                   for n in names[:-1] if F in e["stats"][n])
                lines.append(f"  F{F:4d} {row} | {ratios}")
            lines.append(f"-- energy spectrum: band energy ratio to {finest}; tail E(128) / max E(k)")
            for F in EVALUATED:
                if F not in e["spectra"][finest]:
                    continue
                sf = np.array(e["spectra"][finest][F])
                parts = []
                for n in names:
                    s = np.array(e["spectra"][n].get(F, []))
                    if not s.size:
                        continue
                    band = " ".join(f"{lo}-{hi}:{s[lo:hi + 1].sum() / sf[lo:hi + 1].sum():.3f}" for lo, hi in BANDS)
                    parts.append(f"{n}: tail {s[128] / s.max():.2e}" + ("" if n == finest else f" [{band}]"))
                lines.append(f"  F{F:4d} " + "; ".join(parts))
            nat = e["spectra_native"]
            lines.append(f"-- energy spectrum on each run's own grid: band energy ratio to {finest} (bands within "
                         "both grids' Nyquist); tail E(N/2) / max E(k)")
            for F in EVALUATED:
                if F not in nat.get(finest, {}):
                    continue
                sf = np.array(nat[finest][F])
                lines.append(f"  F{F:4d} " + "; ".join(
                    f"{n}: tail {nat[n][F][round((len(nat[n][F]) - 1) / np.sqrt(2))] / max(nat[n][F]):.2e}"
                    + "".join(f" {lo}-{hi}:{np.sum(nat[n][F][lo:hi + 1]) / sf[lo:hi + 1].sum():.3f}"
                              for lo, hi in NATIVE_BANDS if n != finest and np.sqrt(2) * hi < len(nat[n][F]))
                    for n in nat if F in nat[n]))
            lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
