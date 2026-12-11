#!/bin/bash

starter_id=$(sbatch --parsable submit_starter.slurm) || exit 1

echo "Starter job with ID: $starter_id"

plot_id=$(sbatch --parsable --dependency="afterok:$starter_id" submit_plotter.slurm) || exit 1

echo "Plot job with ID: $plot_id"
