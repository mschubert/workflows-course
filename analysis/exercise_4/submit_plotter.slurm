#!/bin/bash
#SBATCH --job-name=plot
#SBATCH --ntasks=1
#SBATCH --output=plot_%j.log

python3 plot_dependency.py BRCA
