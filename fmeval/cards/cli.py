"""``python -m fmeval.cards`` -- create, check and sign bundle cards.

Every subcommand is written on the assumption that whoever runs it, human or agent, has
read nothing else. Failures name the file, say in one sentence what was expected, and give
the command that repairs it. A message like ``AssertionError: False is not True`` sends the
reader guessing; a message that names the fix gets the problem solved without a second
document being consulted.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import yaml

from . import catalog, dataset_figures, evidence, exemplars, review
from .loader import (
    Bundle,
    bundle_root,
    check_bundle_files,
    find_bundle,
    iter_bundles,
    load_card,
)
from .overview import FIGURES_ROOT, overview_figures
from .prose import check_prose
from .schema import KINDS, CardError

TEMPLATE_DIR = "_template"


def cmd_new(args: argparse.Namespace) -> int:
    """Scaffold a bundle from the template, with the name substituted throughout."""
    kind, name = args.kind, args.name
    if find_bundle(name) is not None:
        print(f"a bundle named {name!r} already exists", file=sys.stderr)
        return 1
    template = bundle_root(kind) / TEMPLATE_DIR
    if not template.is_dir():
        print(f"no template at {template}", file=sys.stderr)
        return 1

    target = bundle_root(kind) / name
    shutil.copytree(template, target)
    placeholder = "template_metric" if kind == "metric" else "template_degradation"
    for path in sorted(target.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".md", ".yaml", ".bib"}:
            path.write_text(path.read_text().replace(placeholder, name))
    # The template's own docstring says it is a template; the new bundle is not one.
    implementation = f"{kind}.py"
    (target / "__init__.py").write_text(
        f'"""The `{name}` {kind}. Discovery registers it from ``{implementation}``; see\n'
        '``card.md`` for what it is and where it misleads.\n"""\n'
    )

    print(f"created {target.relative_to(bundle_root(kind).parent)}\n")
    print("Fill these in, in this order:")
    print(f"  1. {implementation}  the implementation. This is the only file holding "
          "your science.")
    print(f"  2. test_{implementation}  at least one test whose expected value you worked out")
    print("                      by hand. Keep the inputs small: this same example goes")
    print("                      into the card, so a 4x4 field is ideal.")
    print("  3. card.yaml        the typed record. Every field is documented in")
    print("                      fmeval/cards/schema.py.")
    print("  4. card.md          the prose. Leave '## Performance' and every include")
    print("                      line alone: those are generated, never written.")
    print("                      Write the '## Results' explanations once you have a run.")
    print(f"\nThen run:  python -m fmeval.cards check {name}")
    return 0


def _report(bundle: Bundle, *, strict: bool) -> int:
    """Print every problem with one bundle. Returns the number of errors."""
    errors = warnings = 0
    header_shown = False

    def show(where: str, problem: str, fix: str, *, warn: bool = False) -> None:
        nonlocal header_shown, errors, warnings
        warn = warn and not strict          # --strict: every warning counts as an error
        if not header_shown:
            print(f"\n{bundle.path.name}/")
            header_shown = True
        label = "warning" if warn else "error"
        print(f"  [{label}] {where}\n    {problem}\n    Fix: {fix}")
        if warn:
            warnings += 1
        else:
            errors += 1

    for missing in check_bundle_files(bundle):
        show(bundle.path.name, missing, f"python -m fmeval.cards new {bundle.name}")

    try:
        card = load_card(bundle)
    except CardError as exc:
        show(exc.where, exc.problem, exc.fix)
        return errors

    if bundle.kind == "metric":
        try:
            catalog.experiments(bundle)
        except ValueError as exc:
            show("card.yaml  not_run", str(exc),
                 "correct not_run in card.yaml, or the runs the card cites")

    if bundle.card_md.is_file():
        for problem in check_prose(
            bundle.card_md.read_text(), kind=bundle.kind, name=bundle.name
        ):
            warn = problem.severity == "warning" and card.status != "validated"
            where = f"card.md  {problem.section}".strip()
            show(where, problem.message, problem.fix, warn=warn)

        state = review.review_state(bundle, card.review.prose_sha256 if card.review else None)
        if state != "current":
            reason = (
                "no one has signed this prose yet. A card is signed once its claims "
                "are backed by a run."
                if state == "unsigned"
                else "the prose has changed since it was signed."
            )
            show(
                "card.yaml  review",
                reason
                + " Existence checks cannot tell correct prose from plausible-sounding "
                "wrong prose; only a person reading it can.",
                f"python -m fmeval.cards sign {bundle.name} --by <who>",
                warn=card.status != "validated",
            )

    return errors


