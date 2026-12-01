# kinet run configurations

This folder keeps the solver configuration of every kinet run that a dataset of this
repository reads, so that each run can be reproduced from scratch without the scratch file
system, which is purged. It is step 31 of `dataset_specs/BUILD_ORDER.md`, made on 2026-11-27
after Kareem's decision 13 ("Make sure you have the config files for all kinet runs (even
those that are already done) so that you can reproduce them in the future from scratch").

Each dataset has a subfolder, and each run in it a subfolder named by its identity key (the
short hexadecimal digest that kinet puts in the run's directory and file name). The files are
byte-identical copies of what was found; none was reformatted. A section below covers each
dataset: where its data is, which files were copied, the kinet commit and device where they are
recorded, the command that reproduces the run, and what stands in the way of an exact
reproduction.

## Rule for every new kinet run

Every kinet run made for this plan leaves the following here, in
`docs/datasets/logs/kinet_runs/<dataset>/<identity key>/`, in the same change that adds or
updates the dataset, and before the run's scratch folders can be purged:

1. **`config.yaml`**, the saved run configuration from beside the data
   (`<data_root>/<group>/<case_id>/<identity key>/config.yaml`).
2. **`resolved_config.yaml`** and **`run_provenance.yaml`** from the run directory
   (`outputs/<group>/<case_id>/simulate/job_<stamp>/`, relative to the working directory the
   command was started in). The provenance file records the Hydra overrides, the kinet commit
   (`git_sha`), the host and the Slurm job id. A run that is post-processed by another kinet
   app (`coarse_grain`, for example) also leaves that app's two files, in a subfolder named
   after the app.
3. **A section in this README** that states, in full sentences:
   - the exact command, with the environment variables and the working directory;
   - the kinet branch, the commit, and whether the kinet tree had uncommitted changes
     (`git -C <kinet> status --short`). The provenance file records only the commit, and the
     isotropic archive below shows why that is not enough: those runs depended on case files
     that were not committed at the time;
   - the device (CPU, or the GPU model) and the torch version
     (`python -c "import torch; print(torch.__version__)"`), because the isotropic initial
     condition differs between CPU and GPU for the same seed;
   - the Slurm job id;
   - every step after the simulation (coarse-graining, thinning, `python -m
     fmeval.data.convert_kinet`), with its command;
   - any launch script that is not committed to kinet, copied into the dataset's folder.

The commands below assume this environment, from `dataset_specs/00_how_to_use_kinet.md`,
Section 2:

```bash
source /global/u2/k/khegazy/projects/pde/kinet/.venv/bin/activate
export KINET_PROJECT=/global/u2/k/khegazy/projects/pde/kinet   # required outside the checkout
export PYTHONDONTWRITEBYTECODE=1 WANDB_MODE=disabled
cd $PSCRATCH/kinet_runs   # any working directory outside the kinet checkout
```

A finished run is overwritten, not skipped, when the same command is launched again with the
same `paths.data_root` (`00_how_to_use_kinet.md`, Section 3). Use a fresh data root for a
reproduction.

## How these files were made and checked (2026-11-27)

- **Copies.** 137 configuration and provenance files were copied with `shutil.copyfile` and
  compared byte for byte with their sources. Eight more files are launch scripts and case
  files of the isotropic runs (`kinet_hit_launch/`); the six from the kinet branch were
  written with `git show` and the two from scratch with `cp`, and each was compared with its
  source. With this README, the folder holds 146 files. No file contains an email address, a
  token, a password or another credential (searched with a regular expression before copying).
- **Safe read.** Every YAML file was read with `yaml.safe_load`. The 13 configurations written
  by the kinet of April and May 2026 (the shear layer, Sod and cylinder runs) fail with
  `ConstructorError: could not determine a constructor for the tag
  'tag:yaml.org,2002:python/object/apply:kinet.config.common.collision.CollisionType'`. They
  were not read with an unsafe loader. The other 127 parse.
- **The current kinet's case model.** The case block of an isotropic `config.yaml` was
  validated against `kinet.config.case_models.CaseConfig` on the current kinet (branch
  `perf/cleanup`, commit `d1cd353b8`). It is refused: `physics` is missing, and `experiment`,
  `scheme`, `simulate_closure` and `simulate_stability` are not permitted. These are the keys
  that were renamed later (`group`, `physics`, `simulate_equilibrium_closure`,
  `collision.stabilizer`). So no old configuration loads on the current kinet as it stands.
  Each run is reproduced instead by a case and overrides, below.
- **Composition.** Each command marked *composes* was run through kinet's own check app,
  `python -m kinet.apps.check <same overrides> task=<task> check_yes=true`, which validates the
  run configuration and writes only a `resolved_config.yaml` into the working directory. It was
  run from a scratch folder outside the kinet tree. **No simulation was run**, so every
  reproduction command below is *not executed*.
- **The branch that made the isotropic runs** was exported with `git archive
  changes_while_running_hit kinet configs experiments pyproject.toml` into a scratch folder,
  which reads the repository and changes nothing in it, and the check app was run on that
  export with `KINET_PROJECT` and `PYTHONPATH` pointing at it. The kinet repository was not
  checked out or modified.

## The shear layer (`kinet_re5e4`, `kinet_re5e4_dev`, `kinet_re5e4_512`, `kinet_re1e6`)

**Superseded for the Re 5e4 configurations on 2026-11-28.** `kinet_re5e4`, `kinet_re5e4_dev`,
`kinet_re5e4_512` and `well_re5e4` now read a 2048^2 run of current kinet coarse-grained to the
stored grids; its records are in `shear_layer_fine/` (the section "The shear layer rebuilt on a
fine grid" below). This section stays as the record of the archived runs, whose files remain on
CFS. `kinet_re1e6` was withdrawn as a dataset the same day
(`docs/datasets/logs/reynolds_ladder_2d.md`, "The reference rebuilt on a fine grid", section 7);
its file `85db0e` is on CFS and its record below is kept so the run can be rebuilt.

These runs share one physics: the doubly periodic double shear layer (`lambda: 80`,
`epsilon: 0.05`, density 1), weakly compressible and isothermal, Mach 0.1, D2Q9, entropic BGK
with the entropic stabilizer (`max_iterations: 50`), the entropic equilibrium closure for F,
`use_static_weights: false`, float64, recording vorticity. They differ in Reynolds number,
grid and step count. They were made by an older kinet (configuration keys
`spatiotemporal_grid`, `solver.system_parameters`, `neurde`, `stability`, `pred_length`,
`units: dimensionless`) and stored in the flat layout with the populations F, F_collided and
Feq at every step.

**What is recorded.** Only the configuration. No kinet commit, branch, device, Slurm job id or
command is recorded: not in the configuration, not in the files' root attributes (which hold
only `characteristic_scales`, `discretization`, `units` and the `kinet_*` status counters),
and not in the `slurm_logs/` folders beside the data, which are empty. No run directory of these
runs was found under kinet's `outputs/` on scratch.

**The current kinet's route.** The shipped case `doubly_periodic/shear_layer` has this physics
at 512² and 20 000 steps with `use_static_weights: true` (from `configs/lattice/d2q9.yaml`).
With the overrides below, the composed configuration matches the old one in every physical
setting listed above (compared by eye, key by key). The commands follow decision 4 of
`BUILD_ORDER.md` and store the macroscopic observables only. The old runs stored the
populations as well; removing the two `io.record_*` overrides stores F and Feq again, and
F_collided can no longer be recorded.

**Obstacles to an exact reproduction, common to these runs:**

1. The old configurations do not load (above), so the run is rebuilt from a case and overrides.
2. The kinet commit is not recorded, so the code that made them is unknown. Two old runs of
   the same configuration already differ at round-off: `kinet_re5e4_dev` (`04a8a1`, file dated
   2026-05-07) equals `kinet_re5e4` (`dc804f`, 2026-04-26) exactly at step 0, differs by
   2.2e-16 in density at step 1, and by 9.0e-10 in density and 7.9e-10 in velocity at step 50
   (measured 2026-11-27 on the stored frames). The cause (a code change or another device) is
   not recorded.
3. The old `collision.enforce_positive: false` has no key in the composed configuration, and
   the current closure computes the non-equilibrium part of F for the stabilizer
   (`output_dists: neq`). Whether the stabilizer's algorithm is unchanged since the spring of
   2026 was not checked.
4. Whether the current initialiser places the nodes as the old one did is open
   (`docs/datasets/logs/reynolds_ladder_2d.md`, open points; spec 02, Sect. 5.1).
5. The device is not recorded.

**What would be reproduced instead:** the same flow, up to round-off at first; the flow is
chaotic, so the trajectories would decorrelate over time. Statistical equivalence is expected
but not verified (my reasoning). Bit-identity is not expected.

### `kinet_re5e4`: `dc804f`

- **Data:** `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/D2Q9_shape-256-256_T-10000_H-dc804f.h5`
  (256², 10 000 steps, Re 5e4, 167 GiB, dated 2026-04-26). Files of the same name sit in
  `sim_test/` (8 KB larger) and `single_sim/` (the same size) beside it; they were not compared
  with it.
- **Copied:** `kinet_re5e4/dc804f/dc804f.yaml`, from `configs/dc804f.yaml` beside the data.
- **Derived copies with no configuration of their own:** the Well-format files `well_re5e4`
  reads (`..._H-dc804f_well-format.h5` and the `_well-format/data/{train,valid,test}/` folder,
  float32, macroscopic fields only), and `_first_half_well-format` and `_testing_well-format`.
  The tool that made them is not in the current kinet tree and its command is not recorded.
  kinet commit `149041184` (2026-06-25) deleted `kinet/data/generators/TheWell/`; whether that
  was the tool was not checked. A regenerated Well copy can be verified against `dc804f` by the
  data-marked test `test_raw_and_well_readers_agree_on_the_same_simulation`.
- **Command** (composes; not executed):

  ```bash
  python -m kinet.apps.simulate case=doubly_periodic/shear_layer \
      'case.discretization.spatial.grid=[256,256]' case.discretization.temporal.grid=10000 \
      case.physics.parameters.reynolds=50000 case.lattice.use_static_weights=false \
      io.record_distributions=false io.record_equilibria=false \
      paths.data_root=$PSCRATCH/kinet_datasets
  ```

  The output is in kinet's grouped layout; `python -m fmeval.data.convert_kinet SRC DST`
  turns it into the flat layout the `kinet_raw` reader opens.
- **Reproducible exactly:** no, for the common obstacles above.

### `kinet_re5e4_dev`: `04a8a1`

- **Data:** `.../sys_Re-5e4_Ma-1en1/D2Q9_shape-256-256_T-100_H-04a8a1.h5` (100 steps, dated
  2026-05-07). It is its own run, not a slice of `dc804f`, although `latest.h5` points at it.
- **Copied:** `kinet_re5e4_dev/04a8a1/04a8a1.yaml`. It differs from `dc804f.yaml` only in the
  step count.
- **Command** (composes; not executed): the `dc804f` command with
  `case.discretization.temporal.grid=100`.
- **Reproducible exactly:** no; see the round-off comparison above.

### `kinet_re5e4_512`: `56d32e`

- **Data:** `.../sys_Re-5e4_Ma-1en1/D2Q9_shape-512-512_T-20000_H-56d32e.h5` (512², 20 000
  steps, 1.43 TB, dated 2026-04-26), with downsampled copies to 128², 64², 32² and 16² and their
  `_shards` folders beside it (made by a tool not in the current kinet tree).
- **Copied:** `kinet_re5e4_512/56d32e/56d32e.yaml`. It differs from `dc804f.yaml` only in the
  grid and the step count.
- **Resumed:** the root attributes give `kinet_segment_pred_length` 6254 of 20 000, so the
  run was resumed at least once. The guide verified that a resume on the current kinet is
  bitwise exact (`00_how_to_use_kinet.md`, Section 3), so this is no obstacle in itself.
- **Command** (composes; not executed): the `dc804f` command with
  `'case.discretization.spatial.grid=[512,512]' case.discretization.temporal.grid=20000`.
  About 19 minutes of stepping on one A100 (`BUILD_ORDER.md`, "How jobs are run"), so one
  30-minute debug job.
- **Reproducible exactly:** no, for the common obstacles above.

### `kinet_re1e6`: `85db0e`

**Withdrawn on 2026-11-28; no configuration reads this file.**

- **Data:** `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-1e6_Ma-1en1/D2Q9_shape-1024-1024_T-40000_H-85db0e.h5`
  (1024², 40 000 steps, 11.4 TB, dated 2026-04-26). Resumed (last segment 964 steps).
- **Copied:** `kinet_re1e6/85db0e/85db0e.yaml`. It differs from `dc804f.yaml` only in the
  Reynolds number, the grid and the step count.
- **Command** (composes; not executed):

  ```bash
  python -m kinet.apps.simulate case=doubly_periodic/shear_layer \
      'case.discretization.spatial.grid=[1024,1024]' case.discretization.temporal.grid=40000 \
      case.physics.parameters.reynolds=1000000 case.lattice.use_static_weights=false \
      io.record_distributions=false io.record_equilibria=false \
      paths.data_root=$PSCRATCH/kinet_datasets
  ```

  It needs a longer job than the debug queue allows, after a short debug test of the same
  configuration (`BUILD_ORDER.md`, "How jobs are run").
- **Reproducible exactly:** no, for the common obstacles above.

### Other 256² runs under `prev_256/`

None of these is read by a dataset configuration; their configurations are kept because the
data is on disk.

| Key | Steps | Data under `.../sys_Re-5e4_Ma-1en1/prev_256/` | Differs from `dc804f.yaml` in |
|---|---|---|---|
| `131010` | 20 000 | `D2Q9_shape-256-256_T-20000_H-131010.h5` (357 GB, 2026-04-19) | the step count, and IO keys of an older schema |
| `b6e704` | 10 000 | `..._H-b6e704.h5` (178 GB, 2026-04-07), its Well copy and 128², 64² downsampled copies | an older schema (`density_init`, no `io` block) |
| `bd9b55` | 10 | `..._H-bd9b55.h5` and its Well copy | the same older schema, and the step count |
| `7677fc` | 12 500 | `..._H-7677fc.h5` (223 GB) | the step count |
| `90ef41` | 100 000 | `..._T-100000_H-90ef41.h5`, plus partial files `T-96840` and `T-97598` | the step count |

`131010` is the same trajectory as `kinet_re5e4`, continued to twice the time: its velocity
equals `dc804f`'s bit for bit at steps 0, 100 and 10 000 (measured 2026-11-27). Its command is
the `dc804f` command with `case.discretization.temporal.grid=20000` (composes; not executed);
the other four follow the same pattern with their step counts (not checked). The four
`..._T-999[6-9]_H-dc804f.h5` files and the 12.8 MB `..._T-10000_H-dc804f.h5` in `prev_256/`
are small files that carry the key `dc804f`; they were not opened.

The `configs/` folder beside the data holds eight more configurations with no data file in it
(`1fd039`, `35ce29`, `41910e`, `6a4b73`, `7ee857`, `88db66`, `9735aa`, `9fe003`); they were
not copied.

## `forecast_re5e4`: predictions with no solver configuration

- **Data:** `/global/cfs/cdirs/m4790/Data/results/entropic_D2Q9/` holds three folders,
  `F-906861_64`, `F-906861_64_Re_50k_from_256_to128` and `F-906861_64_Re_50k_from_256_to_64`,
  each with two files `forecast_t0-<start>.h5` (52.5 MB, 13.2 MB and 3.3 MB each), all dated
  2026-01-27 and owned by another project member's account. Nothing else is in the folders.
- **Copied:** nothing. There is no configuration, log, command or commit on disk, and the
  files carry no attributes (`docs/datasets/reynolds_ladder_2d.md`, "Forecast pairs").
- **What kinet's history shows** (found 2026-11-27; it identifies a lead, not the producer):
  - kinet commit `cb7224a45` (2026-05-07) has training configurations whose
    `from_pretrain` checkpoints sit under
    `.../EntropyRootDEQ_h64_i18/132b16_64/entropic_LatticeType.D2Q9/F-906861_64/...`, for
    example in `experiments/homogeneous_isotropic_turbulence/Re-50k_Ma-1en1/configs/train_128.yaml`.
    So `F-906861_64` names a directory of trained-model checkpoints.
  - The remote branch `origin/train_solver_from_256_to_128_64`, last commit 2026-01-25, two
    days before the files, adds "entropy root DEQ training configs for 256, 128 and 64
    resolutions".
  - **Conjecture (mine), not verified:** the predictions were made by a trained model
    (`EntropyRootDEQ`) from that run, at 256² and carried to 128² and 64², not by a plain
    solver run. The person who made the files can confirm it.
- **Command:** none. **Cannot be reproduced: no solver configuration, checkpoint path or
  command is recorded for these files.** If the conjecture holds, reproduction would need the
  model checkpoint and the inference command, which are outside this plan's scope (no
  machine-learning model is run here).

