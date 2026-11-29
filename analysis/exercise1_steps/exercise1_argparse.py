#!/usr/bin/env python3
import csv
import numpy as np
import pymc as pm
import pandas as pd
import argparse
import time 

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

#Instead of hardcording here, use the argument parser
parser = argparse.ArgumentParser() #create a parser
parser.add_argument("cohort") #first agument is our comparison cohort
parser.add_argument("genes", nargs="+") #second argument should be the genes, the nargs"+" allows for one or more arguments

args = parser.parse_args() #syntax for reading the arguments that are input in the terminal commandline

COHORT = args.cohort        #assigning the variables 
GENES = args.genes

#Task1) select relevant columns, merge and filter

model = pd.read_csv("../data/Model.csv") #load the two data files
effect = pd.read_csv("../data/CRISPRGeneEffect.csv")

metadata = model[["ModelID", "OncotreeCode"]] #select the two relevant columns
effect = effect.rename(columns={"Unnamed: 0": "ModelID"}) #first column was unnamed, rename for join

effect.columns = [label.partition(" (")[0] for label in effect.columns] #remove gene IDs like in the starter script
effect_selected = effect[["ModelID"] + GENES] #select ModelID and the genes given in the terminal

merged = pd.merge(metadata, effect_selected, on="ModelID", how="inner") #merge with ModelID
filtered = merged.query('OncotreeCode == "LUAD" or OncotreeCode == @COHORT') #filter for our two cohorts


#Task2) reshape the dataframe from wide format to long format

print(merged["ModelID"].is_unique) #check if I truly only have one entry per ModelID

long = filtered.melt(
    id_vars=["ModelID", "OncotreeCode"],
    var_name="gene",
    value_name="score"
)

long = long.dropna() #remove missing scores
long["is_cohort"] = (long["OncotreeCode"] == COHORT).astype(int) #turn boolean into 1 for comparison cohort and 0 for LUAD
grouped = long.groupby("gene") #group the data by gene


## actually run the fitting in a sequential for loop ###
start = time.time() #save the starting time later for comparison to parallelization

results = []

for gene, group in grouped:
    result = fit(gene, group["is_cohort"], group["score"], COHORT)
    results.append(result) #save the result for each gene

print(f"Time: {time.time()-start:.2f}s") #calculate elapsed time

results_df = pd.DataFrame(results)
print(results_df)
results_df.to_csv(f"compare_dependency-{COHORT}.tsv", sep="\t", index=False) #save results with the cohort code in the filename

#call for example with:  python exercise1_argparse.py BRCA PIK3CA KRAS  
#or: python exercise1_argparse.py LUSC KRAS PIK3CA
