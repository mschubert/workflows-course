#!/bin/bash
#SBATCH --job-name=starter
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --output=starter_%j.log

python3 compare_dependency_exercise4.py --num-workers=1 BRCA KRAS PIK3CA
