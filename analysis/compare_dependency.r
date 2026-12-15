#!/usr/bin/env Rscript
library(dplyr)
library(tidyr)
library(docopt)

library(clustermq)

doc <- "Usage:
  compare_dependency.r [--workers=<n>] <cohort> <gene>...

Options:
  --workers=<n>  Number of workers [default: 1].
"

# Use this fit unchanged throughout the exercise.
fit <- function(gene, rows, cohort) {
    model <- rstanarm::stan_glm(score ~ is_cohort, data = rows, chains = 2, cores = 1,
                               iter = 1000, seed = 42, refresh = 0)

    interval <- quantile(as.matrix(model)[, "is_cohort"], c(.025, .5, .975))
    data.frame(gene, cohort, n_luad = sum(rows$is_cohort == 0L), n_cohort = sum(rows$is_cohort),
               lower = interval[1L], median = interval[2L], upper = interval[3L])
}

args <- docopt(doc)
workers <- as.numeric(args$workers)
stopifnot(workers %in% 1:5)

#genes <- c("KRAS", "PIK3CA")
genes <- unique(unlist(args$gene))

#cohort <- "BRCA" 
cohort <- args$cohort

models <- read.csv("../data/Model.csv")
#models <- models[models$OncotreeCode %in% c("LUAD", cohort), c("ModelID", "OncotreeCode")]
models <- models |> select(ModelID, OncotreeCode) |> filter(OncotreeCode %in% c("LUAD", cohort))

effects_path <- "../data/CRISPRGeneEffect.csv"
header <- strsplit(readLines(effects_path, n = 1), ",")[[1]]
symbols <- sub(" \\(.*$", "", gsub('"', "", header))

# In colClasses, "NULL" skips a column.
types <- rep("NULL", length(header))
types[1] <- "character"
types[symbols %in% genes] <- "numeric"
effects <- read.csv(effects_path, colClasses = types, check.names = FALSE)
names(effects) <- c("ModelID", sub(" \\(.*$", "", names(effects)[-1]))

#rows <- merge(effects, models, by = "ModelID", sort = FALSE)
#rows$is_cohort <- as.integer(rows$OncotreeCode == cohort)
rows <- effects |>
    inner_join(models, by = "ModelID")

long <- rows |>
    mutate(is_cohort = as.integer(OncotreeCode == cohort)) |>
    pivot_longer(cols = all_of(genes),names_to = "gene",values_to = "score",values_drop_na = TRUE)

groups <- long |>
    select(gene, is_cohort, score) |>
    group_by(gene)

by_gene <- setNames(group_split(groups, .keep = FALSE),group_keys(groups)$gene)

#results <- data.frame()
#for (gene in genes) {
    #data <- na.omit(data.frame(is_cohort = rows$is_cohort, score = rows[[gene]]))
#    data <- as.data.frame(by_gene[[gene]])
#    results <- rbind(results, fit(gene, data, cohort))
#}

start <- Sys.time()
if (workers == 1) {
    results <- data.frame()
    for (gene in genes) {
        data <- as.data.frame(by_gene[[gene]])
        results <- rbind(results, fit(gene, data, cohort))
    }
} else {
    options(clustermq.scheduler = "multiprocess")
    results <- clustermq::Q(
        fit,gene = genes,rows = lapply(unname(by_gene[genes]), as.data.frame),const = list(cohort = cohort),
        n_jobs = min(workers, length(genes))
    )
    results <- bind_rows(results)
}
print(Sys.time() - start)

#write.table(results, "compare_dependency-BRCA.tsv", sep = "\t", row.names = FALSE)
write.table(results,paste0("compare_dependency-", cohort, ".tsv"),sep = "\t",row.names = FALSE)