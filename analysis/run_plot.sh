#!/usr/bin/env bash
#SBATCH --job-name=plot
#SBATCH --cpus-per-task=1
#SBATCH --time=00:02:00
#SBATCH --output=plot-%j.log

#create the plot
python plot_dependency.py BRCA