## Decaying isotropic turbulence (`kinet_hit_re12p5k`, `kinet_hit_re25k`, `kinet_hit_re50k`)

These datasets read reruns of the same realisations simulated on $1024^2$, rebuilt on 2026-11-28
and 2026-11-29 (section "The 1024² isotropic realisations" below), which replaced the $512^2$
reruns they read from 2026-11-28 (section "Fine-grid isotropic realisations"); this section records
the archived runs of 2026-11-06 to 11-08, whose initial fields those reruns start from, and whose
converted files stay on CFS unread.

- **Data:** the archive `/global/cfs/cdirs/m4790/Data/neurde/hit_scaling/Re-{12p5k,25k,50k}_Ma-1en1_2d/<key>/`
  (`config.yaml`, `manifest.yaml`, `tiers/<tier>/rollout.h5`), and the 31 converted files under
  `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-*_Ma-1en1/<key>.h5`
  (`docs/datasets/logs/decaying_isotropic_2d.md`).
- **Copied:** for each of the 31 converted runs and the long run of each Reynolds number, the
  archive's `config.yaml`, and the `resolved_config.yaml` and `run_provenance.yaml` of the run
  directory on scratch, found under
  `/pscratch/sd/k/khegazy/projects/pde/kinet/outputs/hit_scaling/<case>/simulate/ensemble/<job>_gpu<g>_<k>_seed<seed>/`
  by the seed in the directory name and the identity key in `simulation_subdir`. At Re 5e4 the
  simulation's two files are in `simulate/`, and those of the coarse-graining run (from
  `.../hit_scaling/{ensemble512,long512}_ledger/downsample/hydra/<seed>/`) are in
  `coarse_grain/`. The launch material is in `kinet_hit_launch/`: the branch's
  `slurm_scripts/submit_hit_ensemble.sh` and `downsample_hit_ensemble.sh`, its three decaying
  case files and `initialize.py` (`experiments_hit_scaling/`), and two scripts that exist only
  on scratch, `launch_after_ensemble.sh` (it launched the Re 5e4 long run) and
  `thin_every10.py` (it thinned the Re 5e4 tiers).
- **Configurations differ only in the seed.** Verified by comparing the files after removing
  the lines `random_seed`, `simulation_subdir` and `run_dir`: within each Reynolds number every
  `config.yaml`, `resolved_config.yaml` and coarse-graining `resolved_config.yaml` of the
  standard runs is identical, and the long run differs from them only in the step count
  (100 000, or 200 000 at Re 5e4).
- **kinet commit and branch:** every `run_provenance.yaml` records `git_sha:
  6ccfafc73829fbde3be2dd628ca1835da2c1715a` (kinet `main` of 2026-11-05). That is not the whole
  code: the case files `experiments/hit_scaling/*` were uncommitted in the working tree, and the
  coarse-graining changes were made in it during the campaign (`REASONS_FOR_CHANGES.md` on the
  branch, sections 2, 3 and 7). All of it was committed afterwards on the branch
  `changes_while_running_hit` (tip `37861b9fc`, 2026-11-16; also on `origin`). The branch's
  changes after `6ccfafc73` touch coarse-graining, video rendering, three type annotations in the
  MHD initializer, documentation and tests; none touches the simulation of these cases (read
  from `git diff --stat`). The branch tip is therefore the code to reproduce with.
- **Device:** GPU for every simulation (`++launch.device=cuda`, on Perlmutter GPU nodes, whose
  GPUs are A100s; the log of `c5ccb2` reports a 39.5 GB device), `torch.compile` on. The coarse-graining ran
  on CPU (`++launch.device=cpu`). The torch version is not recorded.
