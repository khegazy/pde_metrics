"""Can the harness carry the metrics that come next?

The existing contract tests hold the *registered* metrics to their declarations. This file
asks the complementary question: if a colleague sits down tomorrow and implements the
first-wave candidates from CLAUDE.md -- NM-2, BD-1, PS-4 -- does the harness carry them
without a code change, and does the acceptance protocol behave the way the documentation
says it will?

Every metric here is registered for the duration of one test, under a private name, and removed
again: the point is to exercise the extension surface as an outside contributor meets it. Where a
candidate has since become a bundle, its registered code is reused rather than copied, so the
two cannot drift; the rest stay test-only.

Two of these tests are the interesting ones scientifically:

* ``test_h_minus_one_is_more_displacement_tolerant_than_the_l2_baseline`` checks that the
  harness can actually *demonstrate* the central claim -- that a negative-Sobolev norm
  beats L2 on the double penalty -- rather than merely hosting both.
* ``test_the_impostor_is_scored_perfectly_by_a_spectrum_only_metric`` checks the IN-4
  canary against the class of metric AGENTS.md says it is aimed at.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from degradations import registry as deg_registry
from fmeval import analysis as an
from fmeval import io as fio
from fmeval.context import COMPANION_KEY, fluctuation_energy
from fmeval.data.base import TimeSelection
from fmeval.data.kinet_raw import KinetRawTrajectory
from fmeval.derived import RecomputingTrajectory
from fmeval.ladder import build_ladder
from fmeval.pipeline import DatasetInfo, run
from metrics import registry as metric_registry
from metrics.h_minus_one.metric import h_minus_one
from tests.conftest import SyntheticTrajectory, make_ctx, synthetic_field

SHAPE: tuple[int, int] = (32, 16)  # non-square; large enough for a spectral ladder


# The candidates registered below reuse the registered bundles' code -- `h_minus_one` from its
# bundle, the shell spectrum from `spectrum_l2` -- under a temporary name, which exercises the
# extension surface exactly as an outside contributor meets it without a second copy of the
# mathematics drifting from the first.


# --- the extension surface -----------------------------------------------------------------


def test_a_ctx_using_pairwise_metric_needs_no_harness_change(temporary_metric):
    """NM-2 registers, discovers its ctx, and runs through the pipeline as documented.

    The whole claim of the registry is that a metric is one decorated function and no edit
    anywhere else. This exercises that for the first-wave candidate that actually needs
    ``ctx`` -- it must read the grid spacing to build wavenumbers, so it cannot be written
    as the two-line ``mae(a, b)`` the simplest path covers.
    """
    temporary_metric(name="_h_minus_one", arity="pairwise",
                     fields=("*",), units="field", symmetric=True)(h_minus_one)
    spec = metric_registry.get("_h_minus_one")

    assert spec.takes_ctx, "ctx was not detected from the signature"
    assert spec.units == "field"

    ladder = build_ladder({"gaussian_blur": {"severities": [1.0, 2.0]}})
    result = run(SyntheticTrajectory(), [spec], ladder, fields=["density"],
                 dataset=DatasetInfo(name="synthetic"), seed=0)

    assert len(result.rows) > 0
    reference_rows = result.rows[result.rows["level"] == 0]
    assert np.allclose(reference_rows["value"], 0.0), (
        "a pairwise metric must return exactly 0 on the reference severity level"
    )


def _register_two_way(temporary_metric, name: str, *, with_curve: bool = True) -> None:
    """A pairwise metric whose one-field curve has two coordinates moving in opposite directions
    under blur: the fluctuation energy falls, its reciprocal rises. The metric reads the
    candidate's curve from the cache and draws one random number, so the generator rule shows."""

    def two_way(reference, candidate, *, ctx):
        """Relative change of the fluctuation energy, plus a draw from the metric's generator."""
        # Read, never written: the cache lives across the ladder, and only the pipeline knows
        # which variant a curve belongs to.
        curve = ctx.cache[COMPANION_KEY] if COMPANION_KEY in ctx.cache else two_way_curve(candidate)
        energy = curve[1][0]
        return float(abs(energy / fluctuation_energy(reference) - 1.0) + 1e-9 * ctx.rng.random())

    def two_way_curve(x, *, ctx=None):
        """(coordinates, values): the energy and its reciprocal; draws from its own generator."""
        if ctx is not None:
            ctx.rng.random()
        energy = float(fluctuation_energy(x))
        return np.array([1, 2]), np.array([energy, 1.0 / energy])

    temporary_metric(name=name, arity="pairwise", fields=("*",), units="dimensionless",
                     symmetric=False)(two_way)
    if with_curve:
        metric_registry.companion(of=name, kind="curve", coordinate=("moment", "index"))(
            two_way_curve)


