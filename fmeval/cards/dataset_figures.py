"""Figures and videos of each dataset's dynamics, for its page under ``docs/datasets/``.

``python -m fmeval.cards dynamics <dataset>`` opens the dataset as ``evaluate.py`` does, takes
:data:`N_SNAPSHOTS` frames spread evenly over the time selection its config makes (all of them
when it holds fewer, one for a static configuration), and draws each field at those times. A
two-dimensional field is one panel per time on shared colour limits, through the same
:func:`fmeval.cards.figures.exemplar_panel` the degradation gallery uses; a one-dimensional
dataset is one axes per field with the times overlaid. Every figure is written with the numbers
behind it in a JSON beside it, as the committed card figures are, and none is ever drawn or
edited by hand.

``python -m fmeval.cards dynamics <dataset> --video <channel>`` writes a video of the
configuration's evaluated window instead (:func:`video`), with its frames, times and limits in
a JSON beside it. ``--scored <channel>`` draws, at one evaluated frame, the reference beside what
the metrics score against it, a prediction or ensemble members (:func:`scored`): as images in 2D,
as lines along x for a one-dimensional configuration or one uniform across every other axis.

Every picture shows the fields the metrics receive (:func:`_tested_frame`): derived fields
recomputed when the configuration sets ``recompute_derived``, as ``evaluate.py`` reads them, and
every field on the configuration's analysis grid (``analysis_grid.resolution``) through
:func:`fmeval.remap.onto_analysis_grid`, the function the evaluation calls. A configuration with
no analysis grid, or one equal to its stored grid, is drawn as stored. Every JSON records the
stored grid, the analysis grid and the coarsening factor between them.
"""

from __future__ import annotations

import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from matplotlib import animation, rc_context
from matplotlib import pyplot as plt

from fmeval import REPO
from fmeval.config import Config, build_job, compose_config, load_cards_config
from fmeval.data.base import FIELDS, Frame, GridSpec, Trajectory
from fmeval.data.readers import open_trajectory
from fmeval.derived import RecomputingTrajectory
from fmeval.remap import coarsen_factor, onto_analysis_grid
from fmeval.report import style

from .diagnostics import DIAGNOSTICS, RowContext
from .figures import Column, exemplar_panel
from .loader import write_strict_json

#: Where the figures go: beside the dataset pages, as a bundle's figures sit beside its card.
#: Not ``docs/figures/``, which holds one directory per evaluation run for the overview page.
FIGURES = REPO / "docs" / "datasets" / "_generated"

#: Snapshots per figure: enough to show the evolution, few enough to read side by side.
N_SNAPSHOTS = 5

#: Ensemble members drawn beside the reference by :func:`scored`: enough to show their spread,
#: few enough to read side by side.
N_MEMBERS_SHOWN = 4

#: :func:`scored` draws a configuration as lines along x when every field departs from its mean
#: across the other axes by no more than this fraction of its largest magnitude: round-off, as on
#: kinet's Sod tube of 751 x 5 cells (1e-16), which the metrics read whole but which holds one
#: profile. A field that varies across is drawn as an image, so no variation is averaged away.
UNIFORM_ACROSS_RTOL = 1e-12

#: Most frames in a video, short enough to keep the committed file small. The frames are a
#: uniform stride of the window, never unevenly spaced indices.
N_VIDEO_FRAMES = 120

#: Length a video aims for, in seconds: its frame rate is its frames over this, at most
#: :data:`VIDEO_FPS`, so a window of few frames is shown slowly enough to follow.
VIDEO_SECONDS = 10

#: Highest frame rate, reached at :data:`N_VIDEO_FRAMES`: moderate, so a reader can follow
#: the motion and any browser plays it.
VIDEO_FPS = 12

#: Figure size of a video frame, in inches; at the cards' 100 dpi 600 x 500 pixels, even on
#: both sides as the yuv420p pixel format needs, and enough for a field of 256^2 cells or fewer.
VIDEO_INCHES = (6.0, 5.0)

#: VP9 constant quality, 0 best to 63 worst, with the bit rate left free (``-b:v 0``). At 34 a
#: vorticity video of 120 frames of kinet_re5e4 is 0.12 MB and of the 21 frames of
#: kinet_forced_re40k 0.26 MB (0.15 and 0.35 MB at 30, with no difference visible at 600 x 500
#: pixels), well under :data:`VIDEO_MAX_BYTES`.
VIDEO_CRF = 34

#: Ceiling on a committed video, in bytes: the files go into a public git repository.
VIDEO_MAX_BYTES = 2_000_000


def _channels(fields: list[str], grid: GridSpec) -> dict[str, tuple[str, int]]:
    """Every channel the dynamics are drawn for, by its label: ``(field, channel index)``.

    A scalar field's label is its name, a vector component's ``<field>_<dim>``, which is the
    suffix of each still figure's file and the name a video is asked for by.
    """
    labels = {}
    for field in fields:
        n_channels = FIELDS[field].n_channels(grid.n_spatial)
        for c in range(n_channels):
            labels[field if n_channels == 1 else f"{field}_{grid.dims[c]}"] = (field, c)
    return labels


def _as_evaluated(job: Config, trajectory: Trajectory) -> Trajectory:
    """``trajectory`` as ``evaluate.py`` reads it: its derived fields replaced by this
    repository's operators (:class:`fmeval.derived.RecomputingTrajectory`) when the configuration
    sets ``recompute_derived``, as they are at every analysis grid."""
    return RecomputingTrajectory(trajectory) if job.dataset.recompute_derived else trajectory


def _tested_frame(trajectory: Trajectory, job: Config, index: int) -> Frame:
    """Frame ``index`` as the metrics receive it: every field the configuration lists, so a
    derived field is recomputed from its inputs, on the configuration's analysis grid."""
    return onto_analysis_grid(trajectory.frame(index, job.dataset.fields),
                              job.analysis_grid.resolution, method=job.analysis_grid.method)


def _along_x(grid: GridSpec) -> np.ndarray:
    """The cell centres along x, where every line plot draws a field."""
    return grid.origin[0] + (np.arange(grid.shape[0]) + 0.5) * grid.spacing[0]


def _cells(grid: GridSpec) -> str:
    """A grid's cells as a title or caption names them, ``256 x 256``."""
    return " x ".join(map(str, grid.shape))


def _grids(job: Config, stored: GridSpec, drawn: GridSpec) -> dict[str, Any]:
    """What a JSON records of the grid a field is stored on and the one it is drawn on."""
    return {"stored_grid": list(stored.shape),
            "analysis_resolution": job.analysis_grid.resolution,
            "coarsening_factor": coarsen_factor(stored, job.analysis_grid.resolution),
            "remap": job.analysis_grid.method, "drawn_grid": list(drawn.shape)}


def generate(name: str, *, out: Path = FIGURES) -> list[Path]:
    """Draw the dynamics of one dataset config and return the figures written.

    Args:
        name: A ``configs/dataset/`` option.
        out: Directory to write into.

    Raises:
        FileNotFoundError: If a file-backed dataset has no local copy; figures are drawn where
            the data lives, never over the network.
        ValueError: If the time selection holds no frame.
    """
    job = build_job(compose_config(f"dataset={name}"))
    with open_trajectory(job.dataset, job.paths, allow_url=False) as opened:
        trajectory = _as_evaluated(job, opened)
        indices = job.dataset.time.resolve(len(trajectory))
        if len(indices) == 0:
            raise ValueError(f"{name}: its time selection holds no frame to draw")
        chosen = indices[np.unique(np.linspace(0, len(indices) - 1, N_SNAPSHOTS).astype(int))]
        stored = trajectory.grid_at(int(chosen[0]))
        frames = [_tested_frame(trajectory, job, int(i)) for i in chosen]
    grid = frames[0].grid
    dpi = load_cards_config().figures.dpi
    out.mkdir(parents=True, exist_ok=True)
    record = {"dataset": name, **_grids(job, stored, grid),
              "frame_index": [f.index for f in frames], "time": [f.time for f in frames]}
    times = f"{len(frames)} times" if len(frames) > 1 else "one time"
    cells = _cells(grid)

    if grid.n_spatial == 1:
        path = out / f"{name}.png"
        styling = style.Style.build(style.DEFAULT_THEME)
        names = list(job.dataset.fields)
        colours = styling.level_colours(style.okabe("blue"), len(frames))
        panels: dict[str, dict[str, dict[str, float]]] = {}
        with rc_context(styling.rc):
            fig, axes = plt.subplots(len(names), 1, sharex=True, squeeze=False,
                                     figsize=(2 * styling.panel_w, styling.panel_h * len(names)))
            x = _along_x(grid)
            for ax, field in zip(axes[:, 0], names):
                panels[field] = {}
                for frame, colour in zip(frames, colours):
                    values = frame.fields[field][0]
                    ax.plot(x, values, color=colour, lw=1.2, label=f"t = {frame.time:.3g}")
                    panels[field][f"t = {frame.time:.3g}"] = {
                        "min": float(values.min()), "max": float(values.max()),
                        "mean": float(values.mean())}
                ax.set_ylabel(field)
            axes[-1, 0].set_xlabel(grid.dims[0])
            axes[0, 0].legend(fontsize="x-small", loc="upper right")
            fig.suptitle(f"{name}: each field at {times}, on {cells} cells",
                         fontsize="medium")
            fig.set_layout_engine("tight")
            fig.savefig(path, dpi=dpi, metadata={"Software": None})
            plt.close(fig)
        write_strict_json(path.with_suffix(".json"), {**record, "panels": panels})
        return [path]

    written = []
    for label, (field, c) in _channels(list(job.dataset.fields), grid).items():
        path = out / f"{name}_{label}.png"
        columns = [Column(title=f"t = {f.time:.3g}", data=f.fields[field][c:c + 1])
                   for f in frames]
        panel = exemplar_panel(columns, ["field"], path=path,
                               title=f"{name}: {label} at {times}, on {cells} cells",
                               grid=grid, dpi=dpi, limits_from_every_column=True)
        write_strict_json(path.with_suffix(".json"), {**record, "field": label,
                                                     "panels": panel.statistics})
        written.append(path)
    return written