- **Initial populations:** the `hit_scaling` cases register `init_hit_forced`, the isotropic
  initializer without the non-equilibrium correction, so these runs started from the
  equilibrium populations of the random-phase field (the branch's `experiments/hit_scaling/initialize.py`).
  This corrects `00_how_to_use_kinet.md`, Section 6c, which calls the current case
  `homogeneous_isotropic_turbulence/Re-50k_Ma-1en1` "the same physics": that case uses
  `initialization_policy: analytic`, which adds the Skordos correction.

### Exact route: the branch's code, with each run's recorded overrides

This composes for all 34 runs: on the exported branch, the check app's resolved configuration
equals the archived `resolved_config.yaml` in every key except `paths.data_root` and
`paths.run_dir`, for all 34 simulations and all 11 coarse-graining runs (checked 2026-11-27).
Not executed.

```bash
git -C /global/u2/k/khegazy/projects/pde/kinet archive 37861b9fc kinet configs experiments pyproject.toml \
    | tar -x -C $PSCRATCH/kinet_hit_branch          # an empty folder; nothing is checked out
export KINET_PROJECT=$PSCRATCH/kinet_hit_branch PYTHONPATH=$PSCRATCH/kinet_hit_branch
# Re 1.25e4 and 2.5e4 (256^2, 10 000 steps; 100 000 for 6f5a2b and bd2304):
python -m kinet.apps.simulate case=hit_scaling/Re-12p5k_Ma-1en1_2d task=simulate \
    ++launch.device=cuda ++distributed.is_distributed=false \
    ++case.initial_conditions.random_seed=<seed> ++case.io.save_every_n=10 \
    ++case.io.record_distributions=false ++case.io.record_equilibria=false \
    ++paths.data_root=$PSCRATCH/kinet_datasets
# the long runs add ++case.discretization.temporal.grid=100000
# Re 5e4 (512^2, 20 000 steps, every step saved), then coarse-grained to 256^2:
python -m kinet.apps.simulate case=hit_scaling/Re-50k_Ma-1en1_2d task=simulate \
    ++launch.device=cuda ++distributed.is_distributed=false \
    ++case.initial_conditions.random_seed=<seed> ++case.io.save_every_n=1 \
    ++case.io.record_distributions=false ++case.io.record_equilibria=false \
    '++case.discretization.spatial.grid=[512,512]' ++case.discretization.temporal.grid=20000 \
    ++paths.data_root=$PSCRATCH/kinet_datasets
python -m kinet.apps.coarse_grain case=hit_scaling/Re-50k_Ma-1en1_2d task=coarse_grain \
    '++task.targets_spatial=[256,256]' \
    '++task.ignore_datasets=[mesoscopic/momentum_time_scale,mesoscopic/stability_scale]' \
    ++case.initial_conditions.random_seed=<seed> ++case.io.save_every_n=1 \
    ++case.io.record_distributions=false ++case.io.record_equilibria=false ++launch.device=cpu \
    '++case.discretization.spatial.grid=[512,512]' ++case.discretization.temporal.grid=20000 \
    ++paths.data_root=$PSCRATCH/kinet_datasets
python <this repository>/docs/datasets/logs/kinet_runs/kinet_hit_launch/thin_every10.py \
    $PSCRATCH/kinet_datasets/hit_scaling/Re-50k_Ma-1en1_2d/<key>/tiers/256/rollout.h5
# the long run bea170 uses 200000 steps in both commands
```

Then `python -m fmeval.data.convert_kinet <tier rollout.h5> <key>.h5` converts each run, as
`docs/datasets/decaying_isotropic_2d.md` describes. The original runs used `hydra.run.dir` to
name the run directory and were launched by `submit_hit_ensemble.sh` (four runs per GPU node,
debug queue) from the kinet checkout; the 12.5k and 25k runs wrote straight to the archive
(`data_root: datasets`, the checkout's link to `/global/cfs/cdirs/m4790/Data/neurde/`), and the
Re 5e4 runs went through `downsample_hit_ensemble.sh` (coarse-grain, check, copy to the archive
without `tiers/full/`, delete the scratch copy). The recorded overrides are in each
`run_provenance.yaml` (`hydra_overrides`); the seeds are below.

**Obstacles to an exact reproduction:**

1. **The device.** The seed reproduces its field only on the same kind of device; a CPU run
   gives an unrelated field under the same identity key (`00_how_to_use_kinet.md`, Section 6c).
   Whether two GPU runs of one seed agree bit for bit was not checked.
2. **The software.** The torch version and the state of `.venv` on 2026-11-06 are not recorded,
   and `torch.compile` was on.
3. **The branch-only code.** The case files and launch scripts exist only on
   `changes_while_running_hit`; the recorded commit `6ccfafc73` alone does not contain them.
4. **The Re 5e4 post-processing** depends on the branch's coarse-graining code and on
   `thin_every10.py`, which existed only on scratch and is now copied here.

**What would be reproduced:** on the branch's code and a GPU, the same run is expected to be
reproduced to round-off at least (my expectation; not verified). On a CPU, only a statistically
equivalent realisation.

### Current kinet: a statistically equivalent route

On the current kinet (`perf/cleanup`), the case that comes closest is
`homogeneous_isotropic_turbulence/Re-50k_Ma-1en1`. Its random-phase velocity synthesis
(`_rogallo_velocity_synthesis_2d`, `_passot_pouquet_spectrum`, `_build_wavenumber_grid`,
`_enforce_hermitian`, `_pressure_poisson_solve`) is identical to the branch's, comments and
docstrings aside (compared 2026-11-27); `init_hit` itself was refactored. This composes for
`c5ccb2` (simulate) and for `cf7333` (simulate and coarse-grain); not executed:

```bash
python -m kinet.apps.simulate case=homogeneous_isotropic_turbulence/Re-50k_Ma-1en1 \
    'case.discretization.spatial.grid=[256,256]' case.discretization.temporal.grid=10000 \
    case.physics.parameters.reynolds=12500 case.initial_conditions.random_seed=<seed> \
    case.initial_conditions.density=1.0 io.save_every_n=10 \
    io.record_distributions=false io.record_equilibria=false launch.device=cuda \
    paths.data_root=$PSCRATCH/kinet_datasets
```

**Cannot be reproduced exactly on the current kinet:** this case applies the Skordos
non-equilibrium correction to the initial populations (`initialization_policy: analytic`), and
setting `initialization_policy=equilibrium` is refused at run time because the case still
registers its corrector (`00_how_to_use_kinet.md`, Section 6c). The macroscopic initial field
of a seed should be the same on the same kind of device (my reasoning from the identical
synthesis code; not verified), but the first steps differ, and the identity key and folder
differ (`homogeneous_isotropic_turbulence/Re-50k_Ma-1en1/<8 hex characters>`). A kinet
addition that registers `init_hit_forced` for a 2D case would remove the first difference.

### The runs

`config.yaml` holds the seed under `case.initial_conditions.random_seed`. "Simulate" and
"coarse-grain" are the Slurm job ids recorded in the provenance files. The long runs are
`6f5a2b`, `bd2304` and `bea170`; `004ae2` is the converter's test file; the other 30 are the
drawn subset.

| Dataset | Key | Seed | Simulate | Coarse-grain |
|---|---|---|---|---|
| `kinet_hit_re12p5k` | `10383c` | 17940266470754760 | 60946934 | — |
| `kinet_hit_re12p5k` | `3519ce` | 17940256824018223 | 60946932 | — |
| `kinet_hit_re12p5k` | `3c2c65` | 17940261623340812 | 60946934 | — |
| `kinet_hit_re12p5k` | `6f3450` | 17940258615763301 | 60946933 | — |
| `kinet_hit_re12p5k` | `6f5a2b` (long) | 17940946168385530 | 60974403 | — |
| `kinet_hit_re12p5k` | `8a91f8` | 17940257272959581 | 60946933 | — |
| `kinet_hit_re12p5k` | `ad4dde` | 17940259570165601 | 60946932 | — |
| `kinet_hit_re12p5k` | `c5ccb2` | 17940260069416453 | 60946933 | — |
| `kinet_hit_re12p5k` | `e81d9c` | 17940266248824243 | 60946934 | — |
| `kinet_hit_re12p5k` | `f151b4` | 17940257265977533 | 60946933 | — |
| `kinet_hit_re12p5k` | `f3e96c` | 17940269563785333 | 60946935 | — |
| `kinet_hit_re25k` | `004ae2` | 17940275975826582 | 60947514 | — |
| `kinet_hit_re25k` | `0789a4` | 17940279376953770 | 60947550 | — |
| `kinet_hit_re25k` | `264498` | 17940288486064033 | 60948363 | — |
| `kinet_hit_re25k` | `2bf18d` | 17940289878432062 | 60948442 | — |
| `kinet_hit_re25k` | `49a8ad` | 17940286699580500 | 60948321 | — |
| `kinet_hit_re25k` | `6dd7f2` | 17940289878428443 | 60948442 | — |
| `kinet_hit_re25k` | `a9446b` | 17940287988170361 | 60948321 | — |
| `kinet_hit_re25k` | `bd2304` (long) | 17940947915032710 | 60974406 | — |
| `kinet_hit_re25k` | `c95586` | 17940287203678161 | 60948363 | — |
| `kinet_hit_re25k` | `d89acb` | 17940289748750340 | 60948363 | — |
| `kinet_hit_re25k` | `e72a16` | 17940282181166400 | 60948321 | — |
| `kinet_hit_re25k` | `eec89d` | 17940277342974211 | 60947514 | — |
| `kinet_hit_re50k` | `137164` | 17940306146763871 | 60991321 | 60992642 |
| `kinet_hit_re50k` | `32651c` | 17940307471378873 | 60992622 | 60994231 |
| `kinet_hit_re50k` | `3cf779` | 17940295416961021 | 60984315 | 60987207 |
| `kinet_hit_re50k` | `6729a8` | 17940296670884601 | 60985038 | 60987481 |
| `kinet_hit_re50k` | `85bd60` | 17940310189284001 | 60992643 | 60994232 |
| `kinet_hit_re50k` | `b73884` | 17940294136542090 | 60984265 | 60986991 |
| `kinet_hit_re50k` | `bea170` (long) | 17940954423728020 | 60995637 | 61006887 |
| `kinet_hit_re50k` | `cf7333` | 17940292529233901 | 60983733 | 60985583 |
| `kinet_hit_re50k` | `e47e04` | 17940294356203301 | 60984315 | 60987207 |
| `kinet_hit_re50k` | `f19e41` | 17940303312321230 | 60989908 | 60991791 |
| `kinet_hit_re50k` | `f2f9a7` | 17940293126804493 | 60983736 | 60985835 |

Each Re 5e4 seed was also run once at 256² for 10 000 steps in an earlier job (for `cf7333`,
job 60948847, identity key `1e3eea`); those runs are not the archived ones, and whether they
are the archive's `256_simulation` folder was not checked.

## `kinet_sod_gamma1p4`: `d17baf`

- **Withdrawn as a dataset on 2026-11-28.** No configuration reads this run any more: Sod's
  only reference is its exact solution (Kareem, 2026-11-27; `docs/datasets/logs/sod_shock_tube.md`,
  the entry of that date). The record stays, because decision 13 of
  `dataset_specs/BUILD_ORDER.md` keeps every kinet run reproducible, and the files stay on CFS.
- **Data:** `/global/cfs/cdirs/m4790/Data/kinet/sod/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en4/D2Q9_shape-3001-5_T-1000_H-d17baf.h5`
  (dated 2026-05-21) and its conversion `..._flat.h5`.
- **Copied:** `kinet_sod_gamma1p4/d17baf/d17baf.yaml` from `configs/` beside the data.
- **Recorded:** the configuration only; no commit, device, job id or command. The
  configuration does not record the initial states; they were read from the file's
  `initial_conditions/observables/` (density 1 and temperature 0.2 on the left, 0.125 and 0.16
  on the right, the jump between cells 1500 and 1501 of 3001).
- **Command** (composes; not executed):

  ```bash
  python -m kinet.apps.simulate case=sod/transonic \
      io.record_distributions=false io.record_equilibria=false \
      paths.data_root=$PSCRATCH/kinet_datasets
  ```

  The shipped case `sod/transonic` matches every recorded setting (3001 × 5 cells, 1000 steps,
  shifts 0.4, `use_static_weights: false`, extended closure for F and Levermore for G, entropic
  BGK with the piecewise stabilizer at scales 2.0, 1.851, 1.835, 1.818 and tolerances 0.001,
  0.01, 0.1, 1.0, γ = 1.4, viscosity 1e-4, Prandtl 0.71, Neumann at both ends of the tube)
  and the measured initial states.
- **Obstacles:** the configuration does not load (python tags, older keys) and the code and
  device are not recorded. The two γ = 2 runs below, made from one configuration by two kinet
  versions, agree to 7.6e-14 in density at step 1000, which suggests that this solver
  reproduces to round-off across versions (one comparison, not a guarantee).

## `kinet_sod_gamma2`: `c76b17` (default) and `15aa6b`

- **Withdrawn as a dataset on 2026-11-28**, for the reason and under the rule given for
  `d17baf` above.
- **Data:** `/global/cfs/cdirs/m4790/Data/kinet/sod/compressible_fluids/Pr-71en2_vuy-2_visc-25en3/D2Q9_shape-3001-5_T-1000_H-{c76b17,15aa6b}.h5`
  (dated 2026-05-29 and 2026-05-21) and their `_flat.h5` conversions, deleted on 2026-12-01 as
  unused; `python -m fmeval.data.convert_kinet` remakes them from the grouped files, which stay.
- **Copied:** `kinet_sod_gamma2/c76b17/c76b17.yaml` and `kinet_sod_gamma2/15aa6b/15aa6b.yaml`.
  They differ only in schema (`scheme:` and `solver: {type: lbm}` against `solver:`, and two
  `unit` lines), not in physics: the same run made by two kinet versions. `c76b17` was resumed
  (last segment 70 steps). Their density agrees to 0 at step 0, 6.2e-14 at step 500 and
  7.6e-14 at step 1000 (measured 2026-11-27).
- **Recorded:** the configuration only. The initial states, read from the files: density 0.5
  and temperature 0.2 on the left, **2.0** and 0.025 on the right.
- **Command** (composes; not executed):

  ```bash
  python -m kinet.apps.simulate case=sod/subsonic case.initial_conditions.right.density=2.0 \
      io.record_distributions=false io.record_equilibria=false \
      paths.data_root=$PSCRATCH/kinet_datasets
  ```

  The shipped `sod/subsonic` has a right density of 1.8, not the 2.0 of these runs, hence the
  override. Everything else matches the configuration (shifts 0.057, stabilizer scales 2.0,
  1.905, 1.851 and tolerances 0.01, 0.1, 1.0, γ = 2, viscosity 0.025).
- **Obstacles:** as for `d17baf`.
- The folder also holds `configs/8908d7.yaml`, the same physics in a third schema, with no data
  file; it was not copied.

## Supersonic cylinder: `a92b16`

- **Data:** `/global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-1000_H-a92b16.h5`
  (dated 2026-05-30), stopped at step 156 of 1000 (`kinet_rollout_status: interrupted`), with
  two checkpoints (`simulation_checkpoint_step-133.pt` and `-156.pt`) beside it.
- **Copied:** `supersonic_cylinder/a92b16/a92b16.yaml`.
- **Recorded:** the configuration only.
- **Command, closest on the current kinet** (composes; not executed):

  ```bash
  python -m kinet.apps.simulate case=flow_around_objects/cylinder 'case.lattice.shifts=[0.4,0.0]' \
      'case.collision.stabilizer.scales=[2.0,1.905,1.481]' \
      'case.collision.stabilizer.tolerances=[0.01,0.1,1.0]' \
      io.record_distributions=false io.record_equilibria=false \
      paths.data_root=$PSCRATCH/kinet_datasets
  ```

- **Cannot be reproduced exactly:** the old configuration describes the cylinder only by
  centre (166, 150) and radius 20, while the current case states a link-wall enforcement and a
  wall model whose old equivalents are not recorded; it has keys with no current counterpart
  (`initial_conditions.Ns: 0.6`, `collision.enforce_positive: true`); the current case's
  shift is 0.55, so the override restores 0.4; and the run never finished. Step 28 of
  `BUILD_ORDER.md` reruns it as a new run rather than a reproduction.

## Runs made for the plan: `kinet_re5e4_timing/` and `taylor_green_re50/` (2026-11-27)

The first jobs of `BUILD_ORDER.md` (steps 15 and 16) were archived by the job agent in one
folder per run, named by run rather than identity key, each with a `RUN.txt` that holds the
exact command, the environment script, the working directory, the kinet branch and commit
(`perf/cleanup`, `d1cd353b8`), the GPU and torch version, the Slurm job and its `sacct` line,
and the rollout's path, beside `config.yaml`, `resolved_config.yaml`, `run_provenance.yaml` and
`manifest.yaml`. The job's launch and comparison scripts are in `taylor_green_re50/_scripts/`
and its measured errors and timings in `_results/`. The identity keys and the conversion
command of the eight Taylor–Green runs (`python -m fmeval.data.convert_kinet`, to
`kinet/taylor_green_vortex/weakly_compressible_isoT_fluids/`) are in
`docs/datasets/logs/taylor_green_vortex.md`. Not recorded: whether the kinet tree had
uncommitted changes. `kinet_re5e4_timing/` is a timing run, not a dataset.

## Runs of the second batch: `shear_layer_refinement/`, `kinet_sod_refinement/`, `supersonic_cylinder_rerun/` (2026-11-27)

The job agent archived these as it did the first jobs: one folder per run, named by run, each with
a `RUN.txt` (the exact command, the environment script, the working directory, the kinet branch
and commit, `perf/cleanup` at `d1cd353b8`, the GPU, one A100, and torch 2.15.0, the Slurm job and
its `sacct` line, the rollout's path) beside `config.yaml`, `resolved_config.yaml`,
`run_provenance.yaml` and `manifest.yaml`. The launch script (`run_kinet_job.sh`), the run lists,
the comparison scripts and their result tables are in `_scripts_batch2/`. Not recorded: whether
the kinet tree had uncommitted changes. Each folder's rollout, its identity key, and the step after
the simulation:

| Folder | Job | Rollout under `/pscratch/sd/k/khegazy/kinet_datasets/` | Converted to, under `/global/cfs/cdirs/m4790/Data/kinet/` |
|---|---|---|---|
| `shear_layer_refinement/sl_re5e4_N128_t045` | 62102236 | `shear_layer_refinement/doubly_periodic/shear_layer/046744f0/tiers/full/rollout.h5` | `doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1_refinement/N128.h5` |
| `shear_layer_refinement/sl_re5e4_N256_t045` | 62102236 | `.../shear_layer/2686f5c9/tiers/full/rollout.h5` | `.../sys_Re-5e4_Ma-1en1_refinement/N256.h5` |
| `shear_layer_refinement/sl_re5e4_N512_t045` | 62102236 | `.../shear_layer/2b86fad7/tiers/full/rollout.h5` | `.../sys_Re-5e4_Ma-1en1_refinement/N512.h5` |
| `kinet_sod_refinement/sod_g1p4_N751` | 62102238 | `sod_refinement/sod/transonic/aee3fbb1/tiers/full/rollout.h5` | `sod/compressible_fluids/Pr-71en2_vuy-1.4_refinement/N751.h5` |
| `kinet_sod_refinement/sod_g1p4_N1501` | 62102238 | `.../transonic/dd337542/tiers/full/rollout.h5` | `.../Pr-71en2_vuy-1.4_refinement/N1501.h5` |
| `kinet_sod_refinement/sod_g1p4_N3001` | 62102238 | `.../transonic/d1cac664/tiers/full/rollout.h5` | `.../Pr-71en2_vuy-1.4_refinement/N3001.h5` |
| `supersonic_cylinder_rerun/cyl_m1p8_re300_T2000` | 62103249 | `supersonic_cylinder/flow_around_objects/cylinder/33f78849/tiers/full/rollout.h5` | `flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-3e2/D2Q9_shape-500-300_T-2000_H-33f78849.h5` |
| `supersonic_cylinder_rerun/cyl_m1p8_re300_T1000` | 62102861 | `supersonic_cylinder/flow_around_objects/cylinder/0c3cc349/tiers/full/rollout.h5` | not converted: the 2000-step run supersedes it |
| `supersonic_cylinder_rerun/cyl_m1p8_test200_shift0p4`, `..._shift0p55` | 62102239 | `supersonic_cylinder_test/shift0p4/...`, `.../shift0p55/...` | not converted: 200-step tests of the lattice shift |

Every conversion is `python -m fmeval.data.convert_kinet <rollout> <destination>`, run on
2026-11-27 from the repository's `.venv` on a login node; each converted file was read back with
`KinetRawTrajectory` and found equal to its rollout at every frame and on its clock. The datasets
that read them are `kinet_shear_layer_refinement` (`docs/datasets/logs/reynolds_ladder_2d.md`) and
`kinet_sod_refinement` (`docs/datasets/logs/sod_shock_tube.md`); the cylinder run is converted but
read by no configuration (`docs/datasets/logs/supersonic_cylinder.md`). The cylinder rollouts under
`supersonic_cylinder/` and `supersonic_cylinder_test/` and the converted `33f78849` file were
deleted on 2026-12-01 (section "Deleted on 2026-12-01" below).

## The shear-layer ensemble: `shear_layer_ensemble/` (2026-11-27)

**Superseded on 2026-11-28.** `kinet_shear_layer_ensemble` now reads the ensemble rerun on 2048^2
from the new reference (the section "The shear layer rebuilt on a fine grid" below). This section
stays as the record of the first ensemble, whose converted files were deleted from CFS on
2026-11-28 and whose rollouts, with the validation runs, were deleted from scratch on 2026-12-01.

The perturbed-initial-condition ensemble of build-order step 21, archived by the job agent in
commit `88af352`: the driver (`ensemble_driver.py`, which continues every member of one start in
one process from the populations `kinet_re5e4` stores, reordered from the old D2Q9 order), the
launch script, the analysis script (`ensemble_checks.py`), one folder per job with its `RUN.txt`
(command, kinet `perf/cleanup` at `d1cd353b8`, one A100, the `sacct` line, every run's seed,
status and size) and composed configuration, `config_vs_dc804f.txt` (the composed configuration
against the archived reference's, key by key), `validation.txt` (the zero-perturbation
continuation reproduces the stored frames to 2e-10 at step 100; every perturbation's rms,
divergence and band) and `ensemble_results.txt` (spread, single-truth ratios, decorrelation by
scale, the amplitude check). Jobs 62103586, 62103587 and 62103588 made the 17 runs of starts
2000, 5000 and 8000 (5000 steps, every 10th saved, density, velocity, pressure, vorticity and the
two stability fields); job 62103496 the validation runs, under `_validation/`, not converted.

| Runs under `/pscratch/sd/k/khegazy/kinet_datasets/shear_layer_ensemble/` | Job | Converted to, under `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/` |
|---|---|---|
| `start_02000/member_{00..16}_amp1e-03/rollout.h5` | 62103586 | `sys_Re-5e4_Ma-1en1_ensemble/start_02000/member_{00..16}_amp1e-03.h5` |
| `start_02000/member_00_amp1e-02/rollout.h5` (the amplitude check) | 62103586 | not converted: not a member |
| `start_05000/member_{00..16}_amp1e-03/rollout.h5` | 62103587 | `sys_Re-5e4_Ma-1en1_ensemble/start_05000/member_{00..16}_amp1e-03.h5` |
| `start_08000/member_{00..16}_amp1e-03/rollout.h5` | 62103588 | `sys_Re-5e4_Ma-1en1_ensemble/start_08000/member_{00..16}_amp1e-03.h5` |

Each conversion is `fmeval.data.convert_kinet.convert_kinet_grouped(<rollout>, <destination>)`,
run on 2026-11-27 from the repository's `.venv` on a login node (51 files, 1.051 GB each, 53.6 GB,
113 s): the initial condition as frame 0, step 1 dropped, then every 10th step to 5000 (501
frames); density, velocity and vorticity (the gauge pressure is not carried). Each converted file
was checked equal to its rollout at frames 0, 1, 250 and 500 in every field, on its step index and
at both ends of its clock. The dataset that reads them is `kinet_shear_layer_ensemble`
(`docs/datasets/logs/reynolds_ladder_2d.md`). The amplitude-check run and the validation runs were
on scratch only and were deleted with it; what they showed is in the archived tables.

## Degraded reruns of the isotropic realisations: `isotropic_candidates/` (2026-11-27)

Since 2026-11-28 the `_candidates` datasets read the reruns of section "Fine-grid isotropic
realisations" below, made against the $512^2$ realisations by the same driver, extended; the scripts
in `isotropic_candidates/` are that extended version, and the step-20 runs below are reproduced
with `--grid 256` (the default), apart from two things: the io option was renamed on the way to kinet
`e67a1136e` (`io.record_distributions`, now `io.record_populations`, so the driver as it stands
composes only on the newer kinet), and the driver now writes only density, velocity, vorticity and
the clocks, where the step-20 rollouts also hold the gauge pressure, the temperature and the
mesoscopic fields (the simulation is the same).

Build-order step 20: 105 kinet runs, each a rerun of one of the five evaluated realisations of
`kinet_hit_re12p5k`, `kinet_hit_re25k` or `kinet_hit_re50k`, started from that realisation's
stored step-0 fields and changed in one way (`control`, `grid128`, `grid64`, `re0.9`, `re0.75`,
`re0.5`, `bgk`; 5 realisations × 7 kinds × 3 Reynolds numbers). The job agent ran them; the
dataset agent copied the files below on 2026-11-27 with `shutil.copyfile` and compared each byte
for byte with its source under `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/isotropic_candidates/`.

- **What is here.** The driver `candidates_driver.py` (kinet's library route: `compose_run_config`,
  `build_simulator`, `initial_state` from the realisation's frame 0, block-averaged for a coarser
  grid; one process per job), the launch script `run_candidates_job.sh`, the job record writer
  `write_run_txt.py`, the six argument files `args_re<Re>_{a,b}.txt`, `submitted.txt` (the six
  `sbatch` lines that ran) and `submitted_cancelled_20261127.txt` (six earlier submissions of the
  same jobs, cancelled), one folder per job with its `RUN.txt` and argument file, `configs/` with
  each kind's composed run configuration (`Re-<Re>_<kind>.json`) and kinet's saved `config.yaml`
  of its first run (`Re-<Re>_<kind>_config.yaml`; the five runs of a kind have identical
  configurations, checked on `Re-25k/grid64`), and the job's checks: `candidates_checks.py`,
  `candidates_checks.txt` and `candidates_checks.json` (relative L2 distances of velocity and
  vorticity, energy and enstrophy ratios, and three expected orderings, per realisation, kind and
  frame). The library route writes no `resolved_config.yaml` or `run_provenance.yaml`; the
  composed configuration and `RUN.txt` stand in for them, as for the shear-layer ensemble.
- **Recorded in each `RUN.txt`.** The exact `sbatch` line, the working directory, the
  environment script (`/pscratch/sd/k/khegazy/kinet_datasets/_work/env.sh`: kinet's `.venv`,
  `KINET_PROJECT`, caches on scratch), kinet `perf/cleanup` at `d1cd353b83e9`, no uncommitted
  changes, torch `2.15.0+cu132`, one NVIDIA A100-SXM4-40GB, the `sacct` line, and for every run
  its stop reason, rollout status, last saved step, saved frames, the largest difference between
  its stored initial condition and the fields handed in (at most 5.6e-16), its wall time and its
  size. Every run reached its last step. Jobs: 62104552 and 62104553 (Re 2.5e4), 62104554 and
  62104555 (Re 1.25e4), 62104556 and 62105660 (Re 5e4), all on the GPU debug queue.
- **Left out.** Each job's `log_1.txt` (0.85 to 1.08 MB each, 5.8 MB in all; kinet's log
  without its per-step progress lines) and `slurm_<job>.out` (the raw Slurm output, whose content
  is in `RUN.txt`). Both stay in the scratch folder above until it is purged. Nothing in the copied
  files is an email address, a token or a credential (searched with regular expressions; the
  matches of an email pattern are Hydra overrides such as `collision@case.collision`). The one
  path into a home directory is the kinet checkout in `write_run_txt.py`, the same path this
  README's environment block gives.
- **Raw output.** `/pscratch/sd/k/khegazy/kinet_datasets/isotropic_candidates/Re-<Re>/<kind>/<key>/rollout.h5`,
  275.7 GB (256.7 GiB) for the 105 rollouts (`rollout.vtkhdf` beside each is a hard link to the
  same file). Scratch is purged after about eight weeks. Every run is reproducible from this
  folder: `python -u -B candidates_driver.py --re <Re> --kinds <kinds> --out <dir>` with the
  environment above, from the archived realisation's converted file (the driver reads frame 0 of
  `sys_Re-<Re>_Ma-1en1/<key>.h5` on CFS). Whether such a rerun is bitwise identical to these
  runs has not been checked.
- **After the simulation.** Each kept run, and each realisation at the same stride, was converted
  by `fmeval.data.convert_kinet.convert_kinet_grouped(<rollout>, <destination>, every=N)` on
  2026-11-27 from the repository's `.venv` on a login node (105 files, 3.51 GB, 425 s with the
  checks), to `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-<Re>_Ma-1en1_candidates/<key>/<kind>.h5`,
  with `N` 50 for the 256^2 and 128^2 runs and 25 for the 64^2 runs, so every file holds the
  realisation's frames 0, 50, ..., 1000. `reference.h5` beside them is the realisation's archived
  rollout (`neurde/hit_scaling/Re-<Re>_Ma-1en1_2d/<key>/tiers/{full,256}/rollout.h5`) converted
  with `N = 50`. Each converted file was checked equal to its rollout at every kept frame and
  field, and each `reference.h5` equal to the realisation's full converted file read with
  `frame_stride=50`. Not converted: the Re 5e4 runs `re0.9`, `re0.75` and `re0.5` (15 runs; why is
  in `docs/datasets/logs/decaying_isotropic_2d.md`, section 7).

