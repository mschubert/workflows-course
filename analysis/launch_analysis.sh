#!/usr/bin/env bash
# Submit the comparison and, dependent on its success, the plot.
set -euo pipefail

cohort="${1:?usage: launch_analysis.sh COHORT GENE [GENE ...]}"
shift
workers="${WORKERS:-1}"

comparison=$(sbatch --parsable --partition=standard \
    --job-name="compare-${cohort}" \
    --cpus-per-task="${workers}" --mem=1G --time=00:10:00 \
    --output="compare-%j.log" \
    --wrap="conda run -n workflows ./compare_dependency.py ${cohort} $* --workers ${workers}")

plot=$(sbatch --parsable --partition=standard \
    --job-name="plot-${cohort}" \
    --cpus-per-task=1 --mem=1G --time=00:05:00 \
    --output="plot-%j.log" \
    --dependency="afterok:${comparison}" \
    --wrap="conda run -n workflows ./plot_dependency.py ${cohort}")

echo "comparison job ${comparison} submitted, plot job ${plot} waits for it"
