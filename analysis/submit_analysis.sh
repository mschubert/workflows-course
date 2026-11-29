#!/usr/bin/env bash
set -e

cd ~/workflows-course/analysis

#submit the comparison job and save the job ID
JOB_ID=$(sbatch --parsable run_comparison.sh)

echo "Comparison job: $JOB_ID"

#submit the plotting job with a dependency on the comparison job
PLOT_ID=$(sbatch --parsable --dependency=afterok:$JOB_ID run_plot.sh)

echo "Plot job: $PLOT_ID"
