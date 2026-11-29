# Additional notes on the exercises

## Conda environment
I initially tried to work with the default Conda environment provided in the course (Python 3.15.2).
 However, when trying to run the comparison script, I got the following error:
ModuleNotFoundError: No module named 'pymc'

I then tried to clone the default environment but ran into dependency conflicts (apparently PyMC does not support Python 3.15.2 yet?).
 That is why I  decided to create my own Conda environment (depmap) with Python 3.12,
and installed the packages I needed for the exercises there.

## Structure of my files

I worked with separate Python scripts initially for each step of the exercise, as it was easier for me to understand the individual changes and go back to previous versions :)
I kept these scripts in `exercise1_steps/` for my own learning purposes. The final versions are in `compare_dependency.py` and `plot_dependency.py`, as requested in the exercise.
I also created an `exercise1_results/` folder where I saved my results, plots, log files and runtime comparisons.

## Dask and runtime comparison

I used the `@delayed` decorator from the lecture slides and added a wrapper function that calls the original `fit()` function, so that `fit()` itself remains unchanged.
I initially got an error when using processes instead of threads, which is why I had to add a  main guard `if __name__ == "__main__":`.
I saved the execution times of the sequential for-loop and the Dask versions with one and two workers in `runtime_comparison.tsv` to be able to compare them.

The sequential version was initially the fastest. After requesting two CPUs via Slurm, I got different execution times:
| Implementation | Workers | Initial runtime (s) | Slurm runtime (s) |
|---|---:|---:|---:|
| Sequential | 1 | 7.35 | 12.88 |
| Dask | 1 | 9.88 | 11.07 |
| Dask | 2 | 8.20 | 11.37 |

Maybe the overhead of the starting separate processes is relatively large compared to the actual computation time? I only ran each configuration once with max. 2 workers though.

## Slurm

I used three separate Bash scripts for the last exercise: one for the comparison, one for plotting and one for submitting both jobs and defining their dependency.
`sacct` did not work for me, as I got the following error:
`Slurm accounting storage is disabled`
I therefore used `scontrol show job` instead to check whether both jobs had completed successfully and whether the dependency worked.

Both final jobs (506 and 507) completed successfully, and the plotting job started as soon as the comparison job had finished.
I also kept the corresponding log files in my results folder.