The datasets that read them are `kinet_hit_re12p5k_candidates`, `kinet_hit_re25k_candidates` and
`kinet_hit_re50k_candidates` (`docs/datasets/logs/decaying_isotropic_2d.md`, section 7).

## Fine-grid isotropic realisations and their degraded reruns: `isotropic_fine/` (2026-11-28)

Superseded the same day by the 1024² rebuild of the next section; this section records the 512²
intermediate. Its rerun files, and the realisation files of the 18 keys rebuilt on 1024², were
deleted from CFS once their 1024² replacements were checked; the 512² files of the other 13
realisations and their step-0 fields on 512² were deleted on 2026-12-01 as unused (section
"Deleted on 2026-12-01" below), and the step-0 fields on 512² of the 18 rebuilt keys stay. Its
scratch output was deleted on 2026-11-30 (`isotropic_1024/deleted.txt`).

The realisations of `kinet_hit_re12p5k`, `kinet_hit_re25k` and `kinet_hit_re50k` and the degraded
reruns of the three `_candidates` datasets, all simulated again on 2026-11-28 after Kareem's rule
that every simulation be fine enough for its artifacts to be negligible
(`docs/datasets/logs/decaying_isotropic_2d.md`, section 8, which holds the measurement, the
criterion and the decisions). They replace, as what the configurations read, the runs of the two
sections above, whose records stay as they are. The files below were copied with `shutil.copyfile`
from `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/isotropic_fine/` and compared byte for byte
with their sources.

- **Code.** kinet `origin/main` at `e67a1136e8a0312d21070b6ccd48c2de195afa1c`, run from a detached
  worktree `/pscratch/sd/k/khegazy/kinet_worktrees/hit_fine` (removed on 2026-12-01; see the section
  "Deleted on 2026-12-01" for how to recreate it) with no uncommitted changes, through
  kinet's own `.venv` with `PYTHONPATH` and `KINET_PROJECT` pointing at the worktree (`env.sh`); torch
  `2.15.0+cu132`; every run on one NVIDIA A100-SXM4-40GB. The scripts are the step-20 ones in
  `isotropic_candidates/`, extended rather than copied: `candidates_driver.py` gained the kinds
  `grid256`, `grid512` and `grid1024`, the option `--grid` (the reference's simulation grid, on which
  `control`, `re*` and `bgk` run), `--save-every`, `--refs` (the folder whose frame 0 starts each
  run), `fourier_interpolate` (a stored step-0 field put on a finer grid) and a record policy that
  writes density, velocity, vorticity and the clocks only; `run_candidates_job.sh` takes its folder
  and environment script from `P` and `ENV_SH`; `write_run_txt.py` serves both job scripts;
  `candidates_checks.py` reads a run's grid from its summary and its references from a named folder.
  New: `run_realisations_job.sh` (the realisation pipeline), `convergence_checks.py` (the grid
  comparison), `convert_candidates.py` (the conversion and its checks), `ladder_mildest_levels.py`
  (the mildest ladder steps), `alpha_range.py` (the recorded relaxation factor) and
  `pipeline_check.py` (a converted realisation against its separately run convergence run). kinet's current io option
  `io.record_populations` was named `io.record_distributions` on the commit of the step-20 runs; the
  driver now writes the new name, so it no longer composes on that older commit as it stands. The
  jobs ran the driver from the provenance folder as it grew during the work (the kinds `grid256`
  and `--grid` came before the candidate jobs, `--record-stability` before the candidate jobs and
  after the realisation jobs had started); each version only added options and kinds and left the
  earlier kinds' runs unchanged, and the archived file is the last, byte-identical to the
  provenance copy.
- **Initial fields.** Every run starts from a realisation's stored step-0 density and velocity:
  block-averaged for a coarser grid, Fourier-interpolated (zero-padded, phase-shifted to kinet's cell
  centres) for a finer one, with equilibrium populations. The realisations themselves start from the
  step-0 fields of the archived files of 2026-11-26 (`sys_Re-<Re>_Ma-1en1/<key>.h5`), so a key keeps
  its initial field.
- **What is here.** `env.sh`; `submitted.txt` (every `sbatch` line, with the jobs cancelled while
  pending marked); one argument file per job (`args_*.txt`); one folder per job, `job_<id>/`, with
  `RUN.txt` (the `sbatch` line, `sacct`, the kinet commit and its state, torch, the environment, the
  working directory, each step's return code and wall time, and per run the stop reason, rollout
  status, last saved step, saved frames, the largest difference between the stored initial condition
  and the fields handed in, wall time, size and path), each kind's composed configuration
  (`Re-<re>_<kind>.json`) and kinet's saved `config.yaml` of its first run; and, for each
  realisation, `coarse_grain/job_<id>_<key>/` with the `resolved_config.yaml` and
  `run_provenance.yaml` of its `kinet.apps.coarse_grain` run (32 folders: the 31 and the pipeline
  test). 380 files, 1.33 MB. The text outputs of the checks: `convergence_checks.txt`,
  `ladder_mildest_levels.txt`, `alpha_range.txt`, `pipeline_check.txt`, `candidates_checks.txt` and
  `.json`, and the conversion logs `convert_candidates_<re>.txt`; `deleted.txt` lists every file this
  work deleted from scratch, with its size and why. Left out: kinet's logs (`log_<i>.txt`, `sim_<key>.txt`, 100 to 300
  kB each), the raw Slurm output (its content is in `RUN.txt`) and `convergence_checks.json`
  (2.7 MB; every number in it is in the `.txt`); they stay in the provenance folder until scratch is
  purged. Nothing in the copied files is an email address, a token or a credential (searched with
  regular expressions).
- **The relaxation factor.** Every configuration but `bgk` pairs the `entropic` stabiliser with
  kinet's `entropic` equilibrium (`simulate_equilibrium_closure: {F: {type: entropic}}` in each
  `Re-<re>_<kind>.json`); the recorded $\alpha$ stays within [1.9984, 2.0010] on $512^2$ and
  [1.99992, 2.00009] on $1024^2$ (`alpha_range.txt`).
- **Convergence runs** (`convergence/<key>/Re-<re>/<kind>/`, and `c95586`'s first two runs in
  `convergence/Re-25k/`): two realisations per Reynolds number on $256^2$ (`control`) and $512^2$,
  one or both also on $1024^2$, saved every 50 frames' worth of steps; debug jobs 62134509 (with a
  $1024^2$ throughput test of 4000 steps), 62135807, 62135809, 62135810, 62136181, 62136182 and
  62136220.
- **Realisations.** For each key, `run_realisations_job.sh RE 512 OUT DEST STEP0 KEY...`:
  1. simulate: `python -u -B candidates_driver.py --re RE --kinds grid512 --keys KEY --save-every 2
     --out OUT --force` (20 000 steps, every second saved, 84 GB);
  2. coarse-grain: `python -m kinet.apps.coarse_grain case=homogeneous_isotropic_turbulence/Re-50k_Ma-1en1
     task=coarse_grain '++task.targets_spatial=[256,256]' ++task.input_file=<rollout.h5>
     ++task.tier_layout=flat ++task.output_dir=<run>/tier256 ++task.scheduler=threads
     '++case.discretization.spatial.grid=[512,512]' ++case.discretization.temporal.grid=20000
     ++case.physics.parameters.reynolds=<Re> ++launch.device=cpu ++paths.data_root=<run>/_cg_root`
     (block mean, temporal factor 2, `time_method` last, vorticity recomputed spectrally);
  3. thin: `python thin_every10.py <tier>` (`kinet_hit_launch/thin_every10.py`, unchanged);
  4. keep the step-0 fields: the rollout's `initial_conditions` group and root attributes copied by
     h5py to `STEP0/<key>.h5`;
  5. convert: `python -m fmeval.data.convert_kinet <tier> DEST/<key>.h5` from this repository's
     `.venv`, then check that it opens with `KinetRawTrajectory`, holds 1001 frames at steps 0, 10,
     ..., 10 000 and no non-finite value;
  6. delete the $512^2$ rollout (`rollout.h5` and its hard link `rollout.vtkhdf`), on Kareem's
     instruction of 2026-11-28; the thinned tier (2.1 GB) stays on scratch.

  31 debug jobs, one realisation each, 62136669, 62136675, 62136677, 62137729, 62138014, 62138359, 62139251, 62139473, 62139480, 62140358, 62140398, 62141383, 62141384, 62141385, 62142157, 62142335, 62142743, 62142813, 62143343, 62143398, 62143866, 62144052, 62144680, 62144901, 62145734, 62146759, 62147845, 62147977, 62149198, 62150029 and 62151104; the
  pipeline test of job 62135133 ran the same chain on `c5ccb2` into a test folder, deleted since. The pipeline's product was checked once against an independent route: the converted
  file of a test run of `c5ccb2` was bitwise equal, at frames 0, 5, 100, 150, 550 and 1000, to the
  $2 \times 2$ block mean of the separately run $512^2$ convergence run of `c5ccb2` (saved every 100
  steps instead of every 2), so the GPU run did not depend on its save cadence and kinet's coarse
  graining is exactly a block mean here.
- **Degraded reruns** (`candidates/Re-<re>/<kind>/<key>/`): `control`, `re0.9`, `re0.75`, `re0.5` and
  `bgk` with `--grid 512 --save-every 200` from the archived step-0 fields (the realisations' own
  start); `grid256`, `grid128` and `grid64` with `--refs <DEST>` from the new realisations' stored
  step-0 fields, saved as in step 20; all with `--record-stability`, which also writes the entropic
  relaxation factor. 12 debug jobs (62149369, 62150414, 62151215, 62151492, 62152320, 62152323,
  62152953, 62153450, 62153797, 62154408, 62155099, 62155310), 120 runs, 2.1 GPU-node hours; every run
  reached its last step. Converted by `python convert_candidates.py RE
  <OUT> <CFS>/sys_Re-<re>_Ma-1en1_sim512_candidates <tier pattern> <DEST>`, which keeps the
  realisation's frames 0, 50, ..., 1000 of every run (`every` 5 at $512^2$, 50 at $256^2$ and
  $128^2$, 25 at $64^2$), writes `reference.h5` from the realisation's thinned tier, and checks every
  kept frame against its rollout slot and `reference.h5` against the realisation's full file at
  stride 50. The checks of step 20 were repeated with `python candidates_checks.py <OUT>
  candidates_checks 12p5k=<DEST 12p5k> 25k=<DEST 25k> 50k=<DEST 50k>`.
- **Files on CFS**, under `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/`:
  `sys_Re-<Re>_Ma-1en1_sim512/<key>.h5` (31 realisations, 2 099 517 536 bytes each),
  `sys_Re-<Re>_Ma-1en1_sim512_step0/<key>.h5` (31 step-0 fields on $512^2$, 8 402 968 bytes each) and
  `sys_Re-<Re>_Ma-1en1_sim512_candidates/<key>/<kind>.h5` (135 files, 14 743 604 880 bytes: 75 reruns on
  $512^2$ of 176 189 680 bytes, 15 each on $256^2$, $128^2$ and $64^2$ of 44 069 104, 11 038 960 and
  2 781 424 bytes, and 15 `reference.h5` of 44 069 104 bytes). Nothing that existed there
  before was changed or deleted.
- **Raw output on scratch**, under `/pscratch/sd/k/khegazy/kinet_datasets/isotropic_fine/`: the
  thinned $256^2$ tiers of the realisations (`realisations/dbg_<key>/Re-<re>/grid512/<key>/tier256/`,
  2.1 GB each, 65.1 GB), the rollouts of the $256^2$, $128^2$ and $64^2$ reruns (`candidates/`) and the
  $256^2$ convergence runs; every $512^2$ and $1024^2$ rollout was deleted (`deleted.txt` in the provenance folder lists each with
  its size). Every deleted run is regenerated by its `RUN.txt` command and this folder's scripts on
  the same kinet commit; for the realisations that was shown bitwise (the check above), for the others
  it is expected (my inference from the same check).

## The 1024² isotropic realisations and their degraded reruns: `isotropic_1024/` (2026-11-28)