def test_a_curve_companion_runs_end_to_end_through_a_run_folder(temporary_metric, tmp_path):
    """A metric with a curve: one result row per comparison, one companion row per coordinate,
    both through a run folder and back into the analysis.

    Pins the contract of the curve companion: the round trip;
    a one-field curve on the clean level is the reference's own; the curve's coordinates are
    analysed one by one, so two coordinates moving in opposite directions each follow the blur
    perfectly, which no single trace pooling both could; and results.csv keeps one row per key.
    """
    _register_two_way(temporary_metric, "_two_way")
    spec = metric_registry.get("_two_way")
    assert spec.cached_companion.one_field and spec.cached_companion.kind == "curve"

    ladder = build_ladder({"gaussian_blur": {"severities": [1.0, 2.0, 3.0]}})
    result = run(SyntheticTrajectory(), [spec], ladder, fields=["density"],
                 dataset=DatasetInfo(name="synthetic"), seed=0)
    rows, curve = result.rows, result.companions
    assert len(curve) == 2 * len(rows), "one companion row per coordinate of every result row"
    assert not rows.duplicated(an.ROW_KEYS).any(), "results.csv must keep one row per key"

    clean = curve[curve["level"] == 0]
    reference = SyntheticTrajectory().frame(0, ["density"]).fields["density"]
    energy = clean.loc[(clean["frame_index"] == 0) & (clean["coordinate"] == 1), "value"]
    assert energy.iloc[0] == pytest.approx(float(fluctuation_energy(reference)), rel=1e-12), (
        "a one-field curve on the clean level must be the reference's own curve")

    folder = fio.make_run_folder(tmp_path, "_two_way", 1)
    fio.write_results(folder, rows)
    fio.write_results(folder, curve, name=fio.COMPANIONS)
    analysis = an.analyse(fio.read_results(folder),
                          companions=fio.read_results(folder, fio.COMPANIONS), n_bootstrap=0)
    per_coordinate = analysis.companion_axes.set_index("coordinate")
    for coordinate in (1, 2):
        row = per_coordinate.loc[coordinate]
        assert row["rho"] == pytest.approx(1.0), f"coordinate {coordinate}: rho {row['rho']}"
        assert row["monotone_fraction"] == pytest.approx(1.0), (
            f"coordinate {coordinate}: monotone fraction {row['monotone_fraction']}")
    assert set(per_coordinate["direction"]) == {-1, 1}, "the two coordinates move opposite ways"
    assert analysis.dominance["dominance_min"].iloc[0] == pytest.approx(1.0)
    assert set(analysis.card["metric"]) == {"_two_way"}, "the curve never enters the panel"
    with pytest.raises(ValueError, match="share a key"):
        an.normalisation(curve)       # both coordinates pooled as one trace: refused


def test_a_one_field_curve_on_an_ensemble_is_the_member_mean_s_when_clean(temporary_metric,
                                                                         ensemble_traj):
    """On an ensemble dataset the ladder degrades the prediction, so the candidate of the clean
    level, and with it a one-field curve there, is the member mean's, not the reference's."""
    _register_two_way(temporary_metric, "_two_way_ensemble")
    ladder = build_ladder({"gaussian_blur": {"severities": [1.0]}})
    curve = run(ensemble_traj, [metric_registry.get("_two_way_ensemble")], ladder,
                fields=["density"], dataset=DatasetInfo(name="ensemble"), seed=0).companions
    frame = ensemble_traj.frame(0, ["density"])
    energy = curve.loc[(curve["level"] == 0) & (curve["frame_index"] == 0)
                       & (curve["coordinate"] == 1), "value"].iloc[0]
    assert energy == pytest.approx(
        float(fluctuation_energy(frame.members["density"].mean(axis=0))), rel=1e-12)
    assert energy != pytest.approx(float(fluctuation_energy(frame.fields["density"])), rel=1e-6)


