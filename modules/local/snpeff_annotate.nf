process SNPEFF_ANNOTATE {

    tag "${meta.id}"

    publishDir "${params.outdir}/annotation/snpeff",
        mode: 'copy',
        overwrite: true,
        pattern: "*.snpeff.*"

    conda "${projectDir}/envs/snpeff.yml"

    input:
    tuple val(meta), path(vcf), path(vcf_index)

    output:
    tuple val(meta),
        path("${meta.id}.snpeff.vcf.gz"),
        path("${meta.id}.snpeff.vcf.gz.tbi"),
        emit: annotated_vcf

    tuple val(meta),
        path("${meta.id}.snpeff.summary.html"),
        emit: html_report

    tuple val(meta),
        path("${meta.id}.snpeff.summary.genes.txt"),
        emit: genes_report

    tuple val(meta),
        path("${meta.id}.snpeff.log"),
        emit: log

    path "versions.yml",
        emit: versions

    script:
    def database = params.snpeff_database
    def dataDir  = params.snpeff_data_dir

    """
    snpEff \\
        -v \\
        -dataDir ${dataDir} \\
        -stats ${meta.id}.snpeff.summary.html \\
        ${database} \\
        ${vcf} \\
        2> ${meta.id}.snpeff.log \\
    | bgzip -c \\
        > ${meta.id}.snpeff.vcf.gz

    tabix -f -p vcf ${meta.id}.snpeff.vcf.gz

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        snpeff: "\$(snpEff -version 2>&1 | head -1)"
        bcftools: "\$(bcftools --version | head -1)"
        tabix: "\$(tabix --version 2>&1 | head -1)"
    END_VERSIONS
    """
}