The realisations of `kinet_hit_re12p5k`, `kinet_hit_re25k` and `kinet_hit_re50k` and the degraded
reruns of the three `_candidates` datasets, rebuilt on 2026-11-28 and 2026-11-29 from 1024²
simulations after Kareem's decision "run at 1024" (`docs/datasets/logs/decaying_isotropic_2d.md`,
section 10). Eighteen of the 31 realisations were rebuilt: the five evaluated at each Reynolds number
and three more at 1.25e4. On 2026-11-29 Kareem judged 1024² too expensive to go further, so the other
13 were not rebuilt; their 512² files and 512² step-0 fields, and the converted archive copies of
twelve of them (all but `004ae2`), were deleted on 2026-12-01 as unused (section "Deleted on
2026-12-01" below). The records of the 512² runs stay; the 512² step-0 fields of the 18 rebuilt
keys stay too (an OpenFOAM candidate starts from them). The files below were copied with `shutil.copyfile` from
`/pscratch/sd/k/khegazy/kinet_datasets/_provenance/isotropic_1024/` and compared byte for byte with
their sources.

- **Code.** kinet `e67a1136e`, the same detached worktree, `.venv` and A100 as the 512² runs, with
  `env.sh` here. The scripts are the ones in `isotropic_candidates/`, extended again: the driver
  gained the kind `grid2048` and the option `--no-vorticity` (a run that kinet's coarse graining
  reduces does not need kinet's vorticity, which the coarse graining recomputes), and
  `run_realisations_job.sh` now simulates the next realisation while it post-processes earlier
  ones in the background, at most `MAXPOST` (4 here) at once, so at most five 1024² rollouts exist
  per job, skips the simulation of a key whose complete rollout is already on scratch, and coarse-grains
  with `'++task.chunks={X0:1024,X1:1024}'` (one dask chunk per stored frame: kinet's default of 256
  cells made every 1024² frame be read sixteen times, about eleven times slower);
  `convergence_checks.py` also reports the density fluctuation's distance;
  `pipeline_check.py` takes the grid; `ladder_mildest_levels.py` also reports density.
- **What is here.** As in `isotropic_fine/`: `env.sh`, `submitted.txt`, one `args_*.txt` per job, one
  `job_<id>/` per job with `RUN.txt` and each kind's composed configuration, `coarse_grain/job_<id>_<key>/`
  with each realisation's coarse-graining configuration and provenance, the check outputs
  (`convergence_checks.txt`, `ladder_mildest_levels.txt`, `alpha_range.txt`, `pipeline_check.txt`,
  `candidates_checks.txt` and `.json`, `convert_candidates_<re>.txt`), `verify_realisations.py` and
  its output (each converted realisation against its interpolated start and its 512² file, run before
  that file was deleted) and `deleted.txt`. 340 files, 1.31 MB. Left out, as for `isotropic_fine/`:
  kinet's logs, the raw Slurm output (in `RUN.txt`) and `convergence_checks.json`. Nothing in the
  copied files is an email address, a token or a credential (searched with regular expressions).
  `candidates_checks.py` gained the ordering 256² above 512², and `write_run_txt.py` lists only the
  keys a job named, since several jobs shared an output folder.
- **Runs**, all on one A100 of a whole GPU node (four A100s), 51.6 node-hours in all:
  1. *Convergence*: job 62189659 (debug) ran `cf7333` at Re 5e4 on 1024² and 2048²
     (`args_conv_2048.txt`), with the throughput test 62189644; 0.78 node-hours.
  2. *Realisations*, `run_realisations_job.sh RE 1024 OUT DEST STEP0 KEY...` as in `isotropic_fine/`
     with `--save-every 4 --no-vorticity` and the chunk setting above: the pipeline test 62189641; four
     2 h 45 min jobs that timed out after simulating eight keys (62197329, 62197331, 62197332,
     62197333); four 8-hour jobs that simulated the remaining ones and were cancelled while their
     coarse graining crawled (62216389 to 62216392); two jobs cancelled after ten minutes
     (62235881, 62235883); and the six jobs that post-processed all 16 complete rollouts and
     simulated `e72a16` and `f19e41` (62240650 to 62240655, 2 h 15 min to 2 h 30 min each). Jobs
     cancelled while pending are marked in `submitted.txt`. 40.1 node-hours.
  3. *Degraded reruns* (`candidates/Re-<re>/<kind>/<key>/`), all with `--record-stability`:
     `control`, `re0.9`, `re0.75`, `re0.5` and `bgk` with `--grid 1024 --save-every 400` and
     `grid512` with `--save-every 200`, from the archived step-0 fields (the realisations' own
     start); `grid256`, `grid128` and `grid64` with `--refs <DEST>` from the new realisations' stored
     step-0 fields. 35 debug jobs (`submitted.txt`, tags `cand_*`), 135 runs, 10.7 node-hours; seven
     jobs ended at the walltime with their last run stopped cleanly by kinet's guard, and those runs
     were rerun (`cand_*_rest`). Every run reached its last step. Converted by `python
     convert_candidates.py RE <OUT> <CFS>/sys_Re-<re>_Ma-1en1_sim1024_candidates <tier pattern>
     <DEST>` (`every` 5 for the 1024² and 512² kinds, 50 for 256² and 128², 25 for 64²), and checked
     by `python candidates_checks.py <OUT> candidates_checks 12p5k=<DEST 12p5k> 25k=<DEST 25k>
     50k=<DEST 50k>`.
- **Files on CFS**, under `/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/`:
  `sys_Re-<Re>_Ma-1en1_sim1024/<key>.h5` (18 realisations, 2 099 517 536 bytes each),
  `sys_Re-<Re>_Ma-1en1_sim1024_step0/<key>.h5` (18 step-0 fields on 1024², 25 180 184 bytes each) and
  `sys_Re-<Re>_Ma-1en1_sim1024_candidates/<key>/<kind>.h5` (150 files, 57 022 622 880 bytes: 75
  reruns on 1024² of 704 671 984 bytes, 15 on 512² of 176 189 680 bytes, 15 each on 256², 128² and
  64² of 44 069 104, 11 038 960 and 2 781 424 bytes, and 15 `reference.h5` of 44 069 104 bytes).
- **Deleted** (`deleted.txt` lists every file with its size): on CFS, the 18 superseded 512²
  realisation files (37 791 315 648 bytes), each once its 1024² replacement was checked, and the
  three `sys_Re-<Re>_Ma-1en1_sim512_candidates/` folders (135 files, 14 743 604 880 bytes) once
  the 1024² reruns were; on scratch, every 1024² and 2048² rollout once reduced and checked (each
  realisation's 251 715 215 461 bytes by its job), the 135 rerun rollouts (374 GB), the 18 thinned
  tiers (37.8 GB) and the scratch output of `isotropic_fine/` (118 GB). Every deleted run is
  regenerated by its `RUN.txt` command and the scripts here on the same kinet commit.

## Two-dimensional shock cases of the PonD solver: `shocks_2d/` (2026-11-27)

Build-order step 18: kinet's finite-volume (PonD) runs of the isentropic vortex, the oblique
Riemann problem and the double Mach reflection, and the throughput runs that sized them. The job
agent ran them and collected each run's record; the dataset agent copied the files below on
2026-11-27 with `shutil.copyfile` from `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shocks_2d/`
and compared each byte for byte with its source (129 files, 327 kB).

- **What is here.** One folder per run, named by run, each with its `RUN.txt` (the exact command,
  the `sbatch` line, the working directory `/pscratch/sd/k/khegazy/kinet_datasets/_work/shocks_2d/<run>`,
  the environment script, kinet `perf/cleanup` at `d1cd353b83e9` with no uncommitted changes, torch
  `2.15.0+cu132`, one NVIDIA A100-SXM4-40GB, the job's `sacct` line, the rollout's path and size,
  and the last-step check), `config.yaml`, `resolved_config.yaml`, `run_provenance.yaml` and
  `manifest.yaml`. `_scripts/` holds the launch script `run_kinet_job.sh`, the environment
  `env.sh`, the record writer `collect_provenance.sh`, and the job's checks and measurements
  (`check_vortex.py`, `check_oblique.py`, `check_dmr.py`, `file_anatomy.py`, `timings.py`,
  `plot_dmr_density.py`). `checks/` holds their outputs as text: the field, clock and boundary facts
  (`facts_fields_clock_boundaries.txt`), the file anatomy, the checks of every run against its
  exact solution or the exact incident shock, and the throughput table (`timings.txt`).
  `job_records/` holds the run lists each job was given, the submissions and the `sacct` table.
- **The runs.** Jobs 62107344 and 62107345 (throughput, folders `tput_*`; `tput_dmr_N480` of job
  62107345 was stopped by kinet's walltime guard after two steps and its rerun is `tput_dmr_N480b`),
  62108080 (vortex $64^2$ to $256^2$ to $t = 10$), 62108197 (oblique $400^2$), 62114361 (vortex $512^2$
  to $t = 2.5$, oblique $200^2$), 62114362 (double Mach reflection $480 \times 120$) and 62115657
  (vortex $256^2$ and $512^2$ at viscosity $10^{-7}$), all on the GPU debug queue. Every run reached
  its configured end time. Each is reproduced by the command in its `RUN.txt`, run with `env.sh`
  sourced from a fresh working directory and a fresh `paths.data_root`.

| Folder | Rollout under `/pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/` | Converted to, under `/global/cfs/cdirs/m4790/Data/kinet/` |
|---|---|---|
| `vortex_N64_t10` | `isentropic_vortex/isentropic_vortex/default/b88b17ce/tiers/full/rollout.h5` | `isentropic_vortex/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en5/N64.h5` (`--every 41`) |
| `vortex_N128_t10` | `.../default/beb1465e/...` | `.../Pr-71en2_vuy-1.4_visc-1en5/N128.h5` (`--every 41`) |
| `vortex_N256_t10` | `.../default/3ef597e9/...` | `.../Pr-71en2_vuy-1.4_visc-1en5/N256.h5` (`--every 41`) |
| `vortex_N512_t2p5` | `.../default/51b8cbdc/...` | not converted: pairs with no other run (`docs/datasets/logs/isentropic_vortex.md`, decision 1) |
| `vortex_N256_t2p5_mu1em7` | `.../default/cdbfed4c/...` | `.../Pr-71en2_vuy-1.4_visc-1en7/N256.h5` (`--every 11`) |
| `vortex_N512_t2p5_mu1em7` | `.../default/67d186ad/...` | `.../Pr-71en2_vuy-1.4_visc-1en7/N512.h5` (`--every 11`) |
| `obl30_N200` | `oblique_riemann/oblique_riemann/default/b5150399/tiers/full/rollout.h5` | `oblique_riemann/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en5_normal-30deg/N200.h5` (`--every 21`) |
| `obl30_N400` | `.../default/024f7fdf/...` | `.../normal-30deg/N400.h5` (`--every 21`) |
| `obl45_N200` | `.../default/5d9db066/...` | `.../normal-45deg/N200.h5` (`--every 19`) |
| `obl45_N400` | `.../default/83a3bce9/...` | `.../normal-45deg/N400.h5` (`--every 19`) |
| `dmr_N120_t0p2` | `double_mach_reflection/double_mach_reflection/default/a90f3f06/tiers/full/rollout.h5` | `double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N120.h5` (`--every 10`) |
| `tput_*` | `_throughput/<case>/...` | not converted: throughput runs, not datasets |

- **After the simulation.** Each conversion is `python -m fmeval.data.convert_kinet <rollout>
  <destination> --every N`, run on 2026-11-27 from the repository's `.venv` on a login node (ten
  files, 59.7 MB, under a second each): the initial condition and the last frame for the vortex and
  oblique runs, and steps 1000, 2000 and 2967 for the double Mach reflection; density, velocity and
  the absolute pressure, the clock the case's `time/time` (an adaptive-step run's rule,
  `fmeval/data/convert_kinet.py`). Each converted file was checked equal to its rollout's slot in
  every field and on the clock. The datasets that read them: `kinet_isentropic_vortex_mu1em5` and
  `_mu1em7` (`docs/datasets/logs/isentropic_vortex.md`), `kinet_oblique_riemann_30deg` and `_45deg`
  (`docs/datasets/logs/sod_shock_tube.md`), `kinet_double_mach_reflection`
  (`docs/datasets/logs/double_mach_reflection.md`).
- **Left out, and where it remains.** Each run's `simulate.log` (kinet's log, 9 to 51 kB each),
  its `sim_checkpoints_listing_before_delete.txt` (the listing of the checkpoint folder deleted
  when the run finished), and its own copies of `env.sh` and `run_kinet_job.sh`, identical to the
  ones in `_scripts/`; the job's density plot `checks/dmr_N120_density_t0p2.png` (84 kB; this
  folder's rule keeps configurations and records, not figures, and the page's figures are drawn by
  `python -m fmeval.cards dynamics`); and `_preempted/tput_dmr_N480_job62107345/` (the stopped
  run's command, configuration and log). All of these stay in
  `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shocks_2d/`, and the raw Slurm output in
  `/pscratch/sd/k/khegazy/kinet_datasets/_work/shocks_2d/`, until scratch is purged. Nothing in the
  copied files is an email address, a token or a credential (searched with regular expressions);
  the paths into a home directory are the kinet checkout and this repository, as in this README's
  environment block.
- **Raw output.** The rollouts above, uncompressed (`io.compression=null`, since the repository's
  `.venv` has no `hdf5plugin`), 13 MB to 260 MB each; a third of each is the `mesoscopic/`
  relaxation-time fields, which no setting switches off and the conversion drops. Scratch is purged
  after about eight weeks. Every run is reproducible from this folder; whether a rerun is bitwise
  identical to these runs has not been checked.

### The double Mach reflection on $960 \times 240$: `dmr_N240_debug/`, `dmr_N240_t0p2/` (2026-11-28)

The dataset agent reran the double Mach reflection on a grid twice as fine, under Kareem's rule of
2026-11-27 on resolution; why, and what it showed, are in
`docs/datasets/logs/double_mach_reflection.md` (decision 6 and the entry of 2026-11-28).

- **Code and environment.** kinet `origin/main` at `e67a1136e8a0`, the squash merge of
  `perf/cleanup`, in a detached worktree `/pscratch/sd/k/khegazy/kinet_worktrees/dmr_fine` (removed on
  2026-12-01; see the section "Deleted on 2026-12-01" for how to recreate it) with no
  uncommitted changes, run from kinet's own `.venv` with the worktree first on `PYTHONPATH`
  (`_scripts/env_dmr_fine.sh`); torch `2.15.0+cu132`, one NVIDIA A100-SXM4-40GB. On this commit the
  case's corrector key is `face_pc.max_iterations` and `io.record_distributions` is
  `io.record_populations`; the composed configuration was checked equal to `dmr_N120_t0p2`'s apart
  from the grid and the save cadence.
- **The command**, run by `_scripts/run_kinet_job_dmr_fine.sh` (the batch script with its working
  folder moved to `_work/shocks_2d/dmr_fine` and an optional second file of commands run after the
  simulations, here the coarse graining) in `<work>/dmr_N240_t0p2`, with a fresh data root in place of
  the one shown:

  ```bash
  sbatch --account=m4790 --constraint=gpu --qos=regular --nodes=1 --ntasks=1 --cpus-per-task=32 \
      --gpus-per-node=1 --time=03:00:00 --job-name=kinet-dmr240 \
      run_kinet_job_dmr_fine.sh job_records/runs_dmr240.txt job_records/post_dmr240.txt
  # runs_dmr240.txt: python -m kinet.apps.simulate task=simulate case=double_mach_reflection/default \
  #   case.discretization.spatial.grid=[960,240] io.save_every_n=2 io.record_populations=false \
  #   io.record_equilibria=false io.compression=null runtime_logging.every_n=100 \
  #   paths.data_root=/pscratch/sd/k/khegazy/kinet_datasets/shocks_2d/double_mach_reflection \
  #   distributed.is_distributed=false distributed.is_slurm=true
  # post_dmr240.txt: python -m kinet.apps.coarse_grain task=coarse_grain <the same overrides> \
  #   '++task.targets_spatial=[480,120]' (then [240,60]) task.temporal_factor=1 task.vorticity=none \
  #   'task.ignore_datasets=[VTKHDF/..., mesoscopic/..., observables/specific_energy, observables/temperature]'
  ```

  The debug test `dmr_N240_debug` is the same command with `case.discretization.temporal.length=0.03`
  and `io.save_every_n=10` on the debug queue (`job_records/runs_dmr240_debug.txt`).
- **The runs.** Job 62133981 (debug, 826 steps to $t = 0.03$, 23 min) and job 62134603 (regular,
  identity key `2d3f49f5`, 5992 steps to $t = 0.2$, 6555 s of stepping at 1.094 s per step, 1 h 57 min
  of job time, both coarse grainings 187 s); job 62134431 was a duplicate submission cancelled before
  it started. Each run folder holds `RUN.txt`, `config.yaml`, `manifest.yaml`, `resolved_config.yaml`
  and `run_provenance.yaml`; `dmr_N240_t0p2/coarse_grain_480x120/` and `coarse_grain_240x60/` hold the
  coarse-grain app's two files each. `job_records/` holds the run and command files, the submissions,
  the per-run records (`job_<id>_runs.txt`, `post_62134603.txt`) and `sacct_dmr240.txt`.
- **After the simulation.** `python -m fmeval.data.convert_kinet <data root>/double_mach_reflection/default/2d3f49f5/tiers/480-120/rollout.h5
  /global/cfs/cdirs/m4790/Data/kinet/double_mach_reflection/compressible_fluids/Pr-71en2_vuy-1.4_visc-1en2/N240_coarse-480-120.h5
  --times 0.07080358 0.13676752 0.2` (7.4 MB; steps 2050, 4054, 5992), checked equal to its source.
  The coarse graining that made the `480-120` tier, a mean over each $2 \times 2$ block with every
  saved frame kept, was `python -m kinet.apps.coarse_grain task=coarse_grain case=double_mach_reflection/default
  case.discretization.spatial.grid=[960,240] io.save_every_n=2 io.record_populations=false
  io.record_equilibria=false io.compression=null runtime_logging.every_n=100 paths.data_root=<data root>
  '++task.targets_spatial=[480,120]' task.temporal_factor=1 task.vorticity=none
  'task.ignore_datasets=[...]'` (the full list in `job_records/post_dmr240.txt`). From 2026-11-28
  to 2026-11-30 this file was the one `kinet_double_mach_reflection` read; it is now the middle run
  of a three-grid sequence, beside `N120.h5` and the $1920 \times 480$ run below
  (`docs/datasets/logs/double_mach_reflection.md`, decisions 7 and 8).
  The native run was block-averaged to $240 \times 60$ for the comparison by the command in
  `_scripts/coarse_grain_N120_to_240x60.txt`, into the work folder.
- **Checks** (text, under `checks/`): `check_dmr_N240.txt` (`check_dmr.py` on the native
  $960 \times 240$ field and on both coarse-grained tiers, thinned by `_scripts/thin_checks.py` to the
  saved frame nearest each time of `check_dmr_N120.txt`, with the bounds over all 2997 frames),
  `check_dmr_N240_debug_cg480x120.txt`, `check_dmr_N120_cg240x60.txt`, the comparisons
  `compare_N120_vs_N240cg_480x120.txt`, `compare_N120cg_vs_N240cg_240x60.txt` and
  `compare_N120_vs_N240_debug_cg480x120.txt` (`_scripts/compare_dmr.py`: relative L2 differences in the
  window, dips, the departure from the uniform post-shock state and its bands),
  `diagnostics_N240_full960x240_at_N120_times.txt` (the same on the native fine field) and
  `dip_locations_N240_full960x240.txt` (`_scripts/dip_locations.py`).
- **Left out, and where it remains.** The full 2997-frame check outputs (1.1 to 1.4 MB each), the
  runs' `simulate.log`, the Slurm output and four density plots stay in
  `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shocks_2d/` (`dmr_fine/`, `dmr_N240_*`) and
  `_work/shocks_2d/dmr_fine/` until scratch is purged. Nothing copied here is an email address, a
  token or a credential (searched with a regular expression).
- **Raw output deleted** on Kareem's instruction of 2026-11-27 ("after you downsample you should
  delete the fine grid simulation when you are finished with it"), on 2026-11-28: the
  $960 \times 240$ rollout (49.7 GB) and the debug rollout (1.4 GB), with the debug run's trial
  coarse-grained tiers; and, once the dataset read its file from CFS, the coarse-grained tiers of
  `2d3f49f5` (11.0 GB and 2.8 GB) and the native run block-averaged to $240 \times 60$ (1.4 GB). The
  commands above regenerate everything.

### The double Mach reflection on $1920 \times 480$: `dmr_N480_debug_a/`, `dmr_N480_debug_b/`, `dmr_N480_t0p2/` (2026-11-28 to 30)

The stored field of `kinet_double_mach_reflection` since 2026-11-30, run at Kareem's request
(`docs/datasets/logs/double_mach_reflection.md`, decision 8). Code, environment and job script are
those of the $960 \times 240$ run above (kinet `origin/main` at `e67a1136e8a0`, the same detached
worktree with no uncommitted changes, `_scripts/env_dmr_fine.sh`, one A100-SXM4-40GB, torch
`2.15.0+cu132`); the job script now also skips its run when the rollout named by the environment
variable `SKIP_IF_COMPLETE` is complete, so that a queued segment never relaunches a finished run.

- **The run is one run in eight resumed segments**, each the same command, which resumes from the
  last checkpoint (`job_records/runs_dmr480_<a..h>.txt`):

  ```bash
  python -m kinet.apps.simulate task=simulate case=double_mach_reflection/default \
      case.discretization.spatial.grid=[1920,480] io.save_every_n=4 io.record_populations=false \
      io.record_equilibria=false io.compression=null runtime_logging.every_n=100 \
      io.compact_after_trim=false io.async_drain.margin_s=1500 \
      paths.data_root=<data root> distributed.is_distributed=false distributed.is_slurm=true
  # each segment: sbatch --account=m4790 --constraint=gpu --qos=regular --nodes=1 --ntasks=1 \
  #   --cpus-per-task=32 --gpus-per-node=1 --time=02:40:00 --dependency=singleton \
  #   --job-name=kinet-dmr480 --export=ALL,SKIP_IF_COMPLETE=<rollout> \
  #   run_kinet_job_dmr_fine.sh runs_dmr480_<s>.txt post_dmr480.txt
  ```

  Identity key `3de3ca96`; 12 043 steps to $t = 0.2$ at 4.6 s per step, saved every fourth step
  (3022 frames, 200.6 GB), which puts a saved frame within two steps ($3.3 \times 10^{-5}$) of every
  time compared with the coarser runs. The last two settings are how to run it: kinet's walltime
  guard stops the stepping when the time left falls below its drain estimate, one step and
  `io.async_drain.margin_s` (240 s by default), and finalising a stopped segment of a 160 to 200 GB
  rollout takes over five minutes, more with compaction, so with the defaults a segment can be
  killed before it writes its checkpoint. Segments a to f ran without the two settings (segment
  e was killed that way and segment f redid its steps; segment f was then stopped with SIGUSR1
  through `srun --jobid=<job> --overlap`), g and h with them. `dmr_N480_t0p2/RUN.txt` gives every
  segment's job, `sacct` line, starting step and end; `segment_<s>/` holds each one's
  `resolved_config.yaml` and `run_provenance.yaml`. Segments of 2 h 40 min (the last 1 h 50 min)
  were used because 20-hour and 4-hour jobs did not start. Cost: 20.1 node-hours over ten jobs,
  2.7 of them lost to segment e.
- **The debug test** (`dmr_N480_debug_a/`, `_b/`; jobs 62189485 and 62189927): the same command with
  the default guard, on the debug queue, stopped by the walltime guard after 245 steps and resumed
  for 288 more; it measured 4.6 s per step and proved the stop and the resume.
- **After the simulation.** The coarse graining ran in job 62295425 after the last segment
  (`job_records/post_dmr480.txt`: the command of the $960 \times 240$ run with
  `'++task.targets_spatial=[480,120]'`, a $4 \times 4$ block mean, 1876 s, 22.2 GB with every saved
  frame), and `python -m fmeval.data.convert_kinet <tier> <CFS folder>/N480_coarse-480-120.h5
  --times 0.07080358 0.13676752 0.2` wrote the dataset's file (7.4 MB; steps 4150, 8165, 12043),
  checked equal to its source.
- **Checks** (text, under `checks/`): `check_dmr_N480.txt` (`check_dmr.py` on the native field and
  on the tier, thinned by `_scripts/thin_checks.py`, with the bounds over all 3022 frames), the
  comparisons `compare_N120_vs_N480cg_480x120.txt` and `compare_N240cg_vs_N480cg_480x120.txt`
  (`_scripts/compare_dmr.py`, which reads a converted file as well as a rollout),
  `diagnostics_N480_full1920x480_at_N120_times.txt`, `dip_locations_N480_full1920x480.txt`, and
  `exact_shock_width.txt` (`_scripts/exact_shock_width.py`: what the width and foot estimators read
  on an exact shock averaged onto the cells). `_scripts/analyse_N480.sh` runs them. Added on
  2026-11-30 for decision 9 of the dataset's log: `grid_tests_dmr.txt` (`_scripts/grid_tests_dmr.py`:
  decision 6's five tests on the three stored files, each read against what the exact solution
  reads on the same cells; it reads only the files on CFS).
