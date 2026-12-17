// Exercise: compare BRCA against LUAD, then add LUSC with a channel.
// Run Nextflow from analysis/, with the data in ../data/.
// Choose either the R scripts or the Python scripts for both steps.
// The template is commented out: uncomment and complete each section.
// Use the cohort and gene arguments from Exercise 1, plus the new --data option.

//params.cohort = 'BRCA'
params.cohorts = 'BRCA,LUSC'
params.genes  = 'KRAS PIK3CA'
params.data   = '../data'
params.md5file = '../data/md5sums.txt'

process DOWNLOAD{
    executor 'local'
    storeDir params.data

    input:
    tuple val(filename), val(url)
    path md5sums

    output:
    path filename

    script:
    """
    curl -fL --retry 3 -o '${filename}' '${url}'
    grep " ${filename}\$" ${md5sums} | md5sum --check -
    """
}

process COMPARE_DEPENDENCY {
    tag "$cohort"

    //cpus 2

    publishDir 'results', mode: 'copy'

    input:
    val cohort
    path model
    path gene_effect
    path compare_py
    
    output:
    tuple val(cohort), path("compare_dependency-${cohort}.tsv")

    script:
    """
    python ${compare_py} --workers ${task.cpus} --cohort ${cohort} --data . ${params.genes}
    # 3
    #exit 1
    """
}

process PLOT_DEPENDENCY {
    tag "$cohort"

    publishDir 'results', mode: 'copy'

    input:
    tuple val(cohort), path(table)
    path plot_py

    output:
    path "plot_dependency-${cohort}.pdf"

    script:
    """
    python ${plot_py} --cohort ${cohort}
    """
}

workflow {
    files = channel.of(
        tuple('Model.csv',            'https://ndownloader.figshare.com/files/51065297'),
        tuple('CRISPRGeneEffect.csv', 'https://ndownloader.figshare.com/files/51064667'),
    )
    md5sums    = file(params.md5file)

    DOWNLOAD(files, md5sums)

    model       = file("${params.data}/Model.csv")
    gene_effect = file("${params.data}/CRISPRGeneEffect.csv")
    compare_py  = file("./compare_dependency.py")
    plot_py     = file("./plot_dependency.py")

    //COMPARE_DEPENDENCY(params.cohort, model, gene_effect, compare_py)
    //PLOT_DEPENDENCY(params.cohort, COMPARE_DEPENDENCY.out, plot_py)

    // 4
    // channel.of(['BRCA', 'LUSC']) treats the whole list as one value, so it emits a single item: "[BRCA, LUSC]"
    cohorts = channel.fromList(params.cohorts.tokenize(','))

    COMPARE_DEPENDENCY(cohorts, model, gene_effect, compare_py)
    //PLOT_DEPENDENCY(COMPARE_DEPENDENCY.out[0], COMPARE_DEPENDENCY.out[1], plot_py)
    PLOT_DEPENDENCY(COMPARE_DEPENDENCY.out, plot_py)
}
