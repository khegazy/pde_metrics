# The field drawing ignores the grid's origin, so a video's axis values start at zero

**Category:** technical debt
**Priority:** low — two committed videos are affected, and each caption states the shift
**Status:** open (2026-11-30).

## Context

`show_field` in `fmeval/report/style.py`, the one place any figure may call `imshow`, sets the
image's extent from the grid as `(0, grid.length[0], 0, grid.length[1])`. It never reads
`grid.origin`, so a field whose domain does not start at zero is drawn with axis values shifted
by the origin. The one-dimensional drawing does read it: the still figure and the video of a 1D
dataset place cell `i` at `grid.origin[0] + (i + 1/2) spacing`
(`fmeval/cards/dataset_figures.py`, `generate` and `video`).

Whether the shift shows depends on the caller:

- **Dataset videos (2D) show it.** `fmeval.cards.dataset_figures.video` draws each frame through
  the `field` diagnostic (`fmeval/cards/diagnostics.py`, `draw_field`, which passes the grid to
  `show_field`) and keeps the tick labels.
- **Exemplar panels do not.** `fmeval.cards.figures.exemplar_panel`, which draws every metric
  card's exemplar figure and every dataset page's still figures, removes the ticks on the
  `field`, `difference` and `spectral_phase` rows, so no coordinate is printed.
- **The report's field gallery does not.** `fmeval/report/plots.py` calls `show_field` without a
  grid (pixel extent) and removes the ticks.

## Evidence

Every committed dataset video's grid, read on 2026-11-30 by opening each configuration with the
overrides its JSON records (scratch script
`/pscratch/sd/k/khegazy/tmp_dataset_pages/fixes_work/scripts/video_origins.py`, not committed).
Of the 17 videos under `docs/datasets/_generated/`, two are on a grid whose origin is not zero:

| Video | Grid origin | Domain | Drawn as |
|---|---|---|---|
| `well_radiative_layer_tcool0p32_dynamics.webm` | $(-0.5, -1)$ | $[-0.5, 0.5] \times [-1, 2]$ | $[0, 1] \times [0, 3]$ |
| `kinet_supersonic_cylinder_dynamics.webm` | $(0, 6)$ | the window, $x$ from 0 to 144 and $y$ from 6 to 294 in the run's cells | $y$ from 0 to 288 |

The first frame of the radiative-layer video was extracted and looked at: the interface between
the dense and the dilute layer, at $y = 0$ in the domain, is drawn at $y = 1$. The other 15 videos
are on grids with origin zero (two of them, `burgers` and `sod_shock_tube`, are 1D and place their
cells from the origin), so they are drawn at their true coordinates. Both affected captions state
the shift: `docs/datasets/turbulent_radiative_layer_2d.md` ("the plotted $y$ is the domain's $y$
plus 1 and the plotted $x$ its $x$ plus 0.5") and `docs/datasets/supersonic_cylinder.md` ("a row's
y in the run is six more").

`GridSpec.origin` is documented as the "coordinate of the first cell along each axis"
(`fmeval/data/base.py`), without saying whether that is the cell's lower face or its centre. The
1D drawing takes it as the lower face; `kinet_raw`'s `window` sets it to the first kept cell's
index times the spacing, and the Well reader to the first entry of the file's coordinate array,
which on the radiative layer, read with `coordinates_span_domain: true`, is the domain's lower
bound. Whether every reader means the same by it was not checked further.

## What fixing it requires

1. State in `GridSpec`'s docstring which point of the first cell `origin` is, and check every
   reader that sets a non-zero origin (`kinet_raw` with `window`, `well`) against it.
2. Set the extent in `show_field` to `(origin[0], origin[0] + length[0], origin[1],
   origin[1] + length[1])`: one line.
3. Show that no committed figure that should not change does: every metric card's exemplar
   panels and every dataset page's still figures are drawn on grids with origin zero or without
   ticks, so they are expected to be byte-identical after the change; regenerate them to a
   scratch folder and compare byte for byte before committing anything.
4. Redraw the two videos above with the commands their captions give, and delete the caption
   sentences that state the shift, recording both in each page's log.
