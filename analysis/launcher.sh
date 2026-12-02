#!/usr/bin/env bash
set -euo pipefail

# Submit comparison job
job_id=$(sbatch --parsable \
    --job-name=compare_dependency \
    --cpus-per-task=1 \
    --output=compare_dependency-%j.log \
    --wrap="Rscript compare_dependency-starter.r")

job_id=${job_id%%;*}

echo "Comparison job ID: $job_id"

# Submit dependent plotting job
plot_id=$(sbatch --parsable \
    --job-name=plot_dependency \
    --cpus-per-task=1 \
    --output=plot_dependency-%j.log \
    --dependency=afterok:$job_id \
    --wrap="Rscript plot_dependency.r BRCA")

plot_id=${plot_id%%;*}

echo "Plot job ID: $plot_id"
echo "Check jobs: sacct -j $job_id,$plot_id"
