#!/usr/bin/env python3
import csv
import time
import numpy as np
import pymc as pm
import pandas as pd
import argparse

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

def main():

    # using the argarse parser
    parser = argparse.ArgumentParser()

    parser.add_argument("cohort")
    parser.add_argument("genes", nargs="+")
    
    # add the workers argument: 
    parser.add_argument("--workers", type=int, choices=range(1, 6))

    args = parser.parse_args()

    COHORT = args.cohort
    GENES = args.genes

    models = pd.read_csv("../data/Model.csv",
                        usecols=["ModelID","OncotreeCode"])

    models = models.loc[
        models["OncotreeCode"].isin(["LUAD", COHORT])
    ].copy()

    models["is_cohort"] = (
        models["OncotreeCode"] == COHORT
    ).astype(int)

    print(models.head(10))
    print(models.shape)

    print(models["OncotreeCode"].value_counts())

    path = "../data/CRISPRGeneEffect.csv"

    effects = pd.read_csv(path)
    columns = effects.columns

    print(columns[:10])

    selected = []

    for col in effects.columns:
        gene = col.split(" ")[0]

        if gene in GENES:
            selected.append(col)


    effects = effects[["Unnamed: 0"] + selected].copy()

    print(effects.head())


    #merge the df's:

    merged = pd.merge(
        models,
        effects,
        left_on="ModelID",
        right_on="Unnamed: 0",
        how="inner"
    )

    print(merged.head())

    # check for duplicates:

    print(merged.shape)
    print(merged["ModelID"].is_unique)

    # melt the data to long format  : tidy = merged.melt(
    tidy = merged.melt(
        id_vars=["ModelID", "OncotreeCode", "is_cohort"],
        value_vars=selected,
        var_name="gene",
        value_name="score"
    )

    tidy["gene"] = tidy["gene"].str.split(" ").str[0]

    tidy = tidy.dropna(subset=["score"])

    # dask: 
    
    start = time.time()

    tasks = [
        delayed(fit)(gene, group["is_cohort"], group["score"], COHORT)
        for gene, group in tidy.groupby("gene")
    ]

    total = delayed(list)(tasks)

    results = total.compute(
        scheduler="processes",
        num_workers=args.workers
    )

    print(f"Time: {time.time()-start:.2f}s")

    pd.DataFrame(results).to_csv(f"compare_dependency-{COHORT}.tsv",
        sep="\t",
        index=False
    )
    
    
    
if __name__ == "__main__":
    main()