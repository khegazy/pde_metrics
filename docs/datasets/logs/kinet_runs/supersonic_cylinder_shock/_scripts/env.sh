# Environment for the cylinder bow-shock exploration (NeurDE/kinet origin/main e67a1136e, my worktree,
# branch cylinder_shock). kinet's own .venv unchanged; PYTHONPATH puts the worktree ahead of the
# .venv's editable finder, which points at the main checkout. Nothing is written to $HOME or a kinet tree.
source /global/u2/k/khegazy/projects/pde/kinet/.venv/bin/activate
export KINET_WORKTREE=/pscratch/sd/k/khegazy/kinet_worktrees/cylinder_shock
export KINET_PROJECT=$KINET_WORKTREE
export PYTHONPATH=$KINET_WORKTREE
export PYTHONDONTWRITEBYTECODE=1
export W=/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock
export TORCHINDUCTOR_CACHE_DIR=$W/_cache/inductor
export TRITON_CACHE_DIR=$W/_cache/triton
export XDG_CACHE_HOME=$W/_cache/xdg MPLCONFIGDIR=$W/_cache/mpl
export WANDB_MODE=disabled WANDB_DIR=$W/_cache/wandb MLFLOW_TRACKING_URI=file://$W/_cache/mlruns
