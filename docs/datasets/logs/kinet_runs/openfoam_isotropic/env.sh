# Environment of the OpenFOAM isotropic runs' Python steps (case setup, rollout, kinet's coarse
# graining, checks): kinet's own .venv unchanged, the code taken from the detached worktree of kinet
# origin/main e67a1136e (PYTHONPATH ahead of the .venv's editable finder). Nothing is written to $HOME
# or a kinet tree. fmeval's converter runs in the metrics repository's .venv (FM_PY).
source /global/u2/k/khegazy/projects/pde/kinet/.venv/bin/activate
export KINET_WORKTREE=/pscratch/sd/k/khegazy/kinet_worktrees/hit_fine
export KINET_PROJECT=$KINET_WORKTREE
export PYTHONPATH=$KINET_WORKTREE
export PYTHONDONTWRITEBYTECODE=1
export W=/pscratch/sd/k/khegazy/kinet_datasets
export XDG_CACHE_HOME=$W/_cache/xdg MPLCONFIGDIR=$W/_cache/mpl
export WANDB_MODE=disabled WANDB_DIR=$W/_cache/wandb MLFLOW_TRACKING_URI=file://$W/_cache/mlruns
export FM_PY=/global/u2/k/khegazy/projects/metrics/fluid_metrics/.venv/bin/python
export OF_IMAGE=docker:opencfd/openfoam-default:2406
# OpenFOAM's environment inside the image, and its Open MPI 4.1.6 on one node: hwloc's GL and GPU
# plugins hang probing the host from inside the container, so they are switched off, and the ranks
# talk through shared memory only (one node; no network transport).
export OF_ENV="source /usr/lib/openfoam/openfoam2406/etc/bashrc; export HWLOC_COMPONENTS=-gl,-opencl,-cuda,-nvml,-rsmi,-levelzero OMPI_MCA_btl=self,vader OMPI_MCA_pml=ob1 OMPI_MCA_mtl=^ofi OMPI_MCA_oob_tcp_if_include=lo"
