# Environment for the cylinder bow-shock runs (NeurDE, whose repository and package keep the name kinet).
# The production run of 2026-12-01: a fresh clone of khegazy/kinet,
# /pscratch/sd/k/khegazy/kinet_worktrees/cylinder_from_frame, branch datasets/cylinder-from-frame (the case
# cylinder_from_frame committed on origin/main e67a1136e), with the .venv of
# /global/u2/k/khegazy/projects/pde/kinet_clean_attempt used read only (torch 2.15.0+cu132, triton 3.9.0,
# h5py 3.16.0, the versions the exploration recorded), because the .venv of
# /global/u2/k/khegazy/projects/pde/kinet that the exploration used no longer exists. The exploration of
# 2026-11-30 used the worktree /pscratch/sd/k/khegazy/kinet_worktrees/cylinder_shock (commit 335bda516) and
# that .venv. PYTHONPATH puts the clone ahead of the .venv's editable finder, which points at another
# checkout. Nothing is written to $HOME or a kinet tree.
source /global/u2/k/khegazy/projects/pde/kinet_clean_attempt/.venv/bin/activate
export KINET_WORKTREE=/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_from_frame
export KINET_PROJECT=$KINET_WORKTREE
export PYTHONPATH=$KINET_WORKTREE
export PYTHONDONTWRITEBYTECODE=1
export W=/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock
export TORCHINDUCTOR_CACHE_DIR=$W/_cache/inductor
export TRITON_CACHE_DIR=$W/_cache/triton
export XDG_CACHE_HOME=$W/_cache/xdg MPLCONFIGDIR=$W/_cache/mpl
export WANDB_MODE=disabled WANDB_DIR=$W/_cache/wandb MLFLOW_TRACKING_URI=file://$W/_cache/mlruns