def test_a_companion_cannot_move_its_metric_s_number(temporary_metric):
    """The companion draws from a generator of its own, so attaching one to a metric that
    draws random numbers leaves the metric's number exactly where it was."""
    _register_two_way(temporary_metric, "_with_curve")
    _register_two_way(temporary_metric, "_without_curve", with_curve=False)
    ladder = build_ladder({"additive_noise": {"severities": [0.1, 0.2]}})
    result = run(SyntheticTrajectory(), [metric_registry.get("_with_curve"),
                                         metric_registry.get("_without_curve")],
                 ladder, fields=["density"], dataset=DatasetInfo(name="synthetic"), seed=0)
    values = result.rows.pivot_table(index="variant_label", columns="metric", values="value",
                                     observed=True)
    assert np.array_equal(values["_with_curve"], values["_without_curve"])


def test_an_analysed_coordinate_the_curve_lacks_stops_the_run(temporary_metric):
    """A curve's coordinates must include every coordinate it is analysed at inside its range;
    one it lacks there would silently leave a hole in every table, so the run stops and names
    it. One beyond the curve's largest coordinate is a shell a coarser grid does not have, and
    the curve is analysed at the coordinates it holds."""
    _register_two_way(temporary_metric, "_lacks", with_curve=False)
    metric_registry.companion(of="_lacks", kind="curve", coordinate=("moment", "index"),
                              analysed=(1.5, 2, 3))(
        lambda x: (np.array([1, 2]), np.array([0.0, 1.0])))
    spec = metric_registry.get("_lacks")
    assert spec.companions[0].unmatched_analysed([1, 2]) == [1.5]
    assert spec.companions[0].unmatched_analysed([1, 1.5, 2]) == []
    with pytest.raises(ValueError, match=r"do not include the analysed \[1\.5\]"):
        run(SyntheticTrajectory(), [spec],
            build_ladder({"gaussian_blur": {"severities": [1.0]}}), fields=["density"],
            dataset=DatasetInfo(name="synthetic"), seed=0)


def test_a_new_degradation_inherits_the_whole_contract(temporary_degradation):
    """A degradation is one decorated function, and the ladder machinery picks it up.

    The counterpart of the metric test above, for the other open extension surface. What is
    checked here is only that registration, discovery, sorting and application work; the
    substantive checks (direction verification, seed reproducibility) live in
    ``test_degradation_contract.py`` and are parametrized over the registry, which is where
    a real operator would meet them.
    """

    @temporary_degradation(name="_probe_quantise", family="pointwise",
                                 severity_name="levels", severity_units="",
                                 severity_direction="decreasing")
    def _probe_quantise(x, severity, *, ctx):
        """Quantise the fluctuation to ``severity`` levels: fewer levels is worse."""
        if severity <= 0:
            return x
        spatial = tuple(range(1, x.ndim))
        mean = x.mean(axis=spatial, keepdims=True)
        fluctuation = x - mean
        scale = np.abs(fluctuation).max() or 1.0
        step = 2.0 * scale / severity
        return mean + np.round(fluctuation / step) * step

    severity_levels = build_ladder({"quantise": {"op": "_probe_quantise",
                                       "severities": [4, 16, 64]}},
                         include_reference=False)

    # `decreasing` means a smaller value is worse, so the mildest severity level must be the
    # largest.
    assert [r.severity for r in severity_levels] == [64.0, 16.0, 4.0], (
        "sort_severities did not order a decreasing-direction ladder by increasing damage"
    )

    field = synthetic_field(SHAPE, 1, seed=0)
    ctx = make_ctx(field, label="capability")
    spec = deg_registry.get("_probe_quantise")
    damage = [
        float(np.mean((field - spec.fn(field, r.severity, ctx=ctx)) ** 2))
        for r in severity_levels
    ]
    assert damage == sorted(damage), (
        f"damage {damage} is not increasing across severity_levels "
        f"{[r.severity for r in severity_levels]}; "
        "severity_direction='decreasing' would be wrong"
    )


