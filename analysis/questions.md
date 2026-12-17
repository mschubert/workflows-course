## 2
Log output:
```
2026-12-17 12:46:18     4.2s            sharp_newton            ERR     f2a0faf2d3      e42e58df-917f-47ec-b493-2fa136964a04    nextflow run main.nf --resume
2026-12-17 12:50:43     17.9s           condescending_pare      OK      baa05ceaa9      12f8335f-f7e9-4fb5-a12f-84e21bd1afbd    nextflow run main.nf --resume
2026-12-17 12:56:47     19.4s           crazy_curry             OK      73ba628bb9      5632c34d-b471-4e16-a522-e0e5be52b19d    nextflow run main.nf --resume
2026-12-17 12:57:50     23.9s           adoring_mercator        OK      73ba628bb9      3e86b0c3-dadb-4a1e-bed9-6474d88b81e2    nextflow run main.nf --resume
2026-12-17 12:58:25     21.3s           modest_stonebraker      OK      73ba628bb9      cb0c805a-0165-44ae-90ee-a7c44df6caee    nextflow run main.nf         
2026-12-17 12:59:27     17s             clever_williams         OK      73ba628bb9      cc835fc2-882f-47cb-aca7-72a29cd554e0    nextflow run main.nf --resume
2026-12-17 13:00:30     16.1s           chaotic_spence          OK      73ba628bb9      cc835fc2-882f-47cb-aca7-72a29cd554e0    nextflow run main.nf -resume 
2026-12-17 13:01:24     2.2s            nasty_varahamihira      OK      73ba628bb9      cc835fc2-882f-47cb-aca7-72a29cd554e0    nextflow run main.nf -resume 
course5@icbi-courses:~/02/workflows-course/analysis$ nextflow log 73ba628bb9 -f name,hash,status,workdir
course5@icbi-courses:~/02/workflows-course/analysis$ nextflow log nasty_varahamihira -f name,hash,status,workdir
DOWNLOAD (2)    5f/fb1e63       CACHED  /home/course5/02/workflows-course/analysis/work/5f/fb1e63668dcff604cc61bc045493d5
DOWNLOAD (1)    c4/580089       CACHED  /home/course5/02/workflows-course/analysis/work/c4/580089b62c8a9bd968c187f2ddcf6e
COMPARE_DEPENDENCY      7f/e96aed       CACHED  /home/course5/02/workflows-course/analysis/work/7f/e96aedadc3c815fd686be85d962872
PLOT_DEPENDENCY 46/545e5d       CACHED  /home/course5/02/workflows-course/analysis/work/46/545e5d295966487e99c69feda9c3c1
course5@icbi-courses:~/02/workflows-course/analysis$ nextflow log chaotic_spence -f name,hash,status,workdir
DOWNLOAD (1)    c4/580089       CACHED  /home/course5/02/workflows-course/analysis/work/c4/580089b62c8a9bd968c187f2ddcf6e
DOWNLOAD (2)    5f/fb1e63       CACHED  /home/course5/02/workflows-course/analysis/work/5f/fb1e63668dcff604cc61bc045493d5
COMPARE_DEPENDENCY      7f/e96aed       COMPLETED       /home/course5/02/workflows-course/analysis/work/7f/e96aedadc3c815fd686be85d962872
PLOT_DEPENDENCY 46/545e5d       COMPLETED       /home/course5/02/workflows-course/analysis/work/46/545e5d295966487e99c69feda9c3c1
```

symlinks so data isn't copied for each run
```
course5@icbi-courses:~/02/workflows-course/analysis$ ls -l work/7f/e96aedadc3c815fd686be85d962872/
total 4
-rw-r--r-- 1 course5 course 199 Dec 17 13:00 compare_dependency-BRCA.tsv
lrwxrwxrwx 1 course5 course  64 Dec 17 13:00 compare_dependency.py -> /home/course5/02/workflows-course/analysis/compare_dependency.py
lrwxrwxrwx 1 course5 course  59 Dec 17 13:00 CRISPRGeneEffect.csv -> /home/course5/02/workflows-course/data/CRISPRGeneEffect.csv
lrwxrwxrwx 1 course5 course  48 Dec 17 13:00 Model.csv -> /home/course5/02/workflows-course/data/Model.csv
```

## 3
for `deep` input files count as same if the contents are the same, `true` (default) checks path, size and last_modified
when genes is changed the .csv is recreated and therefore the default case is triggered and plotting runs again, too

**exiting with 1**:
```
Command error:
  Initializing NUTS using jitter+adapt_diag...
  Sequential sampling (4 chains in 1 job)
executor >  local (1)
[c4/580089] process > DOWNLOAD (1)       [100%] 2 of 2, cached: 2 ✔
[36/e118a5] process > COMPARE_DEPENDENCY [  0%] 0 of 1 ✘
[-        ] process > PLOT_DEPENDENCY    -
ERROR ~ Error executing process > 'COMPARE_DEPENDENCY'

Caused by:
  Process `COMPARE_DEPENDENCY` terminated with an error exit status (1)


Command executed:

  python compare_dependency.py --workers 1 --cohort BRCA --data . KRAS PIK3CA
  exit 1

Command exit status:
  1

  ...
```

**error strategy:**

- 'terminate': (default) stop the whole pipeline
- 'finish':	let tasks that are already running finish, then stop
- 'ignore':	skip the failed task and continue
- 'retry': run the task again, maxRetries sets how many times a task is retried (default 1)

Networking helps with: Network problems and Infrastructure problems. It does not help with wrong code or inputs

## 7 report
both tasks barely need RAM so I reduced it. This requirement may change depending on the cohorts and genes. Reducing max time is pointless, since everything is freed anyway after finishing. 

Compute runs start in parallell and plotting starts as soon as the corresponding computation finishes as expected.