def cmd_check(args: argparse.Namespace) -> int:
    """Validate one bundle or all of them."""
    bundles = iter_bundles() if args.all else [b for b in iter_bundles() if b.name == args.name]
    if not bundles:
        target = "no bundles" if args.all else f"no bundle named {args.name!r}"
        print(f"found {target} under metrics/ or degradations/", file=sys.stderr)
        return 1

    errors = sum(_report(b, strict=args.strict) for b in bundles)
    print(f"\nchecked {len(bundles)} bundle(s): {errors} error(s)")
    return 1 if errors else 0


def cmd_list(args: argparse.Namespace) -> int:
    """Print the bundles as a table, so the registry doubles as an index."""
    rows = []
    for bundle in iter_bundles(args.kind):
        try:
            card = load_card(bundle)
        except CardError:
            rows.append((bundle.name, bundle.kind, "?", "INVALID CARD", ""))
            continue
        if args.status and card.status != args.status:
            continue
        rows.append((card.name, card.kind, card.status, card.category, card.summary))
    if not rows:
        print("no bundles")
        return 0
    head = ("name", "kind", "status", "category", "summary")
    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(head[:-1])]
    line = "  ".join(h.ljust(w) for h, w in zip(head[:-1], widths)) + "  summary"
    print(line)
    print("-" * min(len(line), 100))
    for row in rows:
        cells = "  ".join(c.ljust(w) for c, w in zip(row[:-1], widths))
        print(f"{cells}  {row[-1][:60]}")
    return 0


def cmd_sign(args: argparse.Namespace) -> int:
    """Record that a human has read this bundle's prose.

    Refused while the bundle has no measurements. A signature says a person read the
    prose and stands behind it, and most of a card's claims are claims about how the
    metric behaved; there is nothing to stand behind until a run exists to back them.
    Signing first would put the ledger's strongest statement on the least supported text.
    """
    bundle = find_bundle(args.name)
    if bundle is None:
        print(f"no bundle named {args.name!r}", file=sys.stderr)
        return 1
    if not bundle.fingerprint.is_file():
        print(
            f"{args.name} has no measurements yet, so there is nothing for a signature "
            f"to stand behind.\n"
            f"A card is signed once its claims are backed by a run.\n"
            f"Fix: python -m fmeval.cards evidence {args.name} --results results/<run>",
            file=sys.stderr,
        )
        return 1
    data = yaml.safe_load(bundle.card_yaml.read_text()) or {}
    data["review"] = review.sign(bundle, args.by)
    bundle.card_yaml.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=88)
    )
    print(f"signed {args.name} as read by {args.by}")
    return 0