# --- the protocol's own claims ---------------------------------------------------------------


def test_the_impostor_is_scored_perfectly_by_a_spectrum_only_metric():
    """The IN-4 canary must catch the class of metric it is aimed at.

    AGENTS.md, "Traps that have already caught someone": the canary "is aimed at
    quantities that are functions of ``|F(f)|`` alone -- an energy spectrum (BD-1), a
    two-point correlation (BD-2) -- which score it *perfectly*". This is the direct test of
    that claim, at the level of the raw metric value, with the registered ``spectrum_l2``:
    a spectrum-only metric really cannot tell the impostor from the reference.

    What the report then does with that value -- withholding damage measured against an
    anchor the metric cannot see -- is pinned by
    ``test_damage_is_not_reported_against_an_anchor_the_metric_cannot_see`` in
    ``tests/test_robustness.py``.
    """
    field = synthetic_field(SHAPE, 1, seed=0)
    ctx = make_ctx(field, label="capability")
    impostor = deg_registry.get("gaussian_impostor").fn(field, 0, ctx=ctx, match_moments=True)
    blurred = deg_registry.get("gaussian_blur").fn(field, 2.0, ctx=ctx)

    spectrum_l2 = metric_registry.get("spectrum_l2").fn
    on_impostor = spectrum_l2(field, impostor, ctx=ctx)
    on_blur = spectrum_l2(field, blurred, ctx=ctx)

    assert on_impostor < 1e-10, (
        f"a |F(f)|-only metric scored the impostor at {on_impostor:.2e}; the canary is "
        "supposed to be invisible to it"
    )
    assert on_blur > 1e-3, (
        f"the same metric scored a sigma=2 blur at {on_blur:.2e}, so it is not simply "
        "insensitive to everything"
    )


@pytest.mark.data
def test_h_minus_one_is_more_displacement_tolerant_than_the_l2_baseline(temporary_metric):
    """The harness can demonstrate the project's central claim, not merely host it.

    CLAUDE.md frames the double penalty as the pathology every metric here exists to
    address, and lists NM-2 as a first-wave candidate. The check is that the harness's own
    machinery -- the translation ladder, the measured anchor, the damage score -- shows
    NM-2 climbing more slowly than L2 under pure displacement. If it did not, the ladder or
    the normalisation would be wrong, because the analytic answer is not in doubt: the
    ``|k|^-1`` weight suppresses exactly the high wavenumbers a small shift excites.

    Measured through the real pipeline on the archived 256^2 production trajectory (`dc804f`,
    which kinet_re5e4 read until 2026-11-28 and which stays on disk; t = 5000..6000, vorticity),
    damage relative to the mean-field anchor:

        displacement   1 cell   4 cells   16 cells
        mse             0.095     0.657      1.196
        h_minus_one     0.032     0.121      0.409

    The gap widens with distance, which is the double penalty being softened rather than
    merely rescaled -- so the ordering is a property, not a normalisation artefact, and
    that is what is asserted here.

    **Marked ``data``, and it has to be.** The result is a statement about a broadband
    turbulent field, not about H^-1 in the abstract: which of the two grows faster under a
    shift depends on where the field keeps its energy. On the conftest synthetic field --
    two sine modes on a 32-cell grid, where one cell is 3% of the domain and there is
    almost no small-scale content for the ``|k|^-1`` weight to suppress -- the ordering
    reverses (H^-1 damage 0.27 against L2's 0.13 at one cell). Pinning this on a synthetic
    fixture would mean tuning the fixture until it agreed, which is the opposite of
    evidence.
    """
    path = Path(
        "datasets/kinet/doubly_periodic/weakly_compressible_isoT_fluids/"
        "sys_Re-5e4_Ma-1en1/D2Q9_shape-256-256_T-10000_H-dc804f.h5"
    )
    if not path.exists():
        pytest.skip(f"production trajectory not readable at {path}")

    temporary_metric(name="_h_minus_one", arity="pairwise",
                     fields=("*",), units="field", symmetric=True)(h_minus_one)
    specs = [metric_registry.get("mse"), metric_registry.get("_h_minus_one")]
    severity_levels = build_ladder({
        "translate_x": {"op": "translate", "severities": [1, 2, 4],
                        "options": {"axis": "x"}},
        "mean_field": {"severities": [0]},
    })
    trajectory = RecomputingTrajectory(KinetRawTrajectory(path))
    try:
        result = run(
            trajectory, specs, severity_levels, fields=["velocity", "vorticity"],
            # Developed flow: the dev trajectory is the first 100 solver steps and is
            # explicitly not physically representative.
            selection=TimeSelection(start=5000, stop=6001, reduction=250),
            dataset=DatasetInfo(name="kinet_re5e4"), seed=0,
        )
    finally:
        trajectory.close()
    result.rows = result.rows[result.rows["field"] == "vorticity"]

    norm = an.normalisation(result.rows)
    assert not norm["degenerate"].any(), (
        "the anchor is degenerate for one of these metrics, so the "
        "comparison below would be a ratio of round-off"
    )
    scored = an.add_damage(result.rows, norm)
    translation = scored[scored["degradation"] == "translate_x"]
    damage = translation.groupby(["metric", "severity"], observed=True)["damage"].median()

    for severity in sorted(translation["severity"].unique()):
        l2 = damage[("mse", severity)]
        sobolev = damage[("_h_minus_one", severity)]
        assert sobolev < l2, (
            f"at a {severity:g}-cell displacement H^-1 damage {sobolev:.4f} is not below "
            f"L2 damage {l2:.4f}; the negative-Sobolev weight should suppress exactly the "
            "high wavenumbers a small shift excites"
        )

    widest = sorted(translation["severity"].unique())[-1]
    narrowest = sorted(translation["severity"].unique())[0]
    assert (damage[("mse", widest)] / damage[("_h_minus_one", widest)]
            > damage[("mse", narrowest)] / damage[("_h_minus_one", narrowest)]), (
        "the advantage does not grow with displacement, which would mean the two metrics "
        "differ by a constant factor rather than in position tolerance"
    )


