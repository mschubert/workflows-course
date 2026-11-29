#!/usr/bin/env bash
#SBATCH --job-name=comparison
#SBATCH --cpus-per-task=1
#SBATCH --time=00:02:00
#SBATCH --output=compare-%j.log

#run the comparison
python compare_dependency.py --workers=1 BRCA KRAS PIK3CA
