---
name: shock_set_distance
kind: metric
---

## Definition

The metric runs in two steps: a detector marks the shocked cells of each pressure field, and
a distance between the two marked sets is reported.

**The detector.** Let $p$ be one channel of the pressure. A cell $\mathbf{n}$ is shocked when,
along some spatial axis $j$ with unit step $\mathbf{e}_j$, the pressures of its two
neighbours differ by at least the ratio across a normal shock of Mach number
$M_{\min} = 1.3$:

$$
\max\bigl(p_{\mathbf{n}-\mathbf{e}_j},\, p_{\mathbf{n}+\mathbf{e}_j}\bigr) \;\ge\; R \,
\min\bigl(p_{\mathbf{n}-\mathbf{e}_j},\, p_{\mathbf{n}+\mathbf{e}_j}\bigr) > 0,
\qquad
R = \frac{2\gamma M_{\min}^2}{\gamma + 1} - \frac{\gamma - 1}{\gamma + 1}. \tag{1}
$$

This is the pressure half of the shock-zone criterion (iii) of [@schaal2015], Sect. 2.3.2,
$\Delta \log p \ge \log(p_2/p_1)|_{M_{\min}}$ with $\Delta$ taken between "neighbouring cells
along the shock direction", written without the logarithm; $R$ is their Rankine-Hugoniot
pressure ratio, Eq. (2), and $M_{\min} = 1.3$ is the value of the same section. The metric uses
$\gamma = 1.4$, the default of the `sod_shock_tube` reader, read from it rather than restated;
it is fixed, and does not follow a run that passes the reader another $\gamma$. Then
$R = 1.805$. Schaal and Springel state that a minimum pressure jump "discriminates against
tangential discontinuities and contacts": a contact carries a density jump and no pressure
jump, so it is not flagged. They also warn that the pressure part alone "may not be
sufficient", and it is the only part applied here. Three choices are mine, not theirs. The
jump is tested along every grid axis and any axis flags the cell, where they take the
neighbours along the shock direction, which needs a temperature gradient this metric is not
given. Their criteria (i) and (ii), on the velocity divergence and the temperature and density
gradients, need fields a metric handed one field does not receive. And a pressure ratio, so a
Mach number, exists only between two positive pressures, so a cell beside a zero or negative
pressure is never flagged
([issue 102](https://github.com/khegazy/pde_metrics/blob/main/issues/102-shock-set-distance-empty-and-non-positive-conventions.md)):
a field that is not a thermodynamic pressure has no shock, and scores like a missed shock. The
metric assumes an absolute pressure; on the gauge pressure of an incompressible flow, defined
only up to an added constant and of either sign, its value means nothing
([issue 101](https://github.com/khegazy/pde_metrics/blob/main/issues/101-a-metric-cannot-declare-it-needs-an-absolute-positive-field.md)).
A field that is NaN or infinite anywhere scores NaN.

**The distance.** Let $A$ and $B$ be the shocked cells of the reference and of the candidate,
each cell standing for its centre, and $d(x, S) = \min_{y \in S} \lVert x - y \rVert$ the
Euclidean distance from a point to a set at the grid's own spacing ([@yeghiazaryan2018],
Sect. 2.3; it is the minimum inside the directed distances of [@taha2015], Eqs. (49) and
(51)). The registered number is the average symmetric surface distance, "the average of all
the distances from points on the boundary of machine segmented region to the boundary of the
ground truth, and vice versa" ([@yeghiazaryan2018], Sect. 2.3.2, unnumbered in the copy read):

$$
\mathrm{ASSD}(A, B) = \frac{\sum_{a \in A} d(a, B) + \sum_{b \in B} d(b, A)}{|A| + |B|}. \tag{2}
$$

Every flagged cell is a point of the set; no boundary is extracted from the mask, because a
detected shock is already a thin layer (my choice). Schaal and Springel reduce their shock
zone, "typically 3–4 cells thick", to a shock surface of "a single layer of cells" in Sect. 2.3.3;
that step is not done here. A sharp jump between two cells therefore flags both of them, so
moving a sharp step by $s \ge 1$ cells gives, from Equation (2),

$$
\mathrm{ASSD} = \Bigl(s - \tfrac{1}{2}\Bigr)\Delta x, \tag{3}
$$

because each flagged cell's nearest partner is $s - 1$ or $s$ cells away. A sharp shock moved by
$s$ cells therefore scores half a cell less than $s$ cells, and the one-dimensional distance
between two shock positions $|x - x'|$ is recovered to within half a cell.

**Empty sets.** Equation (2) is undefined when a set is empty. Two empty sets score $0$: both
fields agree there is no shock (my choice). One empty set scores the length of the domain's
diagonal, $\sqrt{\sum_j (N_j \Delta x_j)^2}$, the worst-possible value that [@maierhein2024],
Suppl. Note 2.3, recommends for an undefined distance, naming the image diagonal; it exceeds
the distance between any two cell centres, so a missed or invented shock always scores worse
than a misplaced one. Both are conventions
([issue 102](https://github.com/khegazy/pde_metrics/blob/main/issues/102-shock-set-distance-empty-and-non-positive-conventions.md)).
Channels, of which pressure has one, are averaged.

**Other summaries, each its own bundle.** The same nearest-cell distances have other standard
summaries, and each is a sibling bundle importing this one's detector, `surface_distances` and
empty-set conventions: the Hausdorff distance, the larger of the two directed maxima
([@taha2015], Eq. (48), "generally sensitive to outliers"), in
[shock_set_hausdorff](../../metrics/shock_set_hausdorff/card.md); its 95th-percentile form, the
"HD95" of medical segmentation, in [shock_set_hausdorff95](../../metrics/shock_set_hausdorff95/card.md);
the mean average surface distance (MASD), the mean of the two directed means, which
[@maierhein2024], Suppl. Note 2.3, recommend over Equation (2) as the default boundary distance
when errors should be penalised by distance, in [shock_set_masd](../../metrics/shock_set_masd/card.md);
and Baddeley's Delta, the distance of binary images that spatial forecast verification uses, in
[shock_set_baddeley_delta](../../metrics/shock_set_baddeley_delta/card.md). The summaries
differ even for one shock in each field: a sharp step moved $s$ cells has a Hausdorff distance of
$s$ cells against $s - \tfrac{1}{2}$ for Equation (2), and once the two sets differ in size the
pooled mean of Equation (2) weights the larger set more than either directed mean does (my
derivations; the worked examples on those cards show both). The average distance of [@taha2015],
the larger of the two directed means, Eq. (50), is not built: no field here reports it as its
standard, and it is written up in
[MTR-shock_set_distance-other-surface-distance-summaries](https://github.com/khegazy/pde_metrics/blob/main/proposals/MTR-shock_set_distance-other-surface-distance-summaries.md).

### Boundary handling

The detector's stencil reaches one cell beyond the domain. There the field is extended by
repeating its edge value, a zero-gradient wall, so an edge cell compares itself with its one
inner neighbour; nothing wraps around. The distance transform measures straight across the
domain and never around it. On a periodic grid this misses a jump that sits exactly on the
seam and overstates the distance between two shocks on either side of it, so the metric is
exact on bounded domains and approximate on periodic ones. It takes no Fourier transform and
does not declare `requires_periodic`, and it runs on the bounded `sod_shock_tube`.

### How its field reports it

Three fields meet in this metric, and each reports it differently.

- **Shock detection in computational fluid dynamics** [@schaal2015]. The object is the set of
  shocked cells, a zone reduced to a surface one cell thick (Sect. 2.3.2-2.3.3), with a Mach
  number on each surface cell (Sect. 2.3.4). The finder is validated against analytic solutions
  (Sect. 3): on a Sedov-Taylor blast wave, a cross-section of the detected zone and surface
  against the analytic radius, and the detected surface area against time beside the analytic
  $4\pi R^2(t)$ (Sect. 3.1, Fig. 1, "a small systematic overestimation of ~5%"); and on ten shock
  tubes of Mach number 1.5 to 1000 (Table 1), the histogram of detected Mach numbers for each
  way of estimating them and the dissipated energy flux against the analytic one (Sect. 3.2,
  Fig. 2). The field reports where the detector fires against where the exact shock is, not a
  distance between two detected sets. `sod_shock_tube` is its shock-tube test; the card's first
  figure, the pressure line-out of each degraded field with its detected shock cells over the
  reference's, is the one-dimensional form of their cross-section (my reading). The Sedov-Taylor
  test needs two or three dimensions and is the dataset `sedov_taylor`;
  the Mach-number histogram needs the temperature or the velocity beside the pressure
  ([issue 096](https://github.com/khegazy/pde_metrics/blob/main/issues/096-several-fields-handed-to-one-metric.md);
  [MTR-shock_set_distance-full-shock-zone-detector](https://github.com/khegazy/pde_metrics/blob/main/proposals/MTR-shock_set_distance-full-shock-zone-detector.md)).
- **Medical image segmentation** [@taha2015]; [@yeghiazaryan2018]; [@maierhein2024]. The object
  is the set of surface distances between a segmentation and its reference, summarised per case
  by Equation (2), by the Hausdorff distance and its 95th percentile, or by the mean of the two
  directed means; the siblings above implement each. Implementations measure from the border of
  each mask ([@medpy], `__surface_distances`, by one erosion; [@metricsreloadedcode],
  `border_distance`); this bundle measures from every flagged cell, since a detected shock is already
  one or two cells thick. For an empty set, [@maierhein2024], Suppl. Note 2.3, give a general
  rule: set an undefined value to the worst possible value, for a distance the image diagonal.
  They give no rule for a reference and a prediction both empty, and the consortium's code
  returns NaN for a distance with any empty set and warns that it should be set to the worst
  value when aggregating ([@metricsreloadedcode], `measured_distance`). This bundle's two conventions
  are therefore its own
  ([issue 102](https://github.com/khegazy/pde_metrics/blob/main/issues/102-shock-set-distance-empty-and-non-positive-conventions.md)).
  The field's experiment is an annotated test set of many cases; the exact Sod solution is the
  nearest thing here, one known answer per frame.
- **Spatial forecast verification** [@gilleland2009]; [@ahijevych2009]. Its methods for
  gridded fields fall into four families, neighbourhood, scale separation, features-based and
  field deformation, compared on geometric cases with prescribed displacement, size and aspect
  errors and on real fields shifted by known amounts [@ahijevych2009]. For two binary fields the
  matching measure is a distance between binary images, Baddeley's Delta, "a mathematical
  displacement metric" [@gilleland2011], built as
  [shock_set_baddeley_delta](../../metrics/shock_set_baddeley_delta/card.md). The geometric
  cases exist for shock sets as pressure fronts of `advecting_blobs` (a straight stripe, a
  circle or an ellipse) and candidates that move, enlarge, stretch or rotate one front
  (`feature_population`; `docs/datasets/advecting_blobs.md`); the perturbed cases are the
  ladder's translations of a real two-dimensional shock, the bow shock of
  `kinet_supersonic_cylinder`.
  The field's other scores of thresholded fields, the fractions skill score over neighbourhood
  width (a neighbourhood method, [@roberts2008]) and the older categorical scores, the critical
  success index and the equitable threat score, are not built: on one one-dimensional shock in
  2048 cells the chance-hit term of the equitable threat score is negligible, so it is about the
  critical success index, which is a function of the overlap that
  [shock_mask_overlap](../../metrics/shock_mask_overlap/card.md) already ranks, and the
  fractions skill score against width is a step at the shift distance (reasoning, not a
  measurement). They wait for two-dimensional shock data
  ([issue 002](https://github.com/khegazy/pde_metrics/blob/main/issues/002-shocklet-dataset.md);
  [EXP-shock_set_distance-2d-shock-dataset](https://github.com/khegazy/pde_metrics/blob/main/proposals/EXP-shock_set_distance-2d-shock-dataset.md);
  [MTR-shock_mask_overlap-fractions-skill-score](https://github.com/khegazy/pde_metrics/blob/main/proposals/MTR-shock_mask_overlap-fractions-skill-score.md)).

**The experiments here.** The metric needs pressure; `kinet_re5e4`,
`forecast_re5e4` and `synthetic_ensemble` hold none, a skip derived from the data. Of the measured
runs it has run only on `sod_shock_tube`, an analytic check. These shock experiments with known
answers exist and have not been run for this card yet: the exact Sod solution at a shifted time,
which displaces each wave by its own speed and keeps every jump (`sod_shock_tube` with
`'+dataset.reader.candidate={time_offset:dt}'`; `docs/datasets/sod_shock_tube.md`); NeurDE's Sod
grid sequence scored against the exact solution (`kinet_sod_refinement`); the Sedov–Taylor blast wave and Noh's problem, closed circular shocks
oblique to the grid everywhere, each with a time-offset candidate (`sedov_taylor`, `noh`); the
geometric fronts of `feature_population`; the bow shock of `kinet_supersonic_cylinder`; a
solver's straight shocks oblique to the grid at 30 and 45 degrees against their exact solution
(`kinet_oblique_riemann_30deg`, `kinet_oblique_riemann_45deg`); and a solver's pattern of several
interacting shocks with no exact answer (`kinet_double_mach_reflection`). NeurDE
([`khegazy/kinet`](https://github.com/khegazy/kinet) on GitHub) was previously named kinet; the
configuration names, the reader `kinet_raw` and the data paths keep the old name.

## Performance

<!-- GENERATED performance: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

![the point sets behind the number, each degraded set over the reference's, as its field draws them](_generated/companion_points__field-pressure.svg)

*As this metric's own field draws it.* The point set behind shock_set_distance on pressure, one panel per stored variant, on shared axes. Grey rings are the clean level's set of the same frame, the reference's, drawn under every panel. The lines are the field's line-out on this one-dimensional grid against the cell index, the clean level's in grey. Triangles on a panel's edge are points with an infinite coordinate. Only the first 4 of the 5 stored sets are drawn, in time order; every set is in data/error_maps.npz.

![how the metric responded to each degradation, by field: rank correlation, separation of neighbouring strengths, damage per unit of field change, and the bound on its largest response](_generated/sensitivity_profile.svg)

Four measured statistics for shock_set_distance, one row per degradation grouped by family and one marker per field. From left: the rank correlation between the metric and the applied strength within a frame, with the line showing the resampling interval; the separation of neighbouring strengths as Cliff's delta, where 0 means the metric cannot tell one strength from the next and the faint ticks at 0.12, 0.28 and 0.42 are Vargha and Delaney's small, medium and large anchors, for scale and not as grades; the damage charged per unit of field change at the harshest strength; and the upper confidence bound on the largest damage, beside the fixed margin of 0.05. A hollow marker is a field and degradation on which that bound lies below the margin, so the response is provably small. A missing marker is a statistic the analysis withheld, as the rank correlation is on an axis the metric is invariant to.

![median damage against severity level, one panel per degradation family and field, on one shared scale](_generated/response_curves.svg)

Median damage over frames against severity level for shock_set_distance, one row per family of degradation and one column per field, on one shared scale. The solid grey line is damage 1, the anchor (by default the field's own mean); the dotted black line is the damage assigned to the fake prediction with the right spectrum, where the run included it. The hollow black ring marks the first level at which the metric has moved a tenth of the way to the anchor. Hollow grey markers are strengths excluded for repeating a milder one or for doing nothing. Degradations with three or fewer usable levels are drawn as markers only; points beyond 2 either side are drawn as triangles at the edge. Damage is negative where a degradation moves the metric away from the anchor, as noise raises a single-field quantity the field's mean sets to zero.

**Trend: does the response follow the degradation?**

| test family | field | degradations | rank correlation | fraction of frames in order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| Displacement | pressure | 2 | 0.986 to 1 | 0 to 1 | 0.5 to 1 |
| Cell-value distortion | pressure | 2 | 0.775 | 0 | 0.5 |
| Resolution loss | pressure | 3 | 0.775 | 0 | 0.5 |
| Smoothing | pressure | 4 | — | — | — |
| Spectral filtering | pressure | 5 | -1 to 1 | 0 to 0.1 | 0.45 to 0.55 |
| Noise | pressure | 2 | 0.707 to 0.949 | 0 | 0.5 |

**Reactivity: how far does it move?**

| test family | field | change from clean at the harshest strength | elasticity | first strength detected |
|---|---|---|---|---|
| Displacement | pressure | — | 1.4 | level — |
| Cell-value distortion | pressure | — | — | level 4 |
| Resolution loss | pressure | — | 6.16 | level 2 |
| Smoothing | pressure | — | — | level — |
| Spectral filtering | pressure | — | — | level — |
| Noise | pressure | — | — | level 3 |
| trap test: fake prediction, right spectrum | pressure | — | — | damage 1 |

**Consistency: how much does it vary from snapshot to snapshot?**

| test family | field | consistency, in the strength's units | snapshots per independent block |
|---|---|---|---|
| Displacement | pressure | 0 | 1 |
| Cell-value distortion | pressure | 0 | 1 |
| Resolution loss | pressure | 3.91 to 7.11 | 1 |
| Smoothing | pressure | — | 1 |
| Spectral filtering | pressure | 0.316 to 1.64 | 1 |
| Noise | pressure | 0.141 to 0.178 | 1 |

One row per family of degradation and physical field; a cell gives the range over the degradations in that family. **Trend.** The rank correlation is the Spearman correlation between the strength and how far the metric has moved from its value on the undegraded field of the same frame, in the one direction it moves under that degradation, computed inside a single frame. A value of 1 means every strength moved it further than the last in every frame, whichever way it moves; a response that scatters to both sides scores near 0. The fraction of frames in order counts the frames with no exception. The weakest gap is the smallest Mann-Whitney overlap between two neighbouring strengths across frames: 1 means they never overlap, 0.5 that they cannot be told apart. **Reactivity.** The change from clean is the median, at the harshest strength, of the departure from the undegraded value of the same frame over the size of that value: 0.3 means 30%. It does not exist for this metric, whose undegraded value is exactly zero; the damage below is its relative reading. The elasticity is the percentage change of that departure per percentage change in strength over the mildest strengths. First strength detected is the mildest at which the metric has moved a tenth of the way to the anchor; **damage** reads that 0-to-1 scale as a number. A dash means the measurement is not defined there. A metric's reactivity scales with the power it is expressed in: mean squared error's elasticity is twice root-mean-square error's, though the two carry the same information, so compare magnitudes across metrics with that in mind. **Consistency** is how much the response varies from snapshot to snapshot relative to its size, in the strength's units; the snapshots of one trajectory are correlated, and the last column is how many consecutive snapshots one independent block spans.

These tables report what was measured and grade none of the measurements. What the numbers mean for this metric is written in the subsections below, beside the test that produced each number.

**Profile.**

| field | selectivity | charges most for | charges least for | response provably below 0.05 at 90% on | elasticity to a sub-pixel shift, against severity (distance) | compute cost (x cheapest in this run) |
|---|---|---|---|---|---|---|
| pressure | 0.939 | `coarsen_bandlimited` | `band_attenuate` | `band_attenuate` `subsample` `translate_subpixel` `translate_x` | — | 111 |

One row per physical field. **Selectivity** is how concentrated the metric's response is on a few degradations, measured per unit of field change: 0 means it charges every degradation the same, as mean squared error does by construction, and values toward 1 that one degradation carries most of it. **Charges most and least for** name the two ends of that profile. **Response provably below** lists degradations on which the upper confidence bound of the largest damage lies below the margin -- an equivalence test, so an entry says the response is provably small, not merely not significant; a dash means no degradation met the bound. **Elasticity** is the slope of log damage against log shift over the smallest shifts: 1 means damage grows in proportion to the shift, 2 with its square. **Compute cost** is wall-clock per evaluation over the cheapest metric and field in the same run.

<!-- END GENERATED performance -->

## Intuition

The metric asks where the shocks are, not what values the field takes. A shock is a thin layer
across which the pressure jumps; a prediction can get its strength exactly right and still
place it a few cells off. A cell-by-cell error charges that twice, once where the shock should
be and once where it is. This metric finds the shocks in both fields and reports how far
apart they lie, as a length.

It works in two steps. First, a cell counts as shocked when the pressures on its two sides
differ by a factor of at least 1.805, the pressure jump across the weakest shock the detector
reports, one moving at 1.3 times the speed of sound. A smooth pressure change spread over many
cells never reaches that factor between neighbours, and a contact surface, where only the
density jumps, has no pressure jump at all. Second, every shocked cell in each field is
measured to the nearest shocked cell of the other field, and all of those distances are
averaged.

A worked example on eight cells of unit width, one row each:

```
reference   1    1    1    1    0.1  0.1  0.1  0.1     shocked cells: 4th and 5th
candidate   1    1    1    1    1    1    0.1  0.1     shocked cells: 6th and 7th
```

The jump of a factor ten flags the two cells on either side of it. The reference's shocked
cells are 2 and 1 cells from the nearest shocked candidate cell, and the candidate's are 1 and
2 cells from the reference's, so the result is 6 / 4 = 1.5 cells. Moved by one cell instead,
the two pairs share a cell and the result is 0.5. A candidate with no jump at all would score
the length of the domain, 8 cells.

The metric ignores everything except where the detector fires: the strength of a shock, the
state on either side of it, and every smooth part of the field.

## Reading the output

- **Range and units.** From 0 to the length of the domain's diagonal, in the units of the grid
  spacing: on the unit-length Sod tube, 0 to 1. NaN when either field is NaN or infinite
  anywhere.
- **Direction.** Lower is better; 0 means the two fields have their shocks in the same cells,
  or both have none.
- **What a value means.** Below the diagonal, the value is a distance between shocks that
  both fields have: half a cell less than the shift, for one sharp shock moved by a whole
  number of cells (Equation (3)). Exactly the diagonal means one field has a shock and the
  other has none, which is a different failure from a misplaced shock, and the value should
  be read as a flag rather than as a distance. A value between a few cells and the diagonal
  usually means the detector flagged cells away from any shock, for example in noise.
- **Valid comparisons.** Values on one grid and one domain compare directly. Across grids,
  divide by the spacing, because a shock captured on a coarser grid spans more cells. Across
  domains, the empty-set value changes with the diagonal, so compare only values below it.
- **The damage scale.** The repository's damage 1 is the score of the field's spatial mean,
  which has no shock, so it is the diagonal, and damage is the value as a fraction of the
  diagonal. A shock misplaced by a few cells is therefore a damage of a few thousandths on a
  2048-cell grid, which the harness's equivalence test reads as a provably small response
  although the metric followed the shift exactly. Read the value in cells, not the damage, for
  a misplaced shock.
- **Companions.** Two, both properties of one field, stored for the candidate on the frames
  `report.error_map` names and on their clean level, the reference: `shock_set_distance`, the
  detected shock cells as rows of (cell index along the first grid axis, pressure there), and
  `shock_set_distance.profile`, the pressure itself. The card's first figure draws each variant's
  profile over the reference's with both sets of detected cells marked on it.

## Limitations

- **A smeared shock disappears.** The detector compares the two neighbours of a cell only. If
  the log pressure rises linearly across a shock of width $w$ cells, the two neighbours see
  $2/w$ of its jump, so Sod's shock, a pressure ratio of 3.03, is no longer flagged once it is
  wider than $2 \ln 3.03 / \ln 1.805 = 3.8$ cells (my estimate), and the score jumps to the
  diagonal. Schaal and Springel's criterion is local in the same way [@schaal2015]; it is their
  Mach-number estimate, not their detection, that reads the states of the cells just outside
  the shock zone (their Sect. 2.3.3).
- **A failure of positivity is invisible.** A cell beside a zero or negative pressure is never
  flagged, so a prediction whose pressure goes non-positive away from the shock scores as if
  that region were smooth, and one whose pressure is non-positive everywhere scores like a
  missed shock. Positivity is an admissibility property for a separate check, not something
  this distance measures
  ([issue 102](https://github.com/khegazy/pde_metrics/blob/main/issues/102-shock-set-distance-empty-and-non-positive-conventions.md)).
- **No compression gate.** Without the velocity divergence, any steep enough pressure change
  is flagged, compressive or not, and noise whose cell-to-cell ratio exceeds 1.805 is flagged
  as shocks. A sensor gated on dilatation, as Ducros et al. propose for shock capturing in
  turbulence [@ducros1999], would reject both, but needs the velocity
  ([issue 096](https://github.com/khegazy/pde_metrics/blob/main/issues/096-several-fields-handed-to-one-metric.md)).
- **A fixed equation of state.** The threshold uses $\gamma = 1.4$ whatever the gas, including
  on a Sod run that overrides the reader's $\gamma$. For $\gamma$ between 1.1 and 2 the ratio $R$
  moves only between 1.72 and 1.92, but a dataset of another gas shifts the weakest shock
  reported.
- **One cell decides between a distance and a flag.** The value jumps from the diagonal to an
  ordinary distance as soon as the candidate has a single flagged cell anywhere. A smeared
  shock that the detector misses scores the diagonal, while a harsher degradation that happens
  to leave some cell flagged scores a distance well below it, so it can score better; the
  ideal low-pass filter does this on Sod (Spectral filtering, below).
- **Pooling favours the larger set.** Equation (2) weights each direction by its number of
  points, so a candidate with many spurious detections is scored mostly by how far they lie
  from the true shock, and a missed weak shock beside a strong one barely moves the value.
  [shock_set_masd](../../metrics/shock_set_masd/card.md) weighs the two directions equally.
- **Only one dimension is evidenced.** The distance transform and the detector are written
  for any number of dimensions, but the only dataset with a shock is the one-dimensional Sod
  tube, where each field has one shock. Many shocklets in two or three dimensions, the case
  this metric is meant for, are untested
  ([issue 002](https://github.com/khegazy/pde_metrics/blob/main/issues/002-shocklet-dataset.md)).
  Matching objects between forecast and observation before measuring their distances, as
  weather verification does [@davis2006a], is not done here: every shocked cell is matched to
  the nearest one, whichever shock it belongs to.

## Results

<!-- GENERATED run: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

Measured on `sod_shock_tube`, frames 0 to 9 (10 frames of an analytic check: evidence that the metric locates and scores a known shock correctly, and nothing about turbulence), on the 2048 analysis grid, seed 20260807, at commit `adbdc88e4950`. Run `comparison_1793812304`.

Every number in this section comes from that one run. Regenerate with `python -m fmeval.cards evidence <name> --results results/comparison_1793812304`.

<!-- END GENERATED run -->

<!-- GENERATED experiments: written by `python -m fmeval.cards catalog`, do not edit -->

**Across the experiments.**

| experiment | what a run on it is evidence of | on this card |
|---|---|---|
| `kinet_re5e4` | developed flow | not applicable: needs pressure, which this dataset does not provide |
| `synthetic_ensemble` | a calibrated null: evidence that the estimator computes what it claims to compute, and nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `sod_shock_tube` | an analytic check: evidence that the metric locates and scores a known shock correctly, and nothing about turbulence | measured, run `comparison_1793812304`: the main results |
| `forecast_re5e4` | real predictions scored against their targets at each prediction step; the targets are the archived 256^2 run of this flow, which differs from the 2048^2 run kinet_re5e4 now reads by up to 6% of the rms velocity and half the rms vorticity, so a score says how well a prediction reproduces that run; who produced the predictions, a trained model or a coarser solver, is not recorded | not applicable: needs pressure, which this dataset does not provide |
| `kinet_re5e4_512` | the developed flow of kinet_re5e4 stored on 512^2 cells: the same 2048^2 simulation, block-averaged by four instead of eight, at the same times | not applicable: needs pressure, which this dataset does not provide |
| `kinet_hit_re12p5k` | decaying two-dimensional isotropic turbulence at Re = 1.25e4, simulated on 1024^2 cells and stored coarse-grained to 256^2, one realisation per run | not applicable: needs pressure, which this dataset does not provide |
| `kinet_hit_re25k` | decaying two-dimensional isotropic turbulence at Re = 2.5e4, simulated on 1024^2 cells and stored coarse-grained to 256^2, one realisation per run | not applicable: needs pressure, which this dataset does not provide |
| `kinet_hit_re50k` | decaying two-dimensional isotropic turbulence at Re = 5e4, simulated on 1024^2 cells and stored coarse-grained to 256^2, one realisation per run | not applicable: needs pressure, which this dataset does not provide |
| `burgers` | an analytic check: the exact Cole-Hopf solution of one-dimensional viscous Burgers' equation, a steepening front smoothed by viscosity, and nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `sedov_taylor` | an analytic check: the exact cylindrical Sedov-Taylor blast wave, a shock oblique to the grid at every angle, and nothing about turbulence | not yet run |
| `noh` | an analytic check: the exact cylindrical Noh implosion, a circular shock of constant strength, and nothing about turbulence | not yet run |
| `feature_population` | an analytic check: one static field of isolated bumps, vortices and pressure fronts with known answers, and nothing about turbulence | not yet run |
| `transport_pairs` | an analytic check: density pairs at an exactly known quadratic Wasserstein distance, and nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `advecting_blobs` | an analytic check: three Gaussian density bumps carried at different constant velocities, their exact solution known at every time, and nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `random_field` | a known-statistics null: independent Gaussian random fields of a prescribed spectrum, whose increment statistics are known exactly, and nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `helmholtz_mixture_2d` | an analytic check: a Taylor-Green vortex plus an exact acoustic mode, its solenoidal and dilatational parts known in closed form (its vorticity, the vortex's alone, is one pattern scaled in time), and nothing about turbulence | not yet run |
| `kinet_taylor_green_diffusive` | a grid sequence: a lattice-Boltzmann solver's Taylor-Green vortex at Re = 50 scored against the exact solution on its own 64^2 to 512^2 cells under diffusive scaling, where the error falls at order 2; its frames are one pattern scaled in time, and it says nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `kinet_taylor_green_fixed_mach` | a grid sequence: a lattice-Boltzmann solver's Taylor-Green vortex at Re = 50 scored against the exact solution on its own 64^2 to 512^2 cells at a fixed Mach number of 0.1, where the Mach-number error holds the error at a floor (order about 0); its frames are one pattern scaled in time, and it says nothing about turbulence | not applicable: needs pressure, which this dataset does not provide |
| `kinet_sod_refinement` | a grid sequence: a lattice-Boltzmann solver's Sod shock tube at gamma = 1.4 scored against the exact solution on its own 751, 1501 and 3001 nodes, where the density error falls at order about 0.67 in L1 and 0.3 to 0.4 in L2; nothing about turbulence | not yet run |
| `kinet_shear_layer_refinement` | a lattice-Boltzmann solver's Re = 5e4 shear layer on 128^2 or 256^2 cells scored against the same run on 512^2 cells, block-averaged onto the coarser cells: a solver's departure from a finer grid of itself, not from an exact solution, on grids not in the asymptotic range | not applicable: needs pressure, which this dataset does not provide |
| `kinet_shear_layer_ensemble` | a physical ensemble of three cases: 16 perturbed lattice-Boltzmann runs of the Re = 5e4 shear layer scored against a 17th, fixed as the truth, from each of three start states, along lead times over which the spread grows 2- to 16-fold; one truth's calibration scatters (over the 51 possible truths the velocity error-to-variance ratio spans 0.64 to 2.00 at the longest lead), so a calibration score here is one case of that scatter, not a test of calibration | not applicable: needs pressure, which this dataset does not provide |
| `kinet_supersonic_cylinder` | the bow shock of a steady Mach 1.8 lattice-Boltzmann flow past a cylinder, read in a window upstream of the body that holds the shock and none of the body or the wake, its downstream and side faces cuts declared Neumann; nothing about turbulence | not yet run |
| `kinet_hit_re12p5k_candidates` | decaying two-dimensional isotropic turbulence at Re = 1.25e4: one lattice-Boltzmann rerun degraded on purpose (a coarser grid, a wrong viscosity or plain BGK collision, named by the run's candidate file) scored against the 1024^2 realisation it started from, whose undegraded rerun on 1024^2 reproduces it to the bit | not applicable: needs pressure, which this dataset does not provide |
| `kinet_hit_re25k_candidates` | decaying two-dimensional isotropic turbulence at Re = 2.5e4: one lattice-Boltzmann rerun degraded on purpose (a coarser grid, a wrong viscosity or plain BGK collision, named by the run's candidate file) scored against the 1024^2 realisation it started from, whose undegraded rerun on 1024^2 reproduces it to the bit; or, as openfoam.h5, an independent incompressible finite-volume run on 512^2 (OpenFOAM), not converged, whose density is exactly 1 and which is scored on velocity and vorticity only | not applicable: needs pressure, which this dataset does not provide |
| `kinet_hit_re50k_candidates` | decaying two-dimensional isotropic turbulence at Re = 5e4: one lattice-Boltzmann rerun degraded on purpose (a coarser grid, a wrong viscosity or plain BGK collision, named by the run's candidate file) scored against the 1024^2 realisation it started from, whose undegraded rerun on 1024^2 reproduces it to the bit | not applicable: needs pressure, which this dataset does not provide |
| `kinet_isentropic_vortex_mu1em5` | a grid sequence: a finite-volume solver's isentropic vortex (viscosity 1e-5) scored against the inviscid exact solution on its own 64^2, 128^2 and 256^2 cells after one period, where the error falls at order about 2 (1.7 to 2.4 over metrics, fields and pairs); one time per run, and nothing about turbulence | not yet run |
| `kinet_isentropic_vortex_mu1em7` | a grid sequence: a finite-volume solver's isentropic vortex at viscosity 1e-7, nearly the inviscid exact solution it is scored against, on its own 256^2 and 512^2 cells after a quarter period, where the error falls at order 1.94 to 2.00; one time and one pair of grids, and nothing about turbulence | not yet run |
| `kinet_oblique_riemann_30deg` | a finite-volume solver's Sod tube rotated to 30 degrees in a square, on 200^2 and 400^2 cells, scored against the exact solution along the normal in a window clear of the faces: straight shock, contact and rarefaction oblique to the grid, one time per run; nothing about turbulence | not yet run |
| `kinet_oblique_riemann_45deg` | a finite-volume solver's Sod tube rotated to 45 degrees in a square, on 200^2 and 400^2 cells, scored against the exact solution along the normal in a window clear of the faces: straight shock, contact and rarefaction along the grid's diagonal, one time per run; nothing about turbulence | not yet run |
| `kinet_double_mach_reflection` | a finite-volume solver's double Mach reflection at a viscosity (0.01) large enough that it is a viscous flow, not the inviscid benchmark picture: an incident, a reflected and a Mach-stem shock meeting at a triple point, with no exact answer, on 480 x 120 cells read in the window x < 3.2 with every face declared Neumann; nothing about turbulence | not yet run |
| `kinet_forced_re40k` | developed flow, statistically stationary: lattice-Boltzmann two-dimensional turbulence at Mach 0.1 forced at wavenumbers 31 to 33 of a 1024^2 box with a linear drag (a 2048^2 run block-averaged to it), read on a 256^2 grid; an inverse range of under a decade (slope -1.52 over shells 6 to 28) and a short steep direct range (slope -4.50 over shells 40 to 120), not the textbook -5/3 and -3 | not applicable: needs pressure, which this dataset does not provide |

One row per dataset a card may cite (`configs/cards/default.yaml`). *Measured* names the run the card cites: the main results are `## Performance` and the subsections below, and every other run has its own subsection headed with its dataset. *Not applicable* gives the reason: one that follows from what the metric declares and what the dataset offers, or one a person wrote on the card (`not_run` in `card.yaml`) because the result would carry no information. *Not yet run* means the metric can run there and the card cites no run on it yet.

<!-- END GENERATED experiments -->

### Smoothing

[gaussian_blur](../../degradations/gaussian_blur/card.md) ·
[box_blur](../../degradations/box_blur/card.md)

<!-- GENERATED results_smoothing: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `box_blur` | pressure | 4 | — | — | — |
| `disk_blur` | pressure | 3 | — | — | — |
| `epanechnikov_blur` | pressure | 3 | — | — | — |
| `gaussian_blur` | pressure | 4 | — | — | — |

<!-- END GENERATED results_smoothing -->

Every calibrated blur smears Sod's shock beyond the detector's reach, so the candidate has no
shock and every strength of the four blurs in the table scores the diagonal, 1, the empty-set
convention, in every frame. The values are equal across strengths, so no rank correlation is
defined. This axis tests only whether the metric notices that the shock is gone, which it does
at the mildest strength; it says nothing about distance. The median blur is absent from the
table: it left Sod's pressure unchanged at every strength (a median filter keeps a step), the run
excluded it as doing nothing, and it scored 0 there.

### Spectral filtering

[lowpass_ideal](../../degradations/lowpass_ideal/card.md) ·
[highpass_ideal](../../degradations/highpass_ideal/card.md)

<!-- GENERATED results_spectral: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `band_attenuate` | pressure | 4 | — | — | — |
| `highpass_butterworth` | pressure | 2 | 1 | 0.1 | 0.55 |
| `highpass_ideal` | pressure | 1 | — | — | — |
| `lowpass_butterworth` | pressure | 2 | — | — | — |
| `lowpass_ideal` | pressure | 2 | -1 | 0 | 0.45 |

<!-- END GENERATED results_spectral -->

The spectral filters mostly decide between "shock flagged" and "no shock flagged", the two
plateaus of the empty-set convention. A high-pass filter keeps the pressure jump but raises
the pre-shock pressure level, so the ratio across the intact shock falls below the detector's
threshold and the shock goes unflagged; any operator that raises the pressure level without
removing the jump does the same. Few of these strengths are distinct experiments on Sod's
pressure (the run excludes the repeats). `band_attenuate` leaves the flagged cells where they
were and scores 0 at every strength, which is why the Profile lists it as provably small and as
the degradation charged least for. The rank correlation of 1 under `highpass_butterworth` comes
from the first frame alone (fraction of frames in order 0.1): there its milder distinct strength
leaves the shock flagged and scores 0 and the harsher scores the diagonal, while every other frame
scores the diagonal at both. The rank correlation of −1 under `lowpass_ideal` is
that switch running backwards in a single frame: only in the first frame does the harsher
distinct strength leave a flagged cell, far from the true shock, and score an ordinary distance,
0.280 in `_generated/fingerprint.json`, instead of the diagonal the milder strength scores; every
other frame scores the diagonal at both strengths and ties. The metric is not monotone under
these filters, and the declaration `monotone_under_smoothing=False` says so.

### Displacement

[translate_x](../../degradations/translate/card.md) ·
[translate_subpixel](../../degradations/translate_subpixel/card.md)

<!-- GENERATED results_geometric: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `translate_subpixel` | pressure | 6 | 0.986 | 0 | 0.5 |
| `translate_x` | pressure | 5 | 1 | 1 | 1 |

<!-- END GENERATED results_geometric -->

This is the test the metric is built for, and it follows both translations in every frame. The
whole-cell translation is ranked perfectly, and its values are Equation (3) exactly at every
strength: the largest, 0.00757 in `_generated/fingerprint.json`, is the largest shift less half
a cell in units of the tube's length. The sub-pixel shift is ranked at 0.986 in every frame:
its two smallest shifts leave the flagged cells where they were and score 0, a tie; a shift of
half a cell places the step on a cell centre, which flags one cell where the reference flags two,
and scores a third of a cell; from one cell on the flagged pair moves in whole-cell steps, up to 0.00171
at the largest. The elasticity of 1.4 in the Reactivity table is that half-cell offset: the
slope of $\log(s - \tfrac{1}{2})$ against $\log s$ over the shifts of 1, 2 and 4 cells is 1.40
(my arithmetic from Equation (3)), where a value proportional to the shift would give 1. The
damage column of the profile reads both axes as provably small, because damage here is a
fraction of the domain's diagonal (Reading the output); that is a statement about the scale,
not a failure to respond.

The first figure under Performance draws this test the way the field reads a detected front, as
a line-out: in the last frame, each panel is the pressure translated by 1, 2, 4 and 8 cells over
the reference's in grey, and the two flagged cells on either side of the jump move with the
step by exactly the shift, while the reference's pair stays put. The detector finds the same
pair of cells in every translated copy, which is what makes the values above exact.

### Resolution loss

[coarsen](../../degradations/coarsen/card.md)

<!-- GENERATED results_resolution: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `coarsen` | pressure | 4 | 0.775 | 0 | 0.5 |
| `coarsen_bandlimited` | pressure | 4 | 0.775 | 0 | 0.5 |
| `subsample` | pressure | 4 | 0.775 | 0 | 0.5 |

<!-- END GENERATED results_resolution -->

Block averaging moves the shock to a block edge, by an amount set by where the block
boundaries fall rather than by the factor alone, so the value rises with ties: in every frame
two neighbouring factors score the same, and no harsher factor scores below a milder one (this
run's `results.csv`), which holds the rank correlation at 0.775 on all three. The staircase
`coarsen` and `subsample` score alike at the three mildest factors. At factor 16 `subsample`
keeps a flagged pair, up to 0.00464, while `coarsen` loses the shock in three of the ten frames
and scores the diagonal there. The band-limited reconstruction smears the jump, so from its
second factor most frames lose the shock and from its third every frame does, which is why the
profile names `coarsen_bandlimited` as the degradation the metric charges most for per unit of
field change.

### Noise

[additive_noise](../../degradations/additive_noise/card.md)

<!-- GENERATED results_stochastic: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `additive_noise` | pressure | 4 | 0.949 | 0 | 0.5 |
| `multiplicative_noise` | pressure | 5 | 0.707 | 0 | 0.5 |

<!-- END GENERATED results_stochastic -->

The two weakest noise amplitudes leave the detector's output unchanged and score 0; the two
strongest create false shocks wherever the noise's cell-to-cell pressure ratio passes the
threshold, and the value rises to at most 0.235. Every frame ranks the four amplitudes the same
way, and the worst frame's rank correlation is 0.949, the ties at the two weakest amplitudes
being all that keeps it below 1. Multiplicative noise does the same one amplitude later: its
three weakest amplitudes score 0 in every frame, the fourth flags false cells in two frames only,
and the fifth in every frame, up to 0.375; the ties leave its rank correlation at 0.707. No value
of either reaches the diagonal, so the candidate always keeps a shock set; the rise measures the
false detections' distance from the true shock, not a displaced shock.

### Cell-value distortion

[gain](../../degradations/gain/card.md) ·
[bias](../../degradations/bias/card.md)

<!-- GENERATED results_pointwise: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| degradation | field | strengths | rank correlation | fraction of frames in the right order | weakest gap between neighbouring strengths |
|---|---|---|---|---|---|
| `bias` | pressure | 4 | 0.775 | 0 | 0.5 |
| `gain` | pressure | 4 | 0.775 | 0 | 0.5 |

<!-- END GENERATED results_pointwise -->

Neither operator moves the shock, and the metric reads them as it reads every degradation: by
whether the detector's verdict changes. In every frame the three milder strengths of each
score exactly the clean value, 0, because the detector flags the same cells as on the
reference; at the harshest strength of each it flags none, and the empty-set convention charges
the diagonal, 1, the anchor's value (the run's `results.csv`). The damage is therefore 1, the
first strength detected is level 4, and the rank correlation of 0.775 in every frame is what
three tied strengths followed by one step give. The metric is invariant to a gain or an offset
until the verdict flips and then moves by its whole range, so its value says nothing about how
large the amplitude or level error is.

Why the verdict flips, from the reader's exact solution with the two operators applied as
their code applies them (this card's arithmetic, not a run output, checked in all ten frames):
the harshest offset raises the pressure on both sides of the shock by the same amount, which
lowers their ratio below $R$ of Equation (1); the harshest gain pushes the undisturbed gas ahead
of the shock to a negative pressure, and a cell beside a non-positive pressure is never flagged
(Limitations, "A failure of positivity is invisible"). The milder gains raise the ratio across
the shock and change nothing the detector reports. The trap tests' closest real degradation,
`bias=0.5`, is this same loss of the shock.

### Trap tests

[gaussian_impostor](../../degradations/gaussian_impostor/card.md) ·
[uncorrelated](../../degradations/random_large_translation/card.md)

<!-- GENERATED results_canaries: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| field | damage assigned to the fake prediction | closest real degradation | damage of the reference moved far away | value on the anchor |
|---|---|---|---|---|
| pressure | 1 | `bias=0.5` | 0.539 | 1 |

The fake prediction here has exactly the reference field's amplitude spectrum and completely scrambled structure. Damage 1 is what the anchor scores, by default the reference's own spatial mean, a prediction that knows the mean and nothing else. The damage column therefore says how close to useless this metric considers that fake prediction: a low number means the metric was fooled. The third column translates the same number into an ordinary degradation whose damage the fake prediction matches, which is easier to picture. The fourth is the reference moved by a large random offset, the right statistics in the wrong place; where a field's energy sits in its largest scales that copy stays partly correlated with the reference, so it is not the score of an unrelated field.

<!-- END GENERATED results_canaries -->

The fake prediction with the right spectrum scores damage 1 in the median frame: in most frames
the detector finds no shock in it, and the empty-set value is charged. In some frames it does
have flagged cells, where its pressure passes the threshold ratio between neighbours, and its
value falls as low as 0.0782 in `_generated/fingerprint.json`, so the metric is not fooled in
the median but can be in a single frame. The reference moved far away scores a damage of 0.539: on a tube with walls that copy is
a mirrored window, whose shock lies elsewhere in the tube, and the metric reports how far.

### Compared with the other metrics

<!-- GENERATED results_summary: written by `python -m fmeval.cards evidence shock_set_distance --results results/comparison_1793812304`, do not edit -->

| compared with | pressure |
|---|---|
| `shock_set_baddeley_delta` | 1 |
| `shock_set_masd` | 1 |
| `shock_set_hausdorff95` | 0.999 |
| `shock_set_hausdorff` | 0.998 |
| `nrmse` | 0.698 |
| `rmse` | 0.698 |
| `mse` | 0.698 |
| `vrmse` | 0.697 |
| `max_error` | 0.68 |
| `mae` | 0.644 |
| `shock_mask_overlap` | -0.881 |

Rank correlation over every degradation, computed separately for each physical field on the median value at each combination of degradation and strength, with the undegraded reference excluded. A dash marks a metric that does not run on that field. Two metrics correlating near 1 put the degradations in the same order, but the two may still weight those degradations very differently. A correlation near 1 therefore means the two metrics are redundant for ranking models, not that the two are interchangeable as training losses.

<!-- END GENERATED results_summary -->

On Sod's pressure, the only field this metric runs on, the other shock-set distances order the
degradations most like it: `shock_set_masd` and `shock_set_baddeley_delta` at 1,
`shock_set_hausdorff95` at 0.999 and `shock_set_hausdorff` at 0.998. The pointwise errors agree
only moderately, `rmse`, `mse` and `nrmse` at 0.698, `vrmse` at 0.697, `max_error` at 0.68 and
`mae` least, at 0.644. `shock_mask_overlap` reads −0.881, strong agreement in the opposite
sign, since the overlap falls where a distance rises. My reading, not a measurement: on Sod
most degradations either keep the shock in place or lose it, so any metric built on the same
detector sorts them alike; the pooling that sets this distance apart from `shock_set_masd`
moves its values under noise (that card's Noise section) more than its order.

## References

\bibliography
