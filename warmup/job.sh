#!/bin/bash 

$SBATCH --partition=short
$SBATCH --mem=1G
$SBATCH --cpus-per-task=1

bash hello.sh hi