def cmd_evidence(args: argparse.Namespace) -> int:
    """Fill in the measured half of one metric card, or of every one.

    A card cites one run per experiment, its primary run first. Named, the card is written from
    the ``--results`` given, in that order, or, with none, from the runs its fingerprint
    records (``catalog.recorded_runs``), found under ``results/``. With ``--all``, every card is
    written from the runs it records, each replaced by a given run on the same dataset that
    holds the metric, and joined by a given run on a dataset it does not cite yet that holds it;
    a card that no given run holds is left alone.
    """
    loaded: dict[Path, evidence.Run] = {}

    def run_at(folder: Path) -> evidence.Run:
        # A comparison run is analysed once, however many cards cite it.
        if folder not in loaded:
            loaded[folder] = evidence.load_run(folder)
        return loaded[folder]

    given = [run_at(Path(p)) for p in args.results or []]
    if not args.all:
        bundle = find_bundle(args.name, "metric")
        if bundle is None:
            raise KeyError(f"no metric bundle named {args.name!r}")
        runs = given or [run_at(evidence.RESULTS / r["run"])
                         for r in catalog.recorded_runs(bundle)]
        if not runs:
            raise FileNotFoundError(f"{args.name} records no runs; give them with --results")
        evidence.generate(args.name, *runs)
        print(f"wrote evidence for {args.name} from {', '.join(r.folder.name for r in runs)}")
        return 0

    for bundle in iter_bundles("metric"):
        holds = [r for r in given if bundle.name in set(r.rows["metric"].astype(str))]
        if given and not holds:
            # A run that lacks a metric has nothing to say about it. Generating anyway
            # would overwrite the card's blocks with "no measurements" and its fingerprint
            # with empty axes -- erasing evidence from the run the card actually cites.
            print(f"skipped {bundle.name}: in none of the runs given; regenerate it from its "
                  "own runs")
            continue
        replacing = {evidence.dataset_of(r): r for r in holds}
        recorded = catalog.recorded_runs(bundle)
        if not given and not recorded:
            print(f"skipped {bundle.name}: it records no runs; give them with --results")
            continue
        # A recorded run keeps its place, so the primary run stays first; one a given run
        # replaces is never read, since it may since have been archived.
        runs = {r["dataset"]: replacing.get(r["dataset"])
                or run_at(evidence.RESULTS / r["run"]) for r in recorded}
        runs.update(replacing)
        evidence.generate(bundle.name, *runs.values())
        print(f"wrote evidence for {bundle.name} from "
              f"{', '.join(r.folder.name for r in runs.values())}")
    return 0


def cmd_exemplars(args: argparse.Namespace) -> int:
    """Render one degradation's exemplar panel, or every one."""
    names = [b.name for b in iter_bundles("degradation")] if args.all else [args.name]
    for name in names:
        path = exemplars.generate(name)
        print(f"{name}: {'no panel (mode: none)' if path is None else path}")
    return 0


def cmd_dynamics(args: argparse.Namespace) -> int:
    """Draw one dataset's dynamics for its page in docs/datasets/: still figures, a video, or
    the reference beside what is scored against it."""
    if args.override and args.video is None and args.scored is None:
        raise SystemExit("--override applies to --video and --scored only: the still figures "
                         "are always the configuration's own evaluated frames")
    if args.stride is not None and args.video is None:
        raise SystemExit("--stride applies to --video only")
    if args.scored is not None:
        written = [dataset_figures.scored(args.dataset, args.scored or None,
                                          overrides=args.override)]
    elif args.video is not None:
        written = [dataset_figures.video(args.dataset, args.video or None,
                                         overrides=args.override, stride=args.stride)]
    else:
        written = dataset_figures.generate(args.dataset)
    for path in written:
        print(f"wrote {path}")
    return 0


def cmd_overview(args: argparse.Namespace) -> int:
    """Draw the cross-metric overview figures of one run into docs/figures/<run>/."""
    run = evidence.load_run(Path(args.results))
    out = Path(args.out) if args.out else FIGURES_ROOT / run.folder.name
    figures, reasons = overview_figures(run, out)
    for figure in figures:
        print(f"wrote {figure.path}")
    for name, why in reasons.items():
        print(f"not drawn {name}: {why}")
    return 0 if figures else 1


def cmd_catalog(args: argparse.Namespace) -> int:
    """Write docs/catalog.json, the structured surface agents read instead of prose, and each
    metric card's "Across the experiments" table, which reads the same records."""
    for bundle in iter_bundles("metric"):
        evidence.write_experiments(bundle)
    path = catalog.write(Path(args.out))
    counts = json.loads(path.read_text())["counts"]
    print(f"wrote {path}: {counts['metrics']} metrics, {counts['degradations']} "
          f"degradations, {counts['with_measurements']} with measurements, "
          f"{counts['reviewed']} reviewed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m fmeval.cards",
        description="Create, check and sign the cards that document each metric and "
        "degradation.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="scaffold a bundle from the template")
    new.add_argument("name", help="the registered name, lowercase with underscores")
    new.add_argument("--kind", choices=KINDS, default="metric")
    new.set_defaults(func=cmd_new)

    check = sub.add_parser("check", help="validate a bundle and say how to fix it")
    check.add_argument("name", nargs="?", help="bundle name; omit with --all")
    check.add_argument("--all", action="store_true", help="check every bundle")
    check.add_argument(
        "--strict",
        action="store_true",
        help="treat warnings as errors, as the validated status does",
    )
    check.set_defaults(func=cmd_check)

    listing = sub.add_parser("list", help="print the bundles as a table")
    listing.add_argument("--kind", choices=KINDS, default=None)
    listing.add_argument("--status", default=None)
    listing.set_defaults(func=cmd_list)

    evidence_cmd = sub.add_parser(
        "evidence", help="fill in a metric card's measurements from an evaluation run")
    evidence_cmd.add_argument("name", nargs="?", help="the metric bundle; omit with --all")
    evidence_cmd.add_argument("--all", action="store_true",
                              help="every metric card, from the runs it records and those given")
    evidence_cmd.add_argument(
        "--results", action="append",
        help="a results/<name>_<stamp> folder on an evidence dataset; repeat it for one run per "
             "experiment, the primary one first. Omitted, each card's recorded runs are read "
             "from results/")
    evidence_cmd.set_defaults(func=cmd_evidence)

    exemplars_cmd = sub.add_parser(
        "exemplars", help="render a degradation's exemplar panel from the canonical frame")
    exemplars_cmd.add_argument("name", nargs="?", help="the degradation bundle; omit with --all")
    exemplars_cmd.add_argument("--all", action="store_true", help="every degradation bundle")
    exemplars_cmd.set_defaults(func=cmd_exemplars)

    dynamics = sub.add_parser(
        "dynamics", help="draw a dataset's fields over time for its page in docs/datasets/")
    dynamics.add_argument("dataset", help="a configs/dataset/ option, e.g. sod_shock_tube")
    picture = dynamics.add_mutually_exclusive_group()
    picture.add_argument(
        "--video", nargs="?", const="", default=None, metavar="CHANNEL",
        help="write a video of the evaluated window instead of the still figures; on a 2D "
             "dataset name the channel (vorticity, velocity_x, ...), on a 1D dataset name one "
             "field or nothing for every field")
    picture.add_argument(
        "--scored", nargs="?", const="", default=None, metavar="CHANNEL",
        help="draw the reference beside the prediction or ensemble members scored against it, "
             "at the last evaluated frame, instead of the still figures; name the channel, or "
             "nothing on a configuration drawn as lines (1D, or uniform across y) for every "
             "channel")
    dynamics.add_argument(
        "--override", action="append", default=[], metavar="KEY=VALUE",
        help="with --video or --scored, a config override applied after dataset=<name>, "
             "repeatable, to draw frames the configuration does not evaluate "
             "(dataset.time.start=0, dataset.path=<a run's densely saved frames>) or on the "
             "grid a run evaluates it on; recorded in the JSON")
    dynamics.add_argument(
        "--stride", type=int, default=None, metavar="N",
        help="with --video, show every Nth stored frame of the window rather than the smallest "
             "stride that keeps the video short")
    dynamics.set_defaults(func=cmd_dynamics)

    overview = sub.add_parser(
        "overview", help="draw the cross-metric overview figures of a run for the site")
    overview.add_argument("--results", required=True,
                          help="a results/comparison_<stamp> folder on the canonical dataset")
    overview.add_argument("--out", default=None,
                          help="where to write; default docs/figures/<run name>")
    overview.set_defaults(func=cmd_overview)

    catalog_cmd = sub.add_parser(
        "catalog", help="write the machine-readable index of every bundle, and each metric "
        "card's Across-the-experiments table")
    catalog_cmd.add_argument("--out", default="docs/catalog.json")
    catalog_cmd.set_defaults(func=cmd_catalog)

    signer = sub.add_parser("sign", help="record that a human has read the prose")
    signer.add_argument("name")
    signer.add_argument("--by", required=True, help="who read it")
    signer.set_defaults(func=cmd_sign)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run one subcommand and return its exit code.

    A missing run or bundle, a run on a dataset cards may not cite, and a card that
    disagrees with its generator surface as ``FileNotFoundError``, ``ValueError`` and
    ``KeyError``. Each is the reader's to fix rather than a defect here, so every subcommand
    reports it as its message alone and exits 1 instead of printing a traceback.
    """
    args = build_parser().parse_args(argv)
    if args.command in ("check", "evidence", "exemplars") and not args.all and not args.name:
        print("give a bundle name, or --all", file=sys.stderr)
        return 1
    try:
        return int(args.func(args))
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
