#!/bin/bash
#SBATCH --account=m4790
#SBATCH --constraint=gpu
#SBATCH --qos=debug
#SBATCH --nodes=1
#SBATCH --gpus-per-node=1
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=2
#SBATCH --time=00:30:00
#SBATCH --job-name=of_timing
#SBATCH --output=/pscratch/sd/k/khegazy/kinet_datasets/openfoam_isotropic/logs/slurm-%j.out
# The throughput of the case on 512^2 and 1024^2 cells at several rank counts, each a short run from
# realisation c95586's step-0 field (OpenFOAM is CPU-only; the GPU is not used). Cases: name cells
# deltaT end np [setup options]. The per-step cost is read from the ExecutionTime lines of each log afterwards.
set -uo pipefail
HERE=/pscratch/sd/k/khegazy/kinet_datasets/_provenance/openfoam_isotropic/kinet_runs/openfoam_isotropic
T=/pscratch/sd/k/khegazy/kinet_datasets/openfoam_isotropic/timing
S0=/global/cfs/cdirs/m4790/Data/kinet/homogeneous_isotropic_turbulence/weakly_compressible_isoT_fluids/sys_Re-25k_Ma-1en1_sim512_step0/c95586.h5
mkdir -p $T
echo "job $SLURM_JOB_ID on $(hostname) $(date -Is); nproc $(nproc)"
while read -r name cells dt end np opts; do
    s=$(date +%s)
    timeout 420 bash $HERE/run_case.sh $S0 $T/$name - $name 25000 $cells $dt 5 $end $np $opts < /dev/null > $T/$name.txt 2>&1
    echo "$name cells $cells deltaT $dt end $end np $np rc=$? wall_s=$(( $(date +%s) - s ))"
done <<'EOF'
r01_np64_512 512 0.625 50 64
r0_np64_512 512 0.625 50 64 --p-reltol 0
r0_np16_512 512 0.625 50 16 --p-reltol 0
r01_np64_1024 1024 0.3125 10 64
r0_np64_1024 1024 0.3125 10 64 --p-reltol 0
EOF
echo "done $(date -Is)"
