Results for compare_dependency BRCA KRAS PIK3CA both with srun and equal amout of cpus to num-workers

| Number of workers | CPUs allocated | Processing time |
|---:|---:|---:|
| 1 | 1 | 23.20 s |
| 2 | 2 | 13.46 s |
| 3 | 3 | 46.53 s |
| 4 | 4 | 47.70 s |
| 5 | 5 | 43.01 s |


Only 2 fits, therefore anything more than 2 workers produces idle workes with process overhead and competing for CPU resources.
