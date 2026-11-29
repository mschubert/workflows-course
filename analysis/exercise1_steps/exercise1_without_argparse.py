#!/usr/bin/env python3
import csv
import numpy as np
import pymc as pm
import pandas as pd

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


GENES = ("KRAS", "PIK3CA")
COHORT = "BRCA"

#2. Rewrite the comparison with pandas
#Task 1) 

model = pd.read_csv("../data/Model.csv")   #load the two data files
effect = pd.read_csv("../data/CRISPRGeneEffect.csv")

metadata = model[["ModelID", "OncotreeCode"]] #select the two relevant columns
effect = effect.rename(columns={"Unnamed: 0": "ModelID"}) #when I inspected the dataframe, the first column that looked like ModelID in "model" was unnamed here> Rename for join
effect_selected = effect[["ModelID", "KRAS (3845)", "PIK3CA (5290)"]]

merged = pd.merge(metadata, effect_selected, on="ModelID", how="inner") #merge with modelID
filtered = merged.query('OncotreeCode == "LUAD" or OncotreeCode == @COHORT') #filter for our two chorts

#Task2) reshape the dataframe from wide format to long format
merged["ModelID"].is_unique #check if I truly only have one entry per modelID+

long = filtered.melt(
    id_vars=["ModelID", "OncotreeCode"],
    var_name="gene",
    value_name="score"
) #reshape 

long_cleaned = long.dropna()  #omit all missing values
long_cleaned["is_cohort"] = (long_cleaned["OncotreeCode"] == COHORT).astype(int) #turn boolean into 1 for BRCA and 0 for LUAD
grouped = long_cleaned.groupby("gene") #group by gene 

####### I put the parsing tasks in a separate script exercise1_argparse.py ###########

results = [] 

for gene, group in grouped:
    result = fit(gene, group["is_cohort"], group["score"], COHORT)
    results.append(result) #save the result for each gene

results_df = pd.DataFrame(results)
print(results_df)