def video(name: str, channel: str | None = None, *, overrides: Sequence[str] = (),
          stride: int | None = None, out: Path = FIGURES) -> Path:
    """Write a video of one dataset config's evaluated window and return its path.

    The frames are every ``stride``-th stored frame from the first to the last frame the
    config's time selection evaluates, by default the smallest stride that keeps them to
    :data:`N_VIDEO_FRAMES`. ``time.reduction`` is not used: it only makes an evaluation
    cheaper, and the video shows the motion between the evaluated frames. Each frame is the
    field the metrics receive (:func:`_tested_frame`), drawn on limits shared by all of them,
    colour limits in 2D and axis limits in 1D, so the video shows the field changing and never
    a rescaling, with the still figures' drawing: the
    ``field`` row of the exemplar panels in 2D, their line style in 1D. It is encoded as VP9
    in WebM at :data:`VIDEO_CRF` in the yuv420p pixel format, lasting about
    :data:`VIDEO_SECONDS` at no more than :data:`VIDEO_FPS` frames a second, to
    ``<out>/<name>_dynamics.webm``, with ``<name>_dynamics.json`` beside it recording the
    stride, frames, times, channels, limits and grids.

    Args:
        name: A ``configs/dataset/`` option.
        channel: The one channel to show, labelled as the still figures are (``vorticity``,
            ``velocity_x``); required on a 2D dataset. None on a 1D dataset shows every field,
            one axes each.
        overrides: Config overrides applied after ``dataset=<name>``, written as on
            ``evaluate.py``'s command line, for motion the configuration's own selection
            cannot show: a run's densely saved frames in place of the few it evaluates
            (``dataset.path=...``, ``dataset.time.start=0``). They are recorded in the JSON,
            so a video always says what it was drawn from.
        stride: Show every ``stride``-th stored frame of the window, for a slideshow of fewer
            frames than the smallest stride gives (every third evaluated frame of a window
            evaluated whole); None for the smallest stride.
        out: Directory to write into.

    Raises:
        FileNotFoundError: If ffmpeg is not on the path, or a file-backed dataset has no
            local copy.
        ValueError: If the time selection holds fewer than two frames, ``channel`` is
            missing on a 2D dataset or names no channel of the dataset, or ``stride`` is below
            one or leaves more than :data:`N_VIDEO_FRAMES` frames.
    """
    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError("ffmpeg is not on the path; a dataset video is encoded by "
                                "matplotlib's ffmpeg writer with the libvpx-vp9 encoder")
    job = build_job(compose_config(f"dataset={name}", *overrides))
    with open_trajectory(job.dataset, job.paths, allow_url=False) as opened:
        trajectory = _as_evaluated(job, opened)
        evaluated = job.dataset.time.resolve(len(trajectory))
        grid = trajectory.grid
        available = _channels(list(job.dataset.fields), grid)
        if channel is None and grid.n_spatial > 1:
            raise ValueError(f"{name} is {grid.n_spatial}-dimensional: name the one channel "
                             f"to show, one of {sorted(available)}")
        if channel is not None and channel not in available:
            raise ValueError(f"{name} has no channel {channel!r}; it has {sorted(available)}")
        chosen = available if channel is None else {channel: available[channel]}
        if len(evaluated) < 2:
            raise ValueError(f"{name}: its time selection holds {len(evaluated)} frame(s); a "
                             "video of the dynamics needs at least two")
        window = np.arange(evaluated[0], evaluated[-1] + 1)
        stride = -(-len(window) // N_VIDEO_FRAMES) if stride is None else stride
        if stride < 1 or -(-len(window) // stride) > N_VIDEO_FRAMES:
            raise ValueError(f"stride {stride} must be at least one and keep at most "
                             f"{N_VIDEO_FRAMES} of the window's {len(window)} frames")
        stored = trajectory.grid_at(int(window[0]))
        frames = [_tested_frame(trajectory, job, int(i)) for i in window[::stride]]
    grid = frames[0].grid
    cells = _cells(grid)
    limits = {label: (min(float(f.fields[field][c].min()) for f in frames),
                      max(float(f.fields[field][c].max()) for f in frames))
              for label, (field, c) in chosen.items()}
    styling = style.Style.build(style.DEFAULT_THEME)
    dpi = load_cards_config().figures.dpi
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{name}_dynamics.webm"
    fps = max(1, min(VIDEO_FPS, round(len(frames) / VIDEO_SECONDS)))
    writer = animation.FFMpegWriter(fps=fps, extra_args=[
        "-vcodec", "libvpx-vp9", "-crf", str(VIDEO_CRF), "-b:v", "0", "-pix_fmt", "yuv420p"])
    # Every frame must have the same pixel size, which a tight bounding box would not keep.
    with rc_context({**styling.rc, "savefig.bbox": "standard"}):
        fig, axes = plt.subplots(len(chosen), 1, squeeze=False, figsize=VIDEO_INCHES)
        x = _along_x(grid)
        with writer.saving(fig, str(path), dpi):
            for frame in frames:
                for ax, (label, (field, c)) in zip(axes[:, 0], chosen.items()):
                    ax.clear()
                    lo, hi = limits[label]
                    values = frame.fields[field][c]
                    if grid.n_spatial == 1:
                        ax.plot(x, values, color=style.okabe("blue"), lw=1.2)
                        pad = 0.05 * (hi - lo) or 1.0
                        ax.set_ylim(lo - pad, hi + pad)
                        ax.set_ylabel(label)
                    else:
                        DIAGNOSTICS["field"].fn(ax, values, RowContext(
                            reference=values, grid=grid, limits=limits[label]))
                        ax.set_title(f"{label}, colour range [{lo:.3g}, {hi:.3g}]",
                                     fontsize="small")
                if grid.n_spatial == 1:
                    axes[-1, 0].set_xlabel(grid.dims[0])
                fig.suptitle(f"{name} on {cells} cells: t = {frame.time:.6g}",
                             fontsize="medium")
                writer.grab_frame()
        plt.close(fig)
    write_strict_json(path.with_suffix(".json"), {
        "dataset": name, "overrides": list(overrides), "channels": list(chosen),
        **_grids(job, stored, grid), "stride": int(stride),
        "n_frames": len(frames), "first_frame": frames[0].index,
        "last_frame": frames[-1].index, "frame_index": [f.index for f in frames],
        "time": [f.time for f in frames], "limits": limits, "fps": fps,
        "codec": "libvpx-vp9", "crf": VIDEO_CRF, "pixels": list(writer.frame_size)})
    return path


def scored(name: str, channel: str | None, *, overrides: Sequence[str] = (),
           out: Path = FIGURES) -> Path:
    """Draw the reference beside what the metrics score against it and return the figure.

    What is scored is read from the reader, as ``evaluate.py`` reads it: the prediction its
    ``predictions()`` pairs with every frame (a forecast, or a candidate run), or else the
    ensemble members every frame carries, of which the first :data:`N_MEMBERS_SHOWN` are drawn.
    The frame is the last one the configuration evaluates, where the scored field has had the
    longest to depart from the reference. Every field is on the analysis grid, a prediction
    coarsened by its own factor. Written to ``<out>/<name>_scored.png``, with
    ``<name>_scored.json`` beside it recording the frame, the reader's columns for it (a
    forecast's run and step), the overrides, each field's grids, the titles of what is drawn in
    order (``columns``) and the numbers of every panel (``panels``).

    A two-dimensional field is drawn as images, one column each on one colour range taken from
    all of them, with a second row of each one's difference from the reference on one signed
    range, since a departure much smaller than the field is invisible beside it. A configuration
    on a one-dimensional grid, or on one whose every field is uniform across every axis but x
    to :data:`UNIFORM_ACROSS_RTOL` (a tube a few cells across), is drawn as lines along x, of
    the mean across those axes, which in 1D is the field itself: per channel, the reference and
    what is scored overlaid on one axes, so they share its limits, and their differences from
    the reference on a second axes below on limits symmetric about zero. An image a few cells
    tall would show nothing. Its JSON keys ``panels`` by channel, lists the ``channels``, and
    records the largest relative departure across (``departure_across``, 0 in 1D).

    Args:
        name: A ``configs/dataset/`` option.
        channel: The channel to draw, labelled as the still figures are (``vorticity``,
            ``velocity_x``). None draws every channel, on a configuration drawn as lines only.
        overrides: Config overrides applied after ``dataset=<name>``, as in :func:`video`: the
            common analysis grid a reader of runs on several grids is evaluated on, or a
            selection ending at another evaluated frame. Recorded in the JSON.
        out: Directory to write into.

    Raises:
        FileNotFoundError: If a file-backed dataset has no local copy.
        ValueError: If the time selection holds no frame, ``channel`` names no channel of the
            dataset or is None on a configuration drawn as images, or the reader scores
            nothing against its frames.
    """
    job = build_job(compose_config(f"dataset={name}", *overrides))
    with open_trajectory(job.dataset, job.paths, allow_url=False) as opened:
        trajectory = _as_evaluated(job, opened)
        indices = job.dataset.time.resolve(len(trajectory))
        if len(indices) == 0:
            raise ValueError(f"{name}: its time selection holds no frame to draw")
        available = _channels(list(job.dataset.fields), trajectory.grid)
        if channel is not None and channel not in available:
            raise ValueError(f"{name} has no channel {channel!r}; it has {sorted(available)}")
        index = int(indices[-1])
        reference = _tested_frame(trajectory, job, index)
        record = {"dataset": name, "overrides": list(overrides), "channel": channel,
                  "frame_index": index, "time": reference.time,
                  **trajectory.frame_columns(index),
                  "reference": _grids(job, trajectory.grid_at(index), reference.grid)}
        stored = _cells(trajectory.grid_at(index))
        # Every field of each side drawn, by its title, the reference first.
        sides = {f"reference, stored {stored}": reference.fields}
        predictions = trajectory.predictions() if hasattr(trajectory, "predictions") else None
        if predictions is not None:
            with predictions:
                predicted = _tested_frame(_as_evaluated(job, predictions), job, index)
                record["prediction"] = _grids(job, predictions.grid_at(index), predicted.grid)
                stored = _cells(predictions.grid_at(index))
            # "candidate", not "prediction": what is scored here is usually a solver run, a
            # degraded rerun or an exact solution, which a reader should not take for a model.
            sides[f"candidate, stored {stored}"] = predicted.fields
        elif reference.has_members:
            members = reference.members
            record["n_members"] = n_members = len(members[job.dataset.fields[0]])
            sides.update({f"member {k + 1} of {n_members}": {f: m[k] for f, m in members.items()}
                          for k in range(min(N_MEMBERS_SHOWN, n_members))})
        else:
            raise ValueError(f"{name}: its reader pairs no prediction with its frames and "
                             "carries no ensemble members, so nothing is scored against them")
    grid, path, dpi = reference.grid, out / f"{name}_scored.png", load_cards_config().figures.dpi
    title = (f"{name}: {channel or 'every field'} at frame {index}, t = {reference.time:.4g}, "
             f"on {_cells(grid)} cells")
    across = tuple(range(2, grid.n_spatial + 1))  # the axes of a (C, X, ...) field after x
    departure = max(float(np.abs(v - v.mean(axis=across, keepdims=True)).max()
                          / (np.abs(v).max() or 1.0))
                    for fields in sides.values() for v in fields.values())
    if departure > UNIFORM_ACROSS_RTOL:
        if channel is None:
            raise ValueError(f"{name} varies across y: name the one channel to draw as images, "
                             f"one of {sorted(available)}")
        field, c = available[channel]
        columns = [Column(title=t, data=fields[field][c:c + 1]) for t, fields in sides.items()]
        panel = exemplar_panel(columns, ["field", "difference"], path=path, title=title,
                               grid=grid, dpi=dpi, limits_from_every_column=True)
        write_strict_json(path.with_suffix(".json"), {
            **record, "columns": list(sides), "panels": panel.statistics})
        return path

    chosen = available if channel is None else {channel: available[channel]}
    styling = style.Style.build(style.DEFAULT_THEME)
    # The reference wide and grey behind, as the lineout row draws it, so what is scored shows
    # on top of it where the two agree.
    colours = ["0.6", *styling.level_colours(style.okabe("blue"), len(sides) - 1)]
    x, first = _along_x(grid), next(iter(sides))
    out.mkdir(parents=True, exist_ok=True)
    panels: dict[str, dict[str, dict[str, dict[str, float]]]] = {}
    with rc_context(styling.rc):
        fig, axes = plt.subplots(2, len(chosen), sharex=True, squeeze=False,
                                 figsize=(styling.panel_w * max(2, len(chosen)),
                                          2 * styling.panel_h))
        for (label, (field, c)), (top, bottom) in zip(chosen.items(), axes.T):
            lines = {t: fields[field][c].mean(axis=tuple(range(1, grid.n_spatial)))
                     for t, fields in sides.items()}
            panels[label] = {"field": {}, "difference": {}}
            for (t, values), colour in zip(lines.items(), colours):
                top.plot(x, values, color=colour, lw=2.4 if t == first else 1.2, label=t)
                panels[label]["field"][t] = {
                    "min": float(values.min()), "max": float(values.max()),
                    "mean": float(values.mean()), "rms": float(np.sqrt((values**2).mean()))}
                if t != first:
                    delta = values - lines[first]
                    bottom.plot(x, delta, color=colour, lw=1.2)
                    panels[label]["difference"][t] = {
                        "max_abs": float(np.abs(delta).max()),
                        "rms": float(np.sqrt((delta**2).mean())), "mean": float(delta.mean())}
            worst = max(v["max_abs"] for v in panels[label]["difference"].values()) or 1.0
            bottom.axhline(0.0, color="0.8", lw=0.6)
            bottom.set_ylim(-1.05 * worst, 1.05 * worst)
            top.set_title(label, fontsize="small")
            bottom.set_xlabel(grid.dims[0])
        axes[0, 0].set_ylabel("field")
        axes[1, 0].set_ylabel("difference from reference")
        axes[0, 0].legend(fontsize="x-small", loc="best")
        across_note = (f", mean over the {' x '.join(map(str, grid.shape[1:]))} cells across"
                       if grid.n_spatial > 1 else "")
        fig.suptitle(title + across_note, fontsize="medium")
        fig.set_layout_engine("tight")
        fig.savefig(path, dpi=dpi, metadata={"Software": None})
        plt.close(fig)
    write_strict_json(path.with_suffix(".json"), {
        **record, "channels": list(chosen), "departure_across": departure,
        "columns": list(sides), "panels": panels})
    return path
