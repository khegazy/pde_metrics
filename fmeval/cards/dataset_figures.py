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
a JSON beside it.
"""

from __future__ import annotations

import shutil
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from matplotlib import animation, rc_context
from matplotlib import pyplot as plt

from fmeval import REPO
from fmeval.config import build_job, compose_config, load_cards_config
from fmeval.data.base import FIELDS, GridSpec
from fmeval.data.readers import open_trajectory
from fmeval.report import style

from .diagnostics import DIAGNOSTICS, RowContext
from .figures import Column, exemplar_panel
from .loader import write_strict_json

#: Where the figures go: beside the dataset pages, as a bundle's figures sit beside its card.
#: Not ``docs/figures/``, which holds one directory per evaluation run for the overview page.
FIGURES = REPO / "docs" / "datasets" / "_generated"

#: Snapshots per figure: enough to show the evolution, few enough to read side by side.
N_SNAPSHOTS = 5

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
    with open_trajectory(job.dataset, job.paths, allow_url=False) as trajectory:
        indices = job.dataset.time.resolve(len(trajectory))
        if len(indices) == 0:
            raise ValueError(f"{name}: its time selection holds no frame to draw")
        chosen = indices[np.unique(np.linspace(0, len(indices) - 1, N_SNAPSHOTS).astype(int))]
        frames = [trajectory.frame(int(i), job.dataset.fields) for i in chosen]
    grid = frames[0].grid
    dpi = load_cards_config().figures.dpi
    out.mkdir(parents=True, exist_ok=True)
    record = {"dataset": name, "frame_index": [f.index for f in frames],
              "time": [f.time for f in frames]}
    times = f"{len(frames)} times" if len(frames) > 1 else "one time"

    if grid.n_spatial == 1:
        path = out / f"{name}.png"
        styling = style.Style.build(style.DEFAULT_THEME)
        names = list(job.dataset.fields)
        colours = styling.level_colours(style.okabe("blue"), len(frames))
        panels: dict[str, dict[str, dict[str, float]]] = {}
        with rc_context(styling.rc):
            fig, axes = plt.subplots(len(names), 1, sharex=True, squeeze=False,
                                     figsize=(2 * styling.panel_w, styling.panel_h * len(names)))
            x = grid.origin[0] + (np.arange(grid.shape[0]) + 0.5) * grid.spacing[0]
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
            fig.suptitle(f"{name}: each field at {times}", fontsize="medium")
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
                               title=f"{name}: {label} at {times}",
                               grid=grid, dpi=dpi, limits_from_every_column=True)
        write_strict_json(path.with_suffix(".json"), {**record, "field": label,
                                                     "panels": panel.statistics})
        written.append(path)
    return written


def video(name: str, channel: str | None = None, *, overrides: Sequence[str] = (),
          out: Path = FIGURES) -> Path:
    """Write a video of one dataset config's evaluated window and return its path.

    The frames are every ``stride``-th stored frame from the first to the last frame the
    config's time selection evaluates, the stride the smallest that keeps them to
    :data:`N_VIDEO_FRAMES`. ``time.reduction`` is not used: it only makes an evaluation
    cheaper, and the video shows the motion between the evaluated frames. Every frame is drawn
    on limits shared by all of them, colour limits in 2D and axis limits in 1D, so the video
    shows the field changing and never a rescaling, with the still figures' drawing: the
    ``field`` row of the exemplar panels in 2D, their line style in 1D. It is encoded as VP9
    in WebM at :data:`VIDEO_CRF` in the yuv420p pixel format, lasting about
    :data:`VIDEO_SECONDS` at no more than :data:`VIDEO_FPS` frames a second, to
    ``<out>/<name>_dynamics.webm``, with ``<name>_dynamics.json`` beside it recording the
    stride, frames, times, channels and limits.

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
        out: Directory to write into.

    Raises:
        FileNotFoundError: If ffmpeg is not on the path, or a file-backed dataset has no
            local copy.
        ValueError: If the time selection holds fewer than two frames, or ``channel`` is
            missing on a 2D dataset or names no channel of the dataset.
    """
    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError("ffmpeg is not on the path; a dataset video is encoded by "
                                "matplotlib's ffmpeg writer with the libvpx-vp9 encoder")
    job = build_job(compose_config(f"dataset={name}", *overrides))
    with open_trajectory(job.dataset, job.paths, allow_url=False) as trajectory:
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
        stride = -(-len(window) // N_VIDEO_FRAMES)
        frames = [trajectory.frame(int(i), sorted({f for f, _ in chosen.values()}))
                  for i in window[::stride]]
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
        x = grid.origin[0] + (np.arange(grid.shape[0]) + 0.5) * grid.spacing[0]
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
                fig.suptitle(f"{name}: t = {frame.time:.6g}", fontsize="medium")
                writer.grab_frame()
        plt.close(fig)
    write_strict_json(path.with_suffix(".json"), {
        "dataset": name, "overrides": list(overrides), "channels": list(chosen),
        "stride": int(stride),
        "n_frames": len(frames), "first_frame": frames[0].index,
        "last_frame": frames[-1].index, "frame_index": [f.index for f in frames],
        "time": [f.time for f in frames], "limits": limits, "fps": fps,
        "codec": "libvpx-vp9", "crf": VIDEO_CRF, "pixels": list(writer.frame_size)})
    return path
