process BCFTOOLS_STATS {
    tag "${meta.id}"
    label 'process_low'
    publishDir "${params.outdir}/variants/stats", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)

    output:
    tuple val(meta), path("${meta.id}.bcftools.stats.txt"), emit: stats

    script:
    """
    bcftools stats --samples - ${vcf} > ${meta.id}.bcftools.stats.txt
    test -s ${meta.id}.bcftools.stats.txt
    """
}
