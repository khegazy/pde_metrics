"""OpenFOAM rerun of a decaying-2D isotropic realisation: case setup and the kinet rollout writer.

Research-grade (kept to reproduce the OpenFOAM candidate of dataset_specs/BUILD_ORDER.md step 25;
dataset_specs/05_initial_conditions_and_degraded_solver_runs.md, Sect. 4.2, Option C). Solver
simulation only; nothing here trains or runs a machine-learning model. Runs in kinet's environment
(it borrows the isotropic driver's interpolation, ../isotropic_candidates/candidates_driver.py);
OpenFOAM itself runs in the Shifter image opencfd/openfoam-default:2406 (run_case.sh).

Units. Every mesh is run in kinet's lattice units of the stored 256^2 grid, so no value is rescaled
between OpenFOAM, the rollout and the realisation:
  * length: one cell of the 256^2 grid; the box is 256 on every mesh, so N^2 cells are h = 256 / N;
  * time: one solver step of the 256^2 grid; realisation frame F is t = 10 F;
  * velocity: cell/step of the 256^2 grid. kinet keeps a run's lattice velocity the same on every
    grid (acoustic scaling: its step shrinks with its cell), so this is also the number its 512^2
    run stores in its own cell/step, and the step-0 field is used as stored;
  * kinematic viscosity: kinet sets nu_N = u_l N / Re on N^2 cells, u_l = Ma c_s, c_s = 1/sqrt(3)
    (`resolve_kinematic_viscosity`, kinet/physics/weakly_compressible_isothermal_fluids/parameters.py),
    in cell_N^2 / step_N. With cell_N = (256/N) cell and step_N = (256/N) step, nu = nu_N (256/N)^2
    / (256/N) = u_l 256 / Re on every mesh: 5.912066756501768e-4 at Re 2.5e4, which is the 512^2
    run's recorded normalization_plan.lattice.nu_l = 1.1824133513003536e-3 times 256/512.
The flow is incompressible here and weakly compressible (Ma 0.1) in kinet; that difference is part of
the candidate's error and is not corrected. Density is the constant 1 the solver assumes (kinet's
mean density), and no pressure is written to the rollout.

Grid. kinet node (i, j) (axis 0 = x) of an N^2 grid is the OpenFOAM cell centred at
((i + 1/2) h, (j + 1/2) h), found from the centres OpenFOAM writes (writeCellCentres), never from an
assumed cell ordering. kinet's nodes are cell centres too, so the 2 x 2 block mean of a 512^2 field is
the 256^2 field on the same cells.

Rollout. `rollout` writes kinet's grouped layout (dataset_specs/00_how_to_use_kinet.md, Sect. 5) on
the N^2 mesh, so that kinet's own coarse graining (kinet.apps.coarse_grain) reduces it and
fmeval.data.convert_kinet converts it, as for the realisations. Its time axis has one slot per step of
the 256^2 grid (10000 for a full run), step s in slot s - 1, NaN where nothing was written:
time/time_index is that step, time/time_convection the clock s u_l / 256 in domain crossings (the
realisations' clock), and time/time the step a kinet run on N^2 cells would be at, s N / 256, as in
kinet's coarse tiers, so the isotropic check scripts, which find frame F of a grid-N run at step
10 F N / 256 of time/time, read these rollouts unchanged. Coarse graining with temporal_factor 1 keeps
every written time and this clock; any factor above 1 renumbers time_index by coarse frame, which would
break the clock the candidate shares with its realisation.

Subcommands:
  setup STEP0 CASE --reynolds RE --cells N --deltat DT --write-every W [--end S] [--p-tol]
        [--p-reltol] [--u-tol] [--outer N]   (--outer N > 1 runs pimpleFoam with N outer correctors)
  initial STEP0 CASE    write CASE/0/U from the realisation's 512^2 step-0 velocity on N^2 cells
  coupled CASE          after decomposePar: put the neighbour cells' velocity on every processorCyclic
                        patch of CASE/processor*/0/U
  rollout STEP0 CASE OUT [--kind KIND]   write the kinet grouped rollout OUT of every written U, and
                        the driver-style OUT/../summary.json the isotropic check scripts read
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "isotropic_candidates"))
from candidates_driver import block_average, fourier_interpolate  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent / "case_template"
IMAGE = "opencfd/openfoam-default:2406"
IMAGE_ID = "dd5aa20630a55722663bf83ba0cb74870cba130081303e32e3865007fa2aa35a"  # shifterimg lookup
BOX = 256  # cells of the stored grid: the box side in these units
STEP0_GRID = 512  # the realisation's simulation grid, on which its step-0 field is stored
MACH = 0.1
SOUND_SPEED = 1.0 / np.sqrt(3.0)  # D2Q9 lattice sound speed c_s
SOLVER = ("OpenFOAM v2406 {app}, laminar, incompressible; backward ddt, Gauss linear "
          "div(phi,U), grad and corrected laplacian, {outer} outer corrector(s) of 3 pressure "
          "corrections with momentum predictor")
# Root attributes of a kinet rollout of this case that describe the data rather than kinet's run of
# it, copied from the step-0 file (the 512^2 rollout's root attributes). The identity digests, the
# D2Q9 lattice, the pressure convention and kinet's solver and run counters are not carried.
CARRIED = ("boundary_conditions", "characteristic_scales", "dimension", "group",
           "reference_sound_speed", "reference_temperature", "schema_version", "units")
U_HEADER = """FoamFile
{{
    version     2.0;
    format      ascii;
    class       volVectorField;
    location    "0";
    object      U;
}}
// Realisation step-0 velocity on {n_cells} cells, node (i, j) -> cell centred at ((i + 1/2) h, (j + 1/2) h).
// Source: {source}
dimensions      [0 1 -1 0 0 0 0];
internalField   nonuniform List<vector>
{n}
(
"""
U_FOOTER = """)
;
boundaryField
{
    "(left|right|bottom|top)" { type cyclic; }
    frontAndBack { type empty; }
}
"""


def read_internal_field(path: Path, n_components: int) -> np.ndarray:
    """The nonuniform internalField of an ASCII OpenFOAM field file, shape (n_cells, n_components).

    Raises:
        ValueError: If the file holds no nonuniform list or the count disagrees.
    """
    lines = path.read_text().splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("internalField")), None)
    if start is None or "nonuniform" not in lines[start]:
        raise ValueError(f"{path}: no nonuniform internalField")
    n = int(lines[start + 1])
    if lines[start + 2].strip() != "(":
        raise ValueError(f"{path}: unexpected list opening {lines[start + 2]!r}")
    body = " ".join(lines[start + 3:start + 3 + n]).replace("(", " ").replace(")", " ")
    values = np.array(body.split(), dtype=np.float64)
    if values.size != n * n_components or lines[start + 3 + n].strip() != ")":
        raise ValueError(f"{path}: expected {n} entries of {n_components} components")
    return values.reshape(n, n_components)


def cell_index(case: Path, cells: int) -> tuple[np.ndarray, np.ndarray]:
    """Node indices (i, j) of every OpenFOAM cell of an N^2 mesh, from the centres in CASE/0/C.

    Raises:
        ValueError: If a centre is not at ((i + 1/2) h, (j + 1/2) h) or the map is not one-to-one.
    """
    centres = read_internal_field(case / "0" / "C", 3)[:, :2] * (cells / BOX)
    ij = np.floor(centres).astype(int)
    if (len(centres) != cells**2 or np.abs(centres - ij - 0.5).max() > 1e-6
            or np.unique(ij[:, 0] * cells + ij[:, 1]).size != len(centres)
            or ij.min() < 0 or ij.max() >= cells):
        raise ValueError(f"{case}/0/C: the cell centres are not the {cells}^2 lattice offset by h/2")
    return ij[:, 0], ij[:, 1]


def velocity_at(case: Path, time: str, ij: tuple[np.ndarray, np.ndarray], cells: int) -> np.ndarray:
    """The velocity (2, N, N) of CASE/<time>/U on kinet's node order (axis 0 = x).

    Raises:
        ValueError: If a value is not finite.
    """
    values = read_internal_field(case / time / "U", 3)
    u = np.empty((2, cells, cells))
    u[0][ij], u[1][ij] = values[:, 0], values[:, 1]
    if not np.all(np.isfinite(u)):
        raise ValueError(f"{case}/{time}/U: non-finite velocity")
    return u


def read_label_list(path: Path) -> np.ndarray:
    """The labelList of an ASCII OpenFOAM file (polyMesh/owner, cellProcAddressing).

    Raises:
        ValueError: If the count disagrees with the entries.
    """
    lines = path.read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().isdigit())
    n = int(lines[start])
    values = np.array(lines[start + 2:start + 2 + n], dtype=np.int64)
    if len(values) != n or lines[start + 2 + n].strip() != ")":
        raise ValueError(f"{path}: expected a list of {n} labels")
    return values


def coupled(case: Path) -> None:
    """Put the neighbour cells' velocity on every processorCyclic patch of the decomposed 0/U.

    A processor patch holds the values of the cells across it, and the solver computes its first face
    flux from them before it ever updates them. decomposePar fills an interior cut correctly but gives
    a processorCyclic patch (a cut that is also the periodic boundary) the patch's own cells' values,
    so a parallel run would start from a wrong flux on the domain's edges and would not equal the
    serial run; with the cells across written in, it does, to round-off. The owner of each patch face
    is a global cell (cellProcAddressing), and its neighbour the cell at the other end of the same row
    or column.

    Raises:
        ValueError: If a patch's faces are not on the side of the domain its referPatch names.
    """
    params = json.loads((case / "case_parameters.json").read_text())
    cells = params["cells"]
    i, j = cell_index(case, cells)
    u = velocity_at(case, "0", (i, j), cells)
    for proc in sorted(case.glob("processor*")):
        mesh = proc / "constant" / "polyMesh"
        owner, address = read_label_list(mesh / "owner"), read_label_list(mesh / "cellProcAddressing")
        boundary = mesh.joinpath("boundary").read_text()
        text = (proc / "0" / "U").read_text()
        for block in boundary.split("procBoundary")[1:]:
            if "processorCyclic" not in block.split("}")[0]:
                continue
            name = "procBoundary" + block.split()[0]
            entry = {k: block.split(k)[1].split(";")[0].strip() for k in ("nFaces", "startFace", "referPatch")}
            n, start = int(entry["nFaces"]), int(entry["startFace"])
            if n == 0:
                continue
            gi, gj = i[address[owner[start:start + n]]], j[address[owner[start:start + n]]]
            side = {"left": (gi, 0, "x"), "right": (gi, cells - 1, "x"),
                    "bottom": (gj, 0, "y"), "top": (gj, cells - 1, "y")}[entry["referPatch"]]
            if not np.all(side[0] == side[1]):
                raise ValueError(f"{proc}/{name}: faces not on the {entry['referPatch']} side")
            ni, nj = (cells - 1 - gi, gj) if side[2] == "x" else (gi, cells - 1 - gj)
            values = "\n".join(f"({a!r} {b!r} 0)" for a, b in zip(u[0, ni, nj].tolist(), u[1, ni, nj].tolist()))
            # The entry runs from "List<vector>" to its ";" (no value holds one); OpenFOAM writes a
            # list of up to 10 entries on one line, a longer one an entry per line.
            start = text.index("List<vector>", text.index("value", text.index(f"    {name}\n"))) + 12
            end = text.index(";", start)
            if int(text[start:end].split("(")[0]) != n:
                raise ValueError(f"{proc}/0/U: {name} does not hold {n} values")
            text = f"{text[:start]}\n{n}\n(\n{values}\n)\n{text[end:]}"
        (proc / "0" / "U").write_text(text)


def setup(step0: Path, case: Path, reynolds: float, cells: int, deltat: float, write_every: int,
          end: int, p_tol: float, p_reltol: float, u_tol: float, outer: int) -> None:
    """Copy the template and fill the mesh, nu, the time step, the end and the write interval.

    u_l and nu are the step-0 file's own (its normalization_plan.lattice, nu = nu_l 256 / L_l), checked
    against u_l = Ma c_s and nu = u_l 256 / Re, so the run has kinet's numbers to the last bit.

    Raises:
        ValueError: If the step-0 file's u_l or nu disagrees with Ma c_s and Ma c_s 256 / Re, or the
            write interval is not a whole number of time steps.
    """
    with h5py.File(step0, "r") as src:
        lattice = json.loads(src.attrs["normalization_plan"])["lattice"]
    speed, nu = float(lattice["u_l"]), float(lattice["nu_l"]) * BOX / float(lattice["L_l"])
    if not (np.isclose(speed, MACH * SOUND_SPEED, rtol=1e-12, atol=0)
            and np.isclose(nu, MACH * SOUND_SPEED * BOX / reynolds, rtol=1e-12, atol=0)):
        raise ValueError(f"{step0}: u_l {speed} and nu_l {lattice['nu_l']} on L_l {lattice['L_l']} "
                         f"are not Ma c_s and Ma c_s L_l / Re at Re {reynolds}")
    steps = write_every / deltat
    if abs(steps - round(steps)) > 1e-9 or end % write_every:
        raise ValueError(f"write every {write_every} is not a whole number of deltaT {deltat}, "
                         f"or does not divide the end {end}")
    shutil.copytree(TEMPLATE, case)
    fill = {"NU_PLACEHOLDER": repr(nu), "DELTAT_PLACEHOLDER": repr(deltat),
            "ENDTIME_PLACEHOLDER": str(end), "WRITESTEPS_PLACEHOLDER": str(round(steps)),
            "BOX_PLACEHOLDER": str(BOX), "CELLS_PLACEHOLDER": str(cells),
            "PTOL_PLACEHOLDER": repr(p_tol), "PRELTOL_PLACEHOLDER": repr(p_reltol),
            "UTOL_PLACEHOLDER": repr(u_tol), "OUTER_PLACEHOLDER": str(outer),
            "APP_PLACEHOLDER": "pisoFoam" if outer == 1 else "pimpleFoam"}
    for name in ("constant/transportProperties", "system/controlDict", "system/blockMeshDict",
                 "system/fvSolution"):
        text = (case / name).read_text()
        for key, value in fill.items():
            text = text.replace(key, value)
        (case / name).write_text(text)
    (case / "case_parameters.json").write_text(json.dumps(
        {"step0": str(step0), "reynolds": reynolds, "mach": MACH, "box": BOX, "cells": cells,
         "u_l": speed, "nu": nu, "deltat": deltat, "write_every": write_every, "end_step": end,
         "p_tol": p_tol, "p_reltol": p_reltol, "u_tol": u_tol, "outer_correctors": outer, "max_courant_at_step0": None, "image": IMAGE,
         "image_id": IMAGE_ID}, indent=1))
    print(json.dumps(fill))


def initial(step0: Path, case: Path) -> None:
    """Write CASE/0/U from the 512^2 step-0 velocity, carried to N^2 cells, with repr so it round-trips.

    A finer mesh takes the band-limited interpolation the isotropic reruns use (fourier_interpolate),
    a coarser one the block mean; 512^2 takes the field as stored. Records the step-0 Courant number
    as max (|u_x| + |u_y|) deltaT / h.
    """
    params = json.loads((case / "case_parameters.json").read_text())
    cells = params["cells"]
    with h5py.File(step0, "r") as src:
        u = src["initial_conditions/observables/velocity"][0, :, 0]
    if u.shape[-1] != STEP0_GRID:
        raise ValueError(f"{step0}: expected a {STEP0_GRID}^2 step-0 field, found {u.shape}")
    u = (fourier_interpolate(u, cells // STEP0_GRID) if cells >= STEP0_GRID
         else block_average(u, STEP0_GRID // cells))
    ij = cell_index(case, cells)
    with open(case / "0" / "U", "w") as out:
        out.write(U_HEADER.format(n_cells=f"{cells}^2", source=step0, n=cells**2))
        for a, b in zip(u[0][ij].tolist(), u[1][ij].tolist()):
            out.write(f"({a!r} {b!r} 0)\n")
        out.write(U_FOOTER)
    if not np.array_equal(velocity_at(case, "0", ij, cells), u):
        raise ValueError("0/U does not read back to the step-0 field exactly")
    params["max_courant_at_step0"] = float(np.abs(u).sum(axis=0).max() * params["deltat"] * cells / BOX)
    (case / "case_parameters.json").write_text(json.dumps(params, indent=1))


def rollout(step0: Path, case: Path, out: Path, kind: str) -> None:
    """Write OUT, the kinet grouped rollout of every written U, and the summary beside its folder.

    Frame 0 is the case's 0/U. ``kinet_rollout_status`` is "complete" only when the last written time
    is the case's end step; the file is written as OUT.partial and renamed when done.
    """
    params = json.loads((case / "case_parameters.json").read_text())
    cells, end = params["cells"], int(params["end_step"])
    written = sorted((float(p.name), p.name) for p in case.iterdir()
                     if p.is_dir() and (p / "U").exists() and p.name != "0")
    steps = np.array([t for t, _ in written])
    if not len(steps) or not np.array_equal(steps, np.arange(1, len(steps) + 1) * params["write_every"]):
        raise ValueError(f"{case}: written times {steps[:4]}... are not every {params['write_every']} steps")
    if steps[-1] != end:
        raise ValueError(f"{case}: the last written time {steps[-1]} is not the end step {end}")
    ij = cell_index(case, cells)
    with h5py.File(step0, "r") as src:
        attrs = {k: src.attrs[k] for k in CARRIED}
        key = str(src.attrs.get("candidate_reference_key", step0.stem))
    slot = steps.astype(int) - 1
    index = np.full(end, np.nan)
    index[slot] = steps
    partial = out.with_name(out.name + ".partial")
    out.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(partial, "w") as dst:
        dst.attrs.update(attrs)
        dst.attrs["discretization"] = json.dumps({
            "spatial": {"type": "provided", "grid": [cells, cells], "resolution": BOX / cells,
                        "length": [float(BOX), float(BOX)], "unit": None},
            "temporal": {"type": "provided", "grid": end, "resolution": 1.0, "length": float(end),
                         "unit": None}})
        dst.attrs["normalization_plan"] = json.dumps({
            "unit_system": "lattice", "density_reference": 1.0, "dim": 2,
            "lattice": {"L_l": float(BOX), "u_l": params["u_l"], "nu_l": params["nu"]},
            "similarity": {"reynolds": params["reynolds"], "mach": MACH}})
        dst.attrs.update({
            "kinet_rollout_status": "complete", "kinet_last_completed_step": end,
            "kinet_rollout_total_pred_length": end, "kinet_segment_pred_length": end,
            "kinet_solver": "openfoam", "solver": SOLVER.format(
                app="pisoFoam" if params.get("outer_correctors", 1) == 1 else "pimpleFoam",
                outer=params.get("outer_correctors", 1)), "openfoam_image": f"docker:{IMAGE} ({IMAGE_ID})",
            "openfoam_case": str(case.resolve()), "case_parameters": json.dumps(params),
            "candidate_reference_key": key, "candidate_kind": kind, "candidate_grid": cells,
            "candidate_reynolds": params["reynolds"], "candidate_collision": "none (finite volume)",
            "candidate_start": f"{step0} initial_conditions velocity (step 0), "
                               + ("as stored" if cells == STEP0_GRID else
                                  "Fourier-interpolated" if cells > STEP0_GRID else "block-averaged")
                               + f" to {cells}^2; incompressible, so density is the constant 1",
            "candidate_driver": str(Path(__file__).resolve())})
        for group, time in (("initial_conditions/time", np.zeros(1)), ("time", index)):
            dst.create_dataset(f"{group}/time_index", data=time).attrs["units"] = "-"
            dst.create_dataset(f"{group}/time", data=time * cells / BOX).attrs["units"] = "step"
            dst.create_dataset(f"{group}/time_convection", data=time * params["u_l"] / BOX).attrs["units"] = "-"
        u0 = velocity_at(case, "0", ij, cells)
        ic = "initial_conditions/observables"
        dst.create_dataset(f"{ic}/velocity", data=u0[None, :, None]).attrs["units"] = "cell/step"
        dst.create_dataset(f"{ic}/density", data=np.ones((1, 1, 1, cells, cells))).attrs["units"] = "m0/cell^2"
        vel = dst.create_dataset("observables/velocity", shape=(1, 2, end, cells, cells), dtype=np.float64,
                                 chunks=(1, 2, 1, cells, cells), fillvalue=np.nan)
        vel.attrs["units"] = "cell/step"
        rho = dst.create_dataset("observables/density", shape=(1, 1, end, cells, cells), dtype=np.float64,
                                 chunks=(1, 1, 1, cells, cells), fillvalue=np.nan)
        rho.attrs["units"] = "m0/cell^2"
        for s, (_, name) in zip(slot, written):
            vel[0, :, s] = velocity_at(case, name, ij, cells)
            rho[0, 0, s] = 1.0
    partial.rename(out)
    summary = out.parent.parent / "summary.json"
    record = json.loads(summary.read_text()) if summary.exists() else {"runs": {}}
    record.update(grid=cells, kind=kind, save_every_n=int(params["write_every"] * cells / BOX))
    record["runs"][key] = {"reference": str(step0), "kind": kind, "grid": cells, "reached_last_step": True,
                           "last_saved_step": int(end * cells / BOX), "path": str(out.resolve()),
                           "case": str(case.resolve()), "bytes": out.stat().st_size}
    summary.write_text(json.dumps(record, indent=1))
    print(out, out.stat().st_size)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("setup")
    for name in ("step0", "case"):
        p.add_argument(name, type=Path)
    p.add_argument("--reynolds", type=float, required=True)
    p.add_argument("--cells", type=int, required=True)
    p.add_argument("--deltat", type=float, required=True, help="time step, in steps of the 256^2 grid")
    p.add_argument("--write-every", type=int, required=True, help="steps of the 256^2 grid between writes")
    p.add_argument("--end", type=int, default=10000, help="end step of the 256^2 grid (10000: frame 1000)")
    p.add_argument("--p-tol", type=float, default=1e-10, help="GAMG absolute tolerance of p and pFinal")
    p.add_argument("--p-reltol", type=float, default=0.01,
                   help="GAMG relative tolerance of p in the PISO correctors before the last (pFinal: 0)")
    p.add_argument("--outer", type=int, default=1,
                   help="1: pisoFoam; N > 1: pimpleFoam with N outer correctors per time step")
    p.add_argument("--u-tol", type=float, default=1e-12, help="smoothSolver absolute tolerance of U")
    p = sub.add_parser("initial")
    for name in ("step0", "case"):
        p.add_argument(name, type=Path)
    p = sub.add_parser("coupled")
    p.add_argument("case", type=Path)
    p = sub.add_parser("rollout")
    for name in ("step0", "case", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--kind", default="openfoam", help="the candidate kind recorded in the summary")
    args = parser.parse_args()
    if args.command == "setup":
        setup(args.step0, args.case, args.reynolds, args.cells, args.deltat, args.write_every, args.end,
              args.p_tol, args.p_reltol, args.u_tol, args.outer)
    elif args.command == "initial":
        initial(args.step0, args.case)
    elif args.command == "coupled":
        coupled(args.case)
    else:
        rollout(args.step0, args.case, args.out, args.kind)


if __name__ == "__main__":
    main()
