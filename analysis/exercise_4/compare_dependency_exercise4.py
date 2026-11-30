#!/usr/bin/env python3
import csv

import numpy as np
import pymc as pm
import pandas as pd
import argparse
from dask import delayed, compute


# Use this fit unchanged throughout the exercise.
@delayed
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


#with open("../data/Model.csv", newline="") as source:
#    models = {row["ModelID"]: int(row["OncotreeCode"] == COHORT)
#              for row in csv.DictReader(source) if row["OncotreeCode"] in ("LUAD", COHORT)}

#with open("../data/CRISPRGeneEffect.csv", newline="") as source:
 #   rows = csv.reader(source)
 #   columns = [label.partition(" (")[0] for label in next(rows)]
 #   selected = {gene: columns.index(gene) for gene in GENES}
 #   groups = {gene: [] for gene in GENES}#

    # for row in rows:
    #     if row[0] in models:
    #         for gene, column in selected.items():
    #             if row[column] not in ("", "NA", "NaN"):
    #                 groups[gene].append((models[row[0]], float(row[column])))

# results = []
# for gene, rows in groups.items():
#     is_cohort, score = zip(*rows)
#     results.append(fit(gene, is_cohort, score, COHORT))

# with open("compare_dependency-BRCA.tsv", "w", newline="") as target:
#     writer = csv.DictWriter(target, fieldnames=list(results[0]), delimiter="\t")
#     writer.writeheader()
#     writer.writerows(results)


def get_model_ids_for_cohort(COHORT):
    data = pd.read_csv("../../data/Model.csv")
    data = data.filter(items=["ModelID", "OncotreeCode"])
    data = data[data["OncotreeCode"].isin([COHORT, "LUAD"])]
    data["is_cohort"] = (data["OncotreeCode"] == COHORT).astype(int)
    data = data[["ModelID", "is_cohort"]]
    return data


def get_gene_effects_for_models(models, genes):
    data = pd.read_csv("../../data/CRISPRGeneEffect.csv")
    data = data.rename(columns={"Unnamed: 0": "ModelID"})
    data.columns = [col.partition(" (")[0] for col in data.columns]
    data = data.merge(models, on="ModelID", how="inner")
    data = data[["is_cohort", *genes]]
    print(data.head())
    return data

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare gene effects between a specific cohort and LUAD.")
    parser.add_argument("cohort", type=str, help="The cohort to compare against LUAD (e.g., BRCA).")
    parser.add_argument("genes", type=str, nargs='+', help="List of genes to analyze (e.g., KRAS PIK3CA).")
    parser.add_argument("--num-workers", type=int, default=1, help="Number of workers for parallel processing (default: 1).")

    args = parser.parse_args()

    COHORT = args.cohort
    GENES = args.genes
    num_workers = args.num_workers

    time_start = pd.Timestamp.now()
    
    models = get_model_ids_for_cohort(COHORT)
    fit_data = get_gene_effects_for_models(models, GENES)
    is_cohort = fit_data["is_cohort"].values

    tasks = [fit(gene, is_cohort, fit_data[gene].values, COHORT) for gene in GENES]

    result = compute(*tasks, scheduler="threads", num_workers=num_workers)

    time_end = pd.Timestamp.now()
    print(f"Processing time: {time_end - time_start} s for {num_workers} workers.")

    pd.DataFrame(result).to_csv(f"compare_dependency-{COHORT}.tsv", sep="\t", index=False)