- **Raw output deleted** on Kareem's instruction of 2026-11-27 once these checks were saved
  (2026-11-30): the rollout (200.6 GB, with its hard link `rollout.vtkhdf`) and the 480-120 tier
  (22.2 GB); kinet removed the run's six checkpoints (0.55 GB each) itself when the run completed.
  The debug run's rollout (9.0 GB) and two checkpoints (1.1 GB) were deleted on 2026-11-28.
  The commands above regenerate everything.

## Forced stationary two-dimensional turbulence: `forced_turbulence_2d/` (2026-11-27)

Build-order step 22: one kinet run of forced two-dimensional turbulence with a linear drag on
$1024^2$ cells, 220 000 steps, and the pilots that calibrated it. The job agent ran them and
collected each run's record; the dataset agent copied the files below on 2026-11-27 with
`shutil.copyfile` from `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/forced_turbulence/`
and compared each byte for byte with its source (88 files, 288 kB).

**Since 2026-11-28 the dataset is the 2048² entropic run `entropic_eq_2048_440000/` (identity
key `d1528bc2`), block-averaged to 1024²**; its section, "The rerun on 2048² with the entropic
solver", is at the end of this one. The records of the 1024² BGK run and its pilots below are kept as the
record of the calibration and of the earlier file, `7a817df3.h5`. That file and the raw output
of those runs were deleted on 2026-11-28 (`docs/datasets/logs/forced_turbulence_2d.md`).

**This run cannot be reproduced on unmodified kinet.** It needs two additions that kinet's
`perf/cleanup` branch refuses: a negative rate on the `linear` forcing law under
`rate_policy: constant`, which is a linear drag, and a `minimum_mode` key on `random_modes`,
which confines the force to a shell. They were made on the kinet branch `datasets/forced-drag`,
three commits on top of `perf/cleanup` at `d1cd353b8` (`af1c2f052` the two additions and their
tests, `ef76ae40b` the case file `Re-2700_Ma-1en1_forced_drag_2d.yaml` and its initialiser
entry, `55e7edfda` the case recalibrated and renamed `Re-40k_Ma-1en1_forced_drag_2d.yaml`). Those
three commits are the ones every run below records. The branch was later replayed onto kinet's
`main` and opened as pull request 289 of `khegazy/kinet`, where the commits have other hashes
(`docs/datasets/logs/forced_turbulence_2d.md` records the replay). The three original commits are kept here as patches, `kinet_patches/0001-*.patch` to
`0003-*.patch`, written by `git format-patch` with every email address replaced by
`address removed`; on 2026-11-27 each was checked to equal its commit's `git format-patch -1`
output apart from the series number in its subject line and that replacement. To rebuild the
code: `git checkout -b datasets/forced-drag d1cd353b8 && git am kinet_patches/*.patch` in a kinet
checkout (not executed).