def test_two_metrics_can_rank_identically_and_still_differ_in_magnitude():
    """Rank correlation alone must not be allowed to prune a panel.

    AGENTS.md records this as an interpretive trap: MAE and MSE correlate at 0.98-0.997 across
    the ladder yet differ by 38x to 192x in displacement damage, "for ranking they are duplicates;
    as losses they are not". The redundancy table is built from
    ``cross_metric_correlation`` alone, so this is the test that the trap is real in the
    harness rather than only in the prose -- if a future change made the two agree in
    magnitude as well, the warning in the documentation would have quietly become false.
    """
    specs = [metric_registry.get("mae"), metric_registry.get("mse")]
    severity_levels = build_ladder({
        "gaussian_blur": {"severities": [0.5, 1.0, 2.0, 4.0]},
        "translate_x": {"op": "translate", "severities": [1, 2, 4],
                        "options": {"axis": "x"}},
        "mean_field": {"severities": [0]},
    })
    result = run(SyntheticTrajectory(SHAPE), specs, severity_levels, fields=["density"],
                 dataset=DatasetInfo(name="synthetic"), seed=0)

    correlation = an.cross_metric_correlation(result.rows, field="density")
    rho = float(correlation.loc["mae", "mse"])
    assert rho > 0.9, f"MAE and MSE rank differently here (rho={rho:.3f})"

    norm = an.normalisation(result.rows)
    scored = an.add_damage(result.rows, norm)
    translation = scored[scored["degradation"] == "translate_x"]
    smallest = translation[translation["severity"] == translation["severity"].min()]
    by_metric = smallest.groupby("metric", observed=True)["damage"].median()
    ratio = float(by_metric["mse"] / by_metric["mae"])

    assert not np.isclose(ratio, 1.0, rtol=0.5), (
        f"MAE and MSE rank together (rho={rho:.3f}) and now also agree in magnitude "
        f"(ratio {ratio:.2f}); the documented warning that rank agreement does not imply "
        "interchangeability would no longer be supported by the code"
    )
