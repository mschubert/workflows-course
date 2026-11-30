#!/usr/bin/env python3
import argparse
import csv
import time

import numpy as np
import pymc as pm
import pandas as pd
from dask import delayed

# Use this fit unchanged throughout the exercise.
def fit(gene, is_cohort, score, cohort):
    is_cohort, score = np.asarray(is_cohort, dtype=float), np.asarray(score, dtype=float)
    n_cohort = int(is_cohort.sum())

    with pm.Model():
        baseline = pm.Normal("baseline")
        difference = pm.Normal("difference")
        pm.Normal("score", baseline + difference * is_cohort, pm.HalfNormal("sigma"), observed=score)
        draws = pm.sample(500, tune=500, chains=4, cores=1, random_seed=42, progressbar=False)

    lower, median, upper = np.quantile(draws.posterior["difference"].values, [0.025, 0.5, 0.975])
    return dict(gene=gene, cohort=cohort, n_luad=len(score) - n_cohort, n_cohort=n_cohort,
                lower=lower, median=median, upper=upper)

def parse_args():
    parser = argparse.ArgumentParser(description="Compare gene dependencies between LUAD and a cohort.")
    parser.add_argument("--workers", type=int, default=1, help="number of fits to run in parallel")
    parser.add_argument("cohort", help="Oncotree code of the comparison cohort, e.g. BRCA")
    parser.add_argument("genes", nargs="+", help="gene symbols, e.g. KRAS PIK3CA")
    return parser.parse_args()

def prepare(cohort, genes):
    metadata = pd.read_csv("../data/Model.csv", usecols=["ModelID", "OncotreeCode"])
    effects = pd.read_csv("../data/CRISPRGeneEffect.csv")
    effects = effects.rename(columns={effects.columns[0]: "ModelID"})
    effects.columns = effects.columns.str.replace(r" \(.*\)", "", regex=True)

    scores = effects.loc[:, ["ModelID", *genes]]
    joined = scores.merge(metadata, on="ModelID", validate="one_to_one")
    selected = joined[joined["OncotreeCode"].isin(["LUAD", cohort])]

    long = selected.melt(id_vars=["ModelID", "OncotreeCode"], value_vars=genes,
                         var_name="gene", value_name="score")
    return long.dropna(subset=["score"])

def run_fits(jobs, cohort, workers):
    tasks = [delayed(fit)(gene, is_cohort, score, cohort) for gene, is_cohort, score in jobs]
    return delayed(list)(tasks).compute(scheduler="processes", num_workers=workers)

def main():
    args = parse_args()
    long = prepare(args.cohort, args.genes)

    jobs = []
    for gene, subset in long.groupby("gene"):
        is_cohort = (subset["OncotreeCode"] == args.cohort).to_numpy().astype(float)
        score = subset["score"].to_numpy()
        jobs.append((gene, is_cohort, score))

    start = time.perf_counter()
    if args.workers == 1:
        results = [fit(gene, is_cohort, score, args.cohort) for gene, is_cohort, score in jobs]
    else:
        results = run_fits(jobs, args.cohort, args.workers)
    print(f"fitted {len(results)} genes with {args.workers} worker(s) in {time.perf_counter() - start:.1f}s")

    target_name = f"compare_dependency-{args.cohort}.tsv"
    with open(target_name, "w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(results[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(results)

if __name__ == "__main__":
    main()