- **What is here.** One folder per run, each with `RUN.txt` (the exact command, the `sbatch`
  line, the working directory, the environment script, the kinet worktree, branch and commit,
  the GPU, the job's `sacct` line, the rollout's path and size, and the last-step check),
  `config.yaml`, `resolved_config.yaml`, `run_provenance.yaml`, `manifest.yaml`, the command
  file `command_<job>.txt` and the job header `job_<job>_header.txt` (which prints the commit,
  that the worktree had no uncommitted changes, `kinet.__file__`, and the torch, CUDA, h5py and
  NumPy versions); `final_220000/` also holds `SUBMITTED.txt`, the record written at submission.
  At the top: the environment `env.sh` (kinet's own `.venv` with the worktree of the branch put
  first on `PYTHONPATH`), the launch script `run_forced_job.sh`, the record writer
  `collect_run.sh`, the two submissions `sbatch_final.txt` and `sbatch_final_debug.txt`, the
  check script `check_forced.py`, the calibration summary `calibration_summary.txt`, the
  functional check of the two additions `functional_check.py` with its output
  `functional_check_128.txt`, and the record of kinet's own tests on the branch,
  `kinet_tests_pytest.txt` (737 passed, at `ef76ae40b`). `checks/` holds the text output of
  `check_forced.py` for every run (`final_220000.txt` is the check of the dataset's file), the
  comparison of the debug test with the chosen pilot (`final_debug_vs_pilot_a5e-5.txt`: bitwise
  equal at steps 500, 10 000 and 20 000) and the composition check of the final case.
- **The runs.** All on one A100 with torch `2.15.0+cu132`, from the worktree
  `/pscratch/sd/k/khegazy/kinet_worktrees/forced_drag` with no uncommitted changes, each with
  `io.save_every_n=500 io.record_distributions=false io.record_equilibria=false`:

| Folder | Job | Commit | Case and overrides | Steps | Rollout (bytes) |
|---|---|---|---|---|---|
| `tput_1024` | 62107806 (debug) | `ef76ae40b` | `Re-2700_Ma-1en1_forced_drag_2d`, the plan's settings (Re 2700, drag 2.26e-4, variance 1.5e-10): throughput | 4 000 | 503 721 098 |
| `pilot_1024` | 62108011 (debug) | `ef76ae40b` | the same | 60 000 | 6 145 932 555 |
| `pilot_1024_re2e4` | 62108136 (debug) | `ef76ae40b` | Re 20 000, variance 1.1e-10 | 60 000 | 6 145 932 555 |
| `pilot_a1e-4_re20000` | 62108434 (debug) | `ef76ae40b` | Re 20 000, drag 1e-4, variance 5.1e-11 | 100 000 | 10 176 027 590 |
| `pilot_a1e-4_re40000` | 62108433 (debug) | `ef76ae40b` | Re 40 000, drag 1e-4, variance 5.1e-11 | 100 000 | 10 176 027 590 |
| `pilot_a7.0e-5_re40000` | 62114419 (debug) | `ef76ae40b` | Re 40 000, drag 7e-5, variance 3.6e-11 | 150 000 | 15 213 685 876 |
| `pilot_a5.0e-5_re40000` | 62114415 (debug) | `ef76ae40b` | Re 40 000, drag 5e-5, variance 2.55e-11 (chosen) | 150 000 | 15 213 685 876 |
| `final_debug_20000` | 62116112 (debug) | `55e7edfda` | `Re-40k_Ma-1en1_forced_drag_2d` with `case.discretization.temporal.grid=20000`: the debug test of the final configuration | 20 000 | 2 115 780 864 |
| `final_220000` | 62116382 (regular) | `55e7edfda` | `Re-40k_Ma-1en1_forced_drag_2d` as committed: the dataset, identity key `7a817df3` | 220 000 | 22 266 408 068 |

  The pilots override the forcing law on the command line; their exact overrides are in each
  `command_<job>.txt`. The final run took 727.9 s of stepping, 3.17 ms per step, and 13 min 35 s
  of job time (`final_220000/RUN.txt`).
- **The command that reproduces the dataset**, from `sbatch_final.txt`, run from
  `/pscratch/sd/k/khegazy/kinet_datasets/_work/forced_turbulence` with a fresh data root in place
  of the last positional argument:

  ```bash
  sbatch --account=m4790 --constraint=gpu --qos=regular --nodes=1 --ntasks=1 --cpus-per-task=32 \
      --gpus-per-node=1 --time=01:00:00 --job-name=ft-final \
      --output=/pscratch/sd/k/khegazy/kinet_datasets/_work/forced_turbulence/slurm_%j.out \
      /pscratch/sd/k/khegazy/kinet_datasets/_provenance/forced_turbulence/run_forced_job.sh \
      final_220000 /pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence \
      case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d io.save_every_n=500 \
      io.record_distributions=false io.record_equilibria=false runtime_logging.every_n=5000
  ```

  `run_forced_job.sh` sources `env.sh` and runs `python -m kinet.apps.simulate task=simulate
  <overrides> paths.data_root=<data root> distributed.is_distributed=false
  distributed.is_slurm=true` in `<work>/<run name>`. Both scripts name scratch paths: the
  worktree in `env.sh` and the provenance folder in the `sbatch` line, which a reproduction
  after the purge replaces with a fresh worktree of the rebuilt branch and the copies here.
  Whether a rerun of the final run is bitwise identical has not been checked. The debug test
  reproduced the chosen pilot bitwise at steps 500, 10 000 and 20 000, both on a 40 GB A100;
  the final run ran on an 80 GB A100.
- **After the simulation.** The dataset's file is `python -m fmeval.data.convert_kinet
  <rollout> /global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-40k_Ma-1en1_forced_drag/7a817df3.h5
  --every 8`, run on 2026-11-27 from the repository's `.venv` on a login node (8.8 s): the
  initial condition and steps 4 000, 8 000, ..., 220 000, 56 frames of density, velocity and
  vorticity, 1 879 077 104 bytes. Every kept frame and field was checked equal to its slot of the
  rollout, and the clock to `time/time_convection`. The dataset that reads it is
  `kinet_forced_re40k` (`docs/datasets/logs/forced_turbulence_2d.md`).
- **Left out, and where it remains.** Each run's `simulate.log` and `log_<job>.txt` (kinet's
  log, 8 to 40 kB each) and `slurm_<job>.out` (the raw Slurm output, whose content is in
  `RUN.txt`), and the 18 figures under `checks/` (the spectrum and time series of every check;
  this folder keeps configurations and records, and the dataset page's figures are drawn by
  `python -m fmeval.cards dynamics`). All of these stay in the provenance folder above until
  scratch is purged. Nothing in the copied files is an email address, a token or a credential
  (searched with regular expressions; the one match of an email pattern is `@pytest.mark` in a
  patch). The one path into a home directory is kinet's `.venv` in `env.sh`, the same path this
  README's environment block gives.
- **Raw output.** The dataset's rollout
  `/pscratch/sd/k/khegazy/kinet_datasets/forced_turbulence/homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d/7a817df3/tiers/full/rollout.h5`
  (22.3 GB, every 500th step), the pilots under `.../forced_turbulence/_pilot/` (63.1 GB) and the
  debug test under `.../forced_turbulence/_debug_final/` (2.1 GB). Scratch is purged after about
  eight weeks; with it go every frame not converted (385 of the 441) and every pilot. The worktree
  of the branch is on scratch too; the branch itself is in the kinet checkout on the home file
  system, and the patches are here.

### The rerun on 2048² with the entropic solver (2026-11-28)

The owner asked for the full entropic solver and for a grid fine enough that its artifacts are
negligible (`docs/datasets/logs/forced_turbulence_2d.md`, decision 9). The runs below were made by
the dataset agent from the same worktree, `/pscratch/sd/k/khegazy/kinet_worktrees/forced_drag`, on
`datasets/forced-drag` at `6126d8d4b` (the three commits replayed onto kinet's `main`; pull request
289) with no uncommitted changes, each job header recording the commit, the clean status,
`kinet.__file__` in the worktree and torch `2.15.0+cu132`, CUDA 13.2, h5py 3.16.0, NumPy 2.5.4.
Each ran on one A100 through `run_forced_job.sh` with `env.sh` (both beside this README's
earlier subsection), from the working directory
`/pscratch/sd/k/khegazy/kinet_datasets/_work/forced_turbulence`. Each folder holds `RUN.txt`
(command, `sbatch` line or a pointer to it, `sacct` line, rollout path and size, last-step
check), `config.yaml`, `resolved_config.yaml`, `run_provenance.yaml`, `manifest.yaml`, the command
file and the job header. The collision, equilibrium and grid were set by command-line overrides;
kinet commit `7111dc48f` (local on `datasets/forced-drag`, not pushed by the agent) then made the
case file itself the production run, which composes to its identity key `d1528bc2`.

Overrides common to every run: `case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d
io.record_populations=false io.record_equilibria=false` (on kinet `main`, `io.record_distributions`
is now `io.record_populations`; the first two submissions, jobs 62133964 and 62133966, were
refused for the old name), with `io.save_every_n` and `runtime_logging.every_n` as listed. The
entropic overrides are `collision@case.collision=entropic_bgk
+collision/stabilizer@case.collision.stabilizer=entropic`, plus
`equilibrium_closure/numeric@case.simulate_equilibrium_closure.F=entropic` where the table says
"entropic equilibrium". The 2048² overrides are `case.discretization.spatial.grid=[2048,2048]
case.physics.forcing_term.terms.0.variance=6.375e-12
case.physics.forcing_term.terms.0.correlation_time=20.0
case.physics.forcing_term.terms.1.rate=-2.5e-5` with the step count. The exact `sbatch` lines are
`sbatch_entropic_debug.txt`, `sbatch_entropic_debug_2.txt`, `sbatch_entropic_debug_3.txt`,
`sbatch_entropic_full.txt` and `sbatch_entropic_2048.txt` (the run records name them by their
scratch names, without `entropic_`).

| Folder | Job | Grid, steps | Collision, equilibrium, other overrides | Identity | ms per step |
|---|---|---|---|---|---|
| `entropic_eq_2048_440000` | 62135614 (regular) | 2048², 440 000, saved every 2000 | entropic stabiliser, entropic equilibrium: **the dataset** | `d1528bc2` | 39.8 |
| `entropic_eq_220000` | 62135180 (regular) | 1024², 220 000, every 500 | entropic stabiliser, entropic equilibrium | `300fb09d` | 11.1 |
| `entropic_debug_20000_b` | 62134018 (debug) | 1024², 20 000, every 500 | entropic stabiliser, polynomial equilibrium | `b2df7275` | 18.9 |
| `entropic_eq_debug_20000` | 62134867 (debug) | 1024², 20 000, every 500 | entropic stabiliser, entropic equilibrium | `2452c2d6` | 11.2 |
| `entropic_ctrl_bgk_head_20000_b` | 62134019 (debug) | 1024², 20 000, every 500 | plain BGK, as the archived debug run | `2b880dc4` | 3.3 |
| `entropic_ctrl_bgk_perturbed_20000` | 62135617 (debug) | 1024², 20 000, every 500 | plain BGK, `terms.0.variance=2.5500001e-11` | `c4f4d4bc` | 3.3 |
| `entropic_ctrl_unforced_entropic_4000` | 62134399 (debug) | 1024², 4000, every 500 | entropic stabiliser, polynomial equilibrium, `~case.physics.forcing_term` | `fbcc2e30` | 17.6 |
| `entropic_ctrl_unforced_bgk_4000` | 62134848 (debug) | 1024², 4000, every 500 | plain BGK, `~case.physics.forcing_term` | `87bbc0bd` | 1.45 |
| `entropic_2048_debug_16000` | 62134397 (debug) | 2048², 16 000, every 2000 | entropic stabiliser, polynomial equilibrium | `2c8368d8` | 63.1 |
| `entropic_ctrl_bgk_2048_debug_16000` | 62135097 (debug) | 2048², 16 000, every 2000 | plain BGK | `3fa9e558` | 9.1 |
| `entropic_eq_2048_debug_8000` | 62135224 (debug) | 2048², 8000, every 2000 | entropic stabiliser, entropic equilibrium | `c4d5474b` | 39.8 |

- **After the production run, in its job** (`entropic_2048_job.sh`): the checks that need the
  2048² field (`checks/entropic_eq_2048_440000_fine.txt` by `check_forced.py` on the run's clock,
  `checks/entropic_eq_2048_440000_fine_stats*.txt` by `stats_compare.py`), the run record, kinet's
  coarse graining to 1024² (`python -m kinet.apps.coarse_grain task=coarse_grain
  case=homogeneous_isotropic_turbulence/Re-40k_Ma-1en1_forced_drag_2d task.input_file=<rollout>
  task.output_dir=<dir> task.tier_layout=flat '++task.targets_spatial=[1024,1024]'
  task.temporal_factor=2000 task.time_method=last`; its two files in
  `entropic_eq_2048_440000/coarse_grain/`, its log as `coarse_grain_62135614.txt`), the
  verification of the coarse file (`checks/entropic_eq_2048_440000_coarse_verify.txt`), the check
  of the coarse file (`checks/entropic_eq_2048_440000_coarse1024.txt`, step labels the run's) and
  then the deletion of the 2048² rollout, which the job does only when all of these passed.
- **The stored file**: `onto_coarse_clock.py` (this folder) put the coarse file on the 1024² clock
  and `python -m fmeval.data.convert_kinet <that> /global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-40k_Ma-1en1_forced_drag/d1528bc2_coarse-1024-1024.h5
  --every 4` stored it, run from the repository's `.venv` on a login node on 2026-11-28.
- **Checks and comparisons** (`checks/`): `compare_runs.py` compares a run with a reference frame
  by frame at common steps (velocity difference, decorrelation spectrum, alpha); `stats_compare.py`
  compares runs on statistics over a window of physical time on the 1024² clock (the three-run
  tables `three_way_*.txt`); `grid_keep.py` measures what the 512 and 256 analysis grids keep of
  the stored files (`grid_keep_stored_files.txt`); `evaluate_smoke_rmse_new_file.log` is the smoke
  evaluation of the stored file; `kinet_tests_pytest_2048_case.txt` is kinet's tests on the
  committed case. The job scripts `entropic_full_job.sh` and `entropic_2048_job.sh` name the
  scratch provenance folder they ran from, as `run_forced_job.sh` does.
- **Left out**: each run's kinet log, `simulate.log` and Slurm output (their content is in
  `RUN.txt`) and the check figures, as for the earlier runs. Every rollout above has been deleted
  from scratch (the dataset log, 2026-11-28 entry, lists them with sizes); the stored file and the
  text here are what remain. Nothing copied here is an email address, a token or a credential
  (searched with regular expressions; the matches of an address pattern are Hydra's
  `group@package` overrides).

## The shear layer rebuilt on a fine grid: `shear_layer_fine/` (2026-11-27 to 28)

Kareem's rules of 2026-11-27 (simulate fine enough that artifacts are negligible, at least
512^2 for the Re 5e4 shear layer, the full entropic solver, kinet's coarse graining for the
stored grids, the fine run deleted afterwards) led to a grid-convergence measurement of the
shear layer, a new reference simulated on 2048^2 and coarse-grained to the stored grids, and the
ensemble rerun from it. Why 2048^2, with the numbers, is in
`docs/datasets/logs/reynolds_ladder_2d.md` ("The reference rebuilt on a fine grid"). The dataset
agent ran every job and copied the files here from
`/pscratch/sd/k/khegazy/kinet_datasets/_provenance/shear_fine/`.

**Code, device, environment.** Every run used a detached worktree of kinet `origin/main` at
`e67a1136e8a0312d21070b6ccd48c2de195afa1c` (`/pscratch/sd/k/khegazy/kinet_worktrees/shear_fine`,
removed on 2026-12-01; see the section "Deleted on 2026-12-01" for how to recreate it),
with no uncommitted changes, through kinet's own `.venv` with the worktree first on `PYTHONPATH`
(`env.sh`); torch `2.15.0+cu132`, h5py 3.16.0, NumPy 2.5.4; one NVIDIA A100-SXM4-40GB per job.
The archived runs of this flow used older kinet commits. On `main` the populations switch is
`io.record_populations` (formerly `io.record_distributions`), and the case file is
`simulations/doubly_periodic/shear_layer.yaml`, still selected by `case=doubly_periodic/shear_layer`.
Every run sets `case.lattice.use_static_weights=false`, as the archived reference had it (the
shipped case has `true`), and Re by `case.physics.parameters.reynolds`. The resolved configuration
of every run has `collision.type: entropic_BGK`, `collision.stabilizer.type: entropic` and
`simulate_equilibrium_closure.F.type: entropic`: the stabiliser with kinet's own entropic
equilibrium, the consistent pairing; the relaxation factor it records stays within 2.2e-3 of 2 in
every run read (`checks/stability_range_*.txt`).

**What is here.**

- Scripts: `env.sh`; `run_shear_job.sh`, which runs one kinet app per line of a runs file in one
  Slurm job (simulate, `coarse_grain`, or a shell line for a check); `run_ensemble_job.sh`, which
  runs `ensemble_driver.py` once per line of an argument file; `collect_shear_run.sh`, which wrote
  each `runs/<run>/` record; `compare_shear_grids.py` and `criterion_table.py` (the measurement and
  the grid choice); `check_coarse.py` (a coarse file against its fine rollout, run before each
  deletion); `check_reference.py` (the reference's tiers against each other, the convergence run and
  the dev run); `stability_range.py` (the recorded relaxation factor); `write_well_copy.py` (the Well
  copy); `ensemble_driver.py` and `ensemble_checks.py` (the step-21 driver and checks adapted to a
  fine grid; the originals stay in `shear_layer_ensemble/` as the record of those runs).
- The runs files and argument files each job was given (`runs_*.txt`, `args_*.txt`), and
  `sbatch_lines.txt`, every submission in order, with the one cancelled before it started.
- `runs/<run>/`: kinet's `config.yaml` and `manifest.yaml`, the `resolved_config_*.yaml` and
  `run_provenance_*.yaml` of each Hydra job of the run, and `RUN.txt` (the rollout and its size, the
  last-step check, the commit, the environment, and per Slurm job the `sacct` line, the GPU, the stop
  line and the exact command).
- `ensemble/`: per job, the driver's `summary.json` of each start (every member's seed, amplitude,
  stop reason, last step, wall times, fine and coarse sizes, the checks of its coarse file and the
  range of its relaxation factor), its `composed_config.json`, the job header and the invocations.
- `checks/`: every check's text output.
- Left out: kinet's logs and the raw Slurm output (on scratch until it is purged, under
  `/pscratch/sd/k/khegazy/kinet_datasets/_work/shear_fine/`). Nothing copied here holds an email
  address, a token or a credential (searched with regular expressions); the paths into a home
  directory are kinet's `.venv` and checkout, as in this README's environment block.

**The runs.** All with the environment above, from a working directory
`/pscratch/sd/k/khegazy/kinet_datasets/_work/shear_fine/<run>`, by `run_shear_job.sh` with the
runs file named, or `run_ensemble_job.sh` with the argument file named:

| Run (folder in `runs/`) | Job | Grid, Re, steps, saved every | Runs file | Rollout | After the run |
|---|---|---|---|---|---|
| `conv_N256`, `conv_N512`, `conv_N1024` | 62135914 (debug) | 256^2, 512^2, 1024^2; Re 5e4; 10000, 20000, 40000; 50 steps of the 256^2 clock | `runs_conv.txt` | `shear_fine/conv/.../{bbb3b35e,33f3c6e2,9688aa48}` | compared, then deleted |
| `conv_N2048` | 62136446 (debug) | 2048^2, Re 5e4, 80000, every 400 | `runs_conv2048.txt` | `.../6336a2b6` | compared, checked against the reference, deleted |
| `re1e6_N1024`, `re1e6_N2048` | 62136447 and 62137318 (debug; the second resumed the 2048^2 run at step 71214) | 1024^2 and 2048^2, Re 1e6, 40000 and 80000, every 50 steps of the 256^2 clock | `runs_conv_re1e6.txt`, `runs_conv_re1e6_resume.txt` | `shear_fine/conv_re1e6/.../{13ba1a02,bc14162b}` | compared, deleted |
| `dev_N2048` | 62137233 (debug) | 2048^2, Re 5e4, 800, every 8 | `runs_ref_test.txt` | `shear_fine/dev/.../7e761ca2` | coarse-grained to 256^2, converted to `kinet_re5e4_dev`'s file, deleted |
| (`test_N2048_8000`) | 62137233 (debug) | 2048^2, Re 5e4, 8000, every 8: a timing test | `runs_ref_test.txt` | `shear_fine/test/.../c450d92d` | ended by the job's time limit during the coarse graining; deleted, not archived |
| `ref_N2048` | 62138338 (regular) | 2048^2, Re 5e4, 80000, every 8 | `runs_ref.txt` | `shear_fine/ref/.../3534c871` | coarse-grained to 512^2 and 256^2 in the same job, checked, converted, deleted |

The coarse-graining command, run in the same job as the simulation (`runs_ref.txt`):
`python -m kinet.apps.coarse_grain task=coarse_grain <the simulate overrides>
'++task.targets_spatial=[512,512]' ++task.temporal_factor=8 '++task.chunks={T:8}'
'++task.ignore_datasets=[stability_scale,momentum_time_scale,pressure]' ++task.scheduler=threads
++io.compression=null`, then the same with `'++task.targets_spatial=[256,256]'
++task.temporal_factor=1 ++task.source_tier=512`. Each tier was checked by `check_coarse.py`
in the same job and by `check_reference.py` afterwards, then converted on a login node from the
repository's `.venv`:

| Converted with `python -m fmeval.data.convert_kinet`, under `/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1/` | From | Bytes | Read by |
|---|---|---|---|
| `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048.h5` | `ref_N2048`, 256^2 tier | 20 976 046 824 | `kinet_re5e4` |
| `D2Q9_shape-512-512_T-10000_H-3534c871_cg-2048.h5` | `ref_N2048`, 512^2 tier | 83 896 898 280 | `kinet_re5e4_512` |
| `D2Q9_shape-256-256_T-100_H-7e761ca2_cg-2048.h5` | `dev_N2048`, 256^2 tier | 211 866 600 | `kinet_re5e4_dev` |
| `D2Q9_shape-256-256_T-10000_H-3534c871_cg-2048_well-format.h5` (by `write_well_copy.py`) | the first file above | 10 486 912 744 | `well_re5e4` |

`checks/check_converted.txt` records the read-back of each, `checks/check_reference.txt` the
agreement of the tiers with the convergence run and the dev run, and the deletions are listed in
`deletions.txt`.

**The ensemble.** Three regular-queue jobs ran `ensemble_driver.py` from
`/pscratch/sd/k/khegazy/kinet_datasets/_work/shear_fine/ensemble/job_<id>`, one start each, with
the argument files `args_start02000.txt` (17 members, member 0's seed at amplitude 1e-2, then the
100-step du = 0 control), `args_start05000.txt` and `args_start08000.txt` (17 members): jobs
62140509, 62140510 and 62140511, 3 h 53 min, 3 h 47 min and 3 h 36 min. Each member's fine
rollout went to `/pscratch/sd/k/khegazy/kinet_datasets/shear_fine/ensemble/start_<step>/<member>/rollout.h5`
(118 GB), was coarse-grained beside it to `rollout_coarse-256-256.h5` by kinet's
`coarse_grain_data` (temporal factor 80, one window per chunk), checked, and deleted by the
driver; the start states were kept in `ensemble/_start_states/` until the ensemble was checked,
then deleted. Two debug tests of the driver against the dev run failed and were fixed before the
regular jobs (62138849: the velocity was read in the wrong layout; 62139313: kinet's
`compute_equilibrium_distributions` is `compute_equilibrium_populations` on `main`); their
excerpts are in `ensemble/test_job_*`. `ensemble/job_<id>/` holds each job's header, invocations,
commands, `sacct` line, the driver's `summary.json` and the composed configuration; the checks are
`checks/validation.txt` and `checks/ensemble_results.txt` (and their JSON), written by
`ensemble_checks.py validate` and `ensemble`, and `checks/config_vs_dc804f.txt`, the composed
configuration against the archived reference's. The members were converted on a login node by
`fmeval.data.convert_kinet.convert_kinet_grouped(<coarse file>, <destination>)` to
`/global/cfs/cdirs/m4790/Data/kinet/doubly_periodic/weakly_compressible_isoT_fluids/sys_Re-5e4_Ma-1en1_ensemble_cg-2048/start_<step>/member_<i>_amp1e-03.h5`
(51 files of 1 050 820 784 bytes), read by `kinet_shear_layer_ensemble`, and checked by
`check_converted.py` (`checks/check_converted_ensemble.txt`). The amplitude-check run and the
control stay on scratch only, coarse-grained.

## OpenFOAM reruns of isotropic realisations: `openfoam_isotropic/` (2026-11-28 to 30)

Build-order step 25: an independent solver, OpenFOAM v2406 (`pisoFoam`, laminar, incompressible,
`cyclic` patches), run on $512^2$ from the same $512^2$ step-0 velocity as the kinet reruns of the
Re 2.5e4 realisations, and scored against them as the kind `openfoam.h5` of
`kinet_hit_re25k_candidates` (2026-11-30). The grid and time-step study showed that the OpenFOAM
solution does not meet the convergence criterion the isotropic reference passed at any cost within
the step's budget; Kareem chose to use the $512^2$ runs as they are (2026-11-29), and the candidate
is labelled with its own error. The measurement, the options and the decision are in
`docs/datasets/logs/decaying_isotropic_2d.md`, sections 9 and 11. These are not kinet runs: they are
kept here because they rerun kinet realisations, are written in kinet's rollout layout and are
reduced by kinet's coarse graining.

- **Code.** OpenFOAM through the Shifter image `docker:opencfd/openfoam-default:2406` (image id in
  `foam_case.py`; there is no OpenFOAM module), MPI by the image's own Open MPI 4.1.6 on one GPU node's
  64 CPU cores (the GPU unused), with hwloc's GL and GPU plugins off, without which `mpirun` hangs at
  start-up inside the image (`env.sh`). Python steps in kinet's `.venv` with kinet `e67a1136e` from the
  worktree `/pscratch/sd/k/khegazy/kinet_worktrees/hit_fine` (`env.sh`; the worktree was removed on
  2026-12-01, see the section "Deleted on 2026-12-01"), because the scripts borrow
  `fourier_interpolate` and `block_average` from `isotropic_candidates/candidates_driver.py`.
- **What is here.** `case_template/` (the OpenFOAM dictionaries, placeholders filled per case);
  `foam_case.py` (case setup on any mesh in the units of the stored $256^2$ grid, the initial velocity,
  the correction of the decomposed processor patches, and the writer of a kinet grouped rollout);
  `run_case.sh` (one case: setup, mesh, decomposition, solver, reconstruction, rollout; resumes from
  the last written time, optionally in chunks); `run_job.sh` (the Slurm script of every run; its
  `CONVERT=1` branch was not used); `stage_candidates.sh` (the Slurm script that made the candidate
  files: kinet's coarse graining with `temporal_factor=1`, `convert_kinet --every 5`, the round-trip
  check); `timing_job.sh` (the throughput job); the checks `roundtrip_check.py`, `reader_check.py`,
  `candidate_files_check.py`, `energy_budget.py` and `pair_distances.py`; `checks/` (their outputs,
  with `parallel_start.txt` and `timing.txt`, and `candidate_files_sim1024.json`, which the data test
  of the candidates reads); the configuration of every run is its `runs/<kind>/<key>/case_parameters.json`
  with `case_template/`, and its command its line in `submitted.txt`; `submitted.txt` (every `sbatch` and `scancel`, in
  order); `jobs/job_<id>/` (each job's Slurm output as `slurm-<id>.txt` and its per-case logs; for the five staging jobs also
  the conversion and round-trip logs and the `resolved_config.yaml` and `run_provenance.yaml` of
  their `coarse_grain` run); `runs/<kind>/<key>/` (each
  case's `case_parameters.json`, `wall_time.txt`, `log.checkMesh` and the last lines of its solver log)
  and `runs/summary_<kind>.json`; `deleted.txt`; `STATUS.txt` (the state at each hand-back). Text
  files only, screened for email addresses and credentials (none). Left out: the solver logs (tens of
  MB each) and the checks' other `.json` outputs (every number is in the `.txt`). The two isotropic check
  scripts were extended in place in `isotropic_candidates/`, not copied: `convergence_checks.py` takes
  the kinds to compare and a reference folder as optional arguments and records each run's spectrum
  up to its own grid's corner, and `candidates_checks.render` takes the kinds to show; called as
  before, both do what they did.
- **The runs** (Re 2.5e4; `c95586` unless named; units of the $256^2$ grid, frame $F$ at step $10F$):
  $512^2$ at $\Delta t = 0.625$ to step 10 000 for the five evaluated realisations (`c95586`, `49a8ad`,
  `2bf18d`, `0789a4`, `e72a16`); $256^2$ at $\Delta t$ 1.25 (also `49a8ad`), 0.625 and 0.3125; $512^2$
  at 0.3125 to step 5500; $1024^2$ at 0.3125 to step 1500, in debug-job chunks; `pimpleFoam` with three
  outer correctors on $256^2$ at the three steps to 1500. 23 jobs ran (debug queue; the regular queue
  started none of six submissions in about four hours), 6.4 GPU-node hours.
- **The kinet layout** was checked on a 16-step $512^2$ test: `foam_case.py rollout`,
  `python -m kinet.apps.coarse_grain ... ++task.temporal_factor=1` (any factor above 1 renumbers
  `time_index` by frame and breaks the clock the candidate shares with its realisation) and
  `python -m fmeval.data.convert_kinet` gave a file whose velocity equals the $2 \times 2$ block mean
  of OpenFOAM's bitwise, whose recomputed vorticity matches the spectral curl to 5e-15, on the
  realisation's clock to the bit, readable by `KinetRawTrajectory`, 1.54 from its own x-y transpose,
  and 0 from the realisation at step 0.
- **The candidate files** (2026-11-28 to 30): five debug jobs of `stage_candidates.sh` (62191072,
  62191077, 62191078, 62191227, 62191228; 0.49 node-hours), then copied to
  `sys_Re-25k_Ma-1en1_sim1024_candidates/<key>/openfoam.h5` on CFS (five files of 44 069 384 bytes,
  compared byte for byte) and checked against the $1024^2$-based `reference.h5` (`reader_check.py`,
  `candidate_files_check.py`; outputs `checks/cfs_reader_check.txt`, `candidate_files_sim1024.txt`).
- **Deleted** (`deleted.txt`): every OpenFOAM case, rollout and coarse-grained tier on scratch, with the
  test cases (196.5 GB in all), each after the numbers it fed were saved here and, for the rollouts, after the files on CFS
  were checked. `energy_budget.py` reads the rollouts and the $512^2$ realisations, so it no longer
  reruns as archived; its output, `checks/energy_budget.txt`, stands. Every run is regenerated from
  this folder's scripts, its `case_parameters.json` and its job's line in `submitted.txt`; the working
  copies under `/pscratch/sd/k/khegazy/kinet_datasets/_provenance/openfoam_isotropic/` are purged with
  scratch.

## The supersonic cylinder's bow shock: `supersonic_cylinder_shock/` (2026-11-30)

Exploratory debug-queue runs that find why the bow shock of `kinet_supersonic_cylinder` is too thick
for the shock detector and what thins it. No dataset reads them yet. The findings are in
`docs/datasets/logs/supersonic_cylinder.md`, entry of 2026-11-30 ("why the bow shock is too thick").

- **Code and environment.** kinet `origin/main` at `e67a1136e`, in a worktree of my own,
  `/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_shock`, on branch `cylinder_shock`. The batch-4
  runs used its commit `335bda516`, which adds the case `flow_around_objects/cylinder_from_frame`
  (`_scripts/kinet_cylinder_from_frame.patch`); the tree had no other change. kinet's `.venv`
  unchanged, with the worktree put first by `PYTHONPATH` (`_scripts/env.sh`). One A100-SXM4-40GB per
  run, torch `2.15.0+cu132`.
- **Jobs.** `_scripts/run_lanes.sh` runs up to four runs at once on one GPU node, one GPU each, from
  a runs file (`_scripts/runs_batch1.txt` to `runs_batch4.txt`), with each run's command written to
  its folder's `command.txt`:
  `sbatch --account=m4790 --constraint=gpu --qos=debug --nodes=1 --ntasks=1 --cpus-per-task=128
  --gpus-per-node=4 --time=00:30:00 run_lanes.sh runs_batch<N>.txt`. The jobs were 62312926 (cancelled
  after 1 min 55 s, a wrong IO key), 62313120 (batch 1), 62314809 (batch 2), 62315877 (cancelled
  after 3 min 53 s; it shared a compile cache on Lustre with 62314809 and both stalled on its locks,
  so later jobs give each run a node-local cache), 62316206 (batch 3) and 62317018 (batch 4).
- **Each run's folder** holds `command.txt`, `config.yaml`, `resolved_config.yaml`,
  `run_provenance.yaml` and `RUN.txt` (its job line, how it ended, its last step rate). The
  `ff_*` runs start from a stored frame: `ff_n1000_*` and `ff_n1500_*` from step 2000 of
  `n500_re300_bgk`, `ff_n2000_*` from step 4000 of `n1000_re300_bgk`. Both source rollouts are kept
  under `/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/runs/`. `ff_n1000_re600_bgk/` also
  holds the `coarse_grain` command run on its rollout (login node, CPU).
- **Checks.** `_scripts/bow_shock_check.py` (detector ratios, normal Mach number, stand-off, nose
  pressure, width, overshoot and ripple on the stored grid), `_scripts/summarize.py` (the table in
  `checks/summary_table.md`), `_scripts/ns_shock_thickness.py` (Navier–Stokes shock thickness),
  `_scripts/dmr_detector.py` and `_scripts/dmr_jumps.py` (the double Mach reflection), with outputs
  under `checks/`.
- **Raw output deleted** on 2026-11-30, about 21 GB, every rollout except the two sources above;
  the sizes are listed in the log entry. The runs files regenerate them.

### The production run of `kinet_supersonic_cylinder`: `prod_n2000_re1200_bgk/` (2026-12-01)

The run `kinet_supersonic_cylinder` reads since 2026-12-01 (Kareem's decision of that day). It
uses the case of the exploration above, committed to NeurDE.

- **Code and environment.** NeurDE (kinet) in a fresh clone,
  `/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_from_frame`, branch `datasets/cylinder-from-frame`,
  commit `a3b672ba81911700f7b37c390cbc1e1cd66e392c` on `origin/main` `e67a1136e`, with no
  uncommitted changes (the `kinet ... dirty=0` line `_scripts/run_lanes.sh` prints into each job's
  Slurm output; `run_provenance.yaml` records no commit). The commit adds the case
  `flow_around_objects/cylinder_from_frame` and its test; it is the reviewed form of
  `_scripts/kinet_cylinder_from_frame.patch`. The Python environment is the `.venv` of
  `/global/u2/k/khegazy/projects/pde/kinet_clean_attempt`, used read only, because the `.venv` the
  exploration used no longer exists; it has the same torch (`2.15.0+cu132`), triton (3.9.0) and h5py
  (3.16.0). `_scripts/env.sh` now states this environment. One A100-SXM4-40GB.
- **Commands.** From `/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock/_work`, with `env.sh`
  there a copy of `_scripts/env.sh`:
  `sbatch --account=m4790 --constraint=gpu --qos=debug --nodes=1 --ntasks=1 --cpus-per-task=128
  --gpus-per-node=4 --time=00:30:00 run_lanes.sh runs_production.txt`. `_scripts/runs_production.txt`
  holds two lines run in order on one GPU: the `simulate` run (8000 steps saved every 40th, started
  from step 4000 of `n1000_re300_bgk`, identity key `eb9af790`) and its `coarse_grain` (blocks of
  4 × 4 to 500 × 300, `task.temporal_factor=40`, `time_method` the default `last`, on the CPU).
  Then, with this repository's `.venv`:
  `python -m fmeval.data.convert_kinet <data root>/flow_around_objects/cylinder_from_frame/eb9af790/tiers/500-300/rollout.h5
  /global/cfs/cdirs/m4790/Data/kinet/flow_around_objects/compressible_fluids/Pr-71en2_vuy-1.4_Re-12e2/D2Q9_shape-2000-1200_T-8000_H-eb9af790_cg-500-300.h5`.
- **Jobs.** 62346952, a 300-step start of the same configuration (`_scripts/runs_production_debug.txt`,
  record in `prod_debug_n2000_re1200_bgk/`), 4 min 57 s; 62347215, the same job as 62348087 on
  the regular queue, cancelled while pending; 62348087, the production job, 13 min 0 s.
- **Records.** `prod_n2000_re1200_bgk/` holds the `simulate` run's `command.txt`, `config.yaml`,
  `resolved_config.yaml`, `run_provenance.yaml` and `RUN.txt`, and the `coarse_grain` step's own
  four files in `prod_n2000_re1200_bgk/coarse_grain/`.
- **Checks.** `_scripts/bow_shock_check.py`, `_scripts/production_checks.py` (stability of the fine
  rollout, the window's drift, the reproduction of the exploration's run) and
  `_scripts/cylinder_refinement_check.py` (a copy of the 2026-11-27 script under
  `/pscratch/sd/k/khegazy/kinet_datasets/supersonic_cylinder_fine/_work/`: the density jump, and the
  difference from the earlier file in the window), with outputs `checks/prod_*`. The rows
  `prod_n2000_re1200_bgk` of `checks/summary_table.md` are frames of the converted file, one per
  40 fine steps, so frame 100 is the exploration's stored step 1000 (fine step 4000).
- **Raw output deleted** on 2026-12-01 once the converted file was checked: the fine rollout
  (50 305 349 901 bytes, with its `.vtkhdf` a hard link to it), its coarse-grained rollout
  (3 130 325 756 bytes) and the 300-step start's rollout (1 132 955 629 bytes, a hard link alike).
  The source `n1000_re300_bgk` is kept.

## Deleted on 2026-12-01

Kareem, 2026-12-01: "removed old stuff if it is not being used and if it will not be used in the
future". An audit listed the project's own files that nothing reads and nothing will, and the
coordinating session deleted them on 2026-12-01. Each page's log, entry of that date, lists the
deleted data files with their sizes: `kinet_sod_gamma2`'s two `_flat.h5` files
(`sod_shock_tube.md`), the 500 × 300 Re 300 cylinder file `33f78849` (`supersonic_cylinder.md`),
the 512² files, 512² step-0 fields and converted archive copies of the 13 isotropic realisations
that were not rebuilt (`decaying_isotropic_2d.md`), and the public copy of the old development file
`04a8a1` (`reynolds_ladder_2d.md`). From scratch, every size in bytes (a folder's size counts a
hard-linked `rollout.h5` and `rollout.vtkhdf` pair twice):

| Deleted, under `/pscratch/sd/k/khegazy/` | Bytes | What it was | Record kept here |
|---|---|---|---|
| `kinet_datasets/shear_layer_ensemble` | 199 700 487 143 | the first shear-layer ensemble's rollouts, with its amplitude check and validation runs | `shear_layer_ensemble/` |
| `kinet_datasets/shear_layer_re5e4` | 3 685 505 641 | the timing run of build-order step 15 | `kinet_re5e4_timing/` |
| `kinet_datasets/supersonic_cylinder` | 9 457 607 220 | the 2026-11-27 cylinder reruns' rollouts (`33f78849`, `0c3cc349`) | `supersonic_cylinder_rerun/` |
| `kinet_datasets/supersonic_cylinder_test` | 1 344 454 705 | the two 200-step tests of the lattice shift | `supersonic_cylinder_rerun/` |
| `kinet_datasets/cylinder_shock/_work/cftest` | 691 372 783 | a test rollout of the bow-shock exploration | none needed |
| `kinet_datasets/shocks_2d/_throughput` | 399 892 444 | the throughput runs `tput_*` | `shocks_2d/tput_*/` |
| `kinet_datasets/_cache` | 3 200 885 712 | compile caches, which a run rebuilds | none needed |
| `kinet_datasets/cylinder_shock/_cache` | 486 224 088 | the exploration's compile cache | none needed |
| `kinet_worktrees/hit_fine` | 28 001 232 | NeurDE worktree of `isotropic_fine/`, `isotropic_1024/`, `openfoam_isotropic/` | `env.sh` there |
| `kinet_worktrees/shear_fine` | 28 001 234 | NeurDE worktree of `shear_layer_fine/` | `env.sh` there |
| `kinet_worktrees/dmr_fine` | 28 001 232 | NeurDE worktree of the double Mach reflection reruns | `shocks_2d/_scripts/env_dmr_fine.sh` |
| `kinet_worktrees/cylinder_fine` | 28 001 237 | NeurDE worktree of the 1000 × 600 cylinder runs of 2026-11-27 | none here (scripts under `kinet_datasets/supersonic_cylinder_fine/_work/`) |

The four worktrees were detached checkouts of NeurDE commit `e67a1136e`, which is on NeurDE's
`main`, so `git worktree add <path> e67a1136e` in a NeurDE checkout recreates each one at its old
path. The archived `env.sh` files, `RUN.txt` files and scripts still name the old paths and the old
cache folders; they are kept unchanged as the record of how the runs were made, and a rerun first
recreates the worktree (the caches are rebuilt on use).

## Other kinet data on CFS that no dataset here reads

Not copied, because no configuration of this repository reads them; listed so that nothing
is silently left out. Under `/global/cfs/cdirs/m4790/Data/kinet/`: `mhd/` (three runs with
`configs/db2e9d.yaml`, `1890d4.yaml`, `d27554.yaml`),
`flow_around_objects/weakly_compressible_isoT_fluids/Re-375e2_Ma-173en3/` (`configs/f08a8e.yaml`),
`taylor_green_vortex/Re-50k_Ma-1en1/8c1573/`, `doubly_periodic/Re-50k_Ma-1en1_l-80_eps-5en2_r0-1/79855c/`,
`doubly_periodic/old/` (which `issues/011-cross-dataset-comparison.md` names as the home of the
unreadable ladder members), and `regression/` (kinet's regression baselines). The archive
folders `visualization/` and `256_simulation/` under `hit_scaling/` were not examined.

## Confidence

- **Sure (checked on 2026-11-27):** that every copy is byte-identical to its source; which
  files `yaml.safe_load` reads; that the current kinet's case model refuses the old case keys;
  that every command marked *composes* passes kinet's check app; that the branch export
  reproduces all 45 archived resolved configurations apart from paths; that the isotropic
  configurations differ only in the seed (and the step count of the long runs); the recorded
  commit, job ids and devices; the measured Sod initial states and the frame comparisons quoted.
- **Read, not tested:** that the branch's changes after `6ccfafc73` do not touch the
  simulation (from the list of files changed); that the velocity synthesis is unchanged
  (compared as source text).
- **Not known:** the kinet commit and device of every shear-layer, Sod and cylinder run; the
  torch version of any run; who made the forecast files and how; whether a GPU rerun of an
  isotropic seed is bitwise identical.
- **My reasoning, labelled where it appears:** that the shear-layer reruns would be
  statistically equivalent; that the forecast files come from a trained model.
