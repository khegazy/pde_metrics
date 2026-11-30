#!/bin/bash
# Copy each named run's configuration files into the worktree's run record (prototype).
# Usage: gather_records.sh RUN_NAME...
set -u
W=/pscratch/sd/k/khegazy/kinet_datasets/cylinder_shock
D=/pscratch/sd/k/khegazy/fm_worktrees/cylinder_shock/docs/datasets/logs/kinet_runs/supersonic_cylinder_shock
for name in "$@"; do
    out=$D/$name; mkdir -p $out
    cp $W/_work/$name/command.txt $out/
    job=$(ls -d $W/_work/$name/outputs/flow_around_objects/cylinder*/*/job_* 2>/dev/null | tail -1)
    [ -n "$job" ] && cp $job/resolved_config.yaml $job/run_provenance.yaml $out/ 2>/dev/null
    cfg=$(ls $W/runs/$name/flow_around_objects/cylinder*/*/config.yaml 2>/dev/null | head -1)
    [ -n "$cfg" ] && cp $cfg $out/config.yaml
    grep -h "^$name " $W/_work/job_*_runs.txt | sed "s/^/job_$(grep -l "^$name " $W/_work/job_*_runs.txt | head -1 | sed 's/.*job_\([0-9]*\)_runs.txt/\1/') /" > $out/RUN.txt
    grep -E "rollout aborted|Rollout finished" $W/_work/$name/log.txt >> $out/RUN.txt
    grep -E "ms/step" $W/_work/$name/log.txt | tail -1 >> $out/RUN.txt
    ls $out | tr '\n' ' '; echo " <- $name"
done
