process MERGE_FILTERED_VARIANTS {
    tag "${meta.id}"
    label 'process_low'
    publishDir "${params.outdir}/variants/filtered", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(snps), path(snps_tbi), path(indels), path(indels_tbi)
    path reference_fai

    output:
    tuple val(meta), path("${meta.id}.filtered.vcf.gz"), path("${meta.id}.filtered.vcf.gz.tbi"), emit: vcf
    tuple val(meta), path("${meta.id}.merge_filtered.log"), emit: log

    script:
    """
    set -euo pipefail
    bcftools concat --allow-overlaps --output-type z --output ${meta.id}.unsorted.vcf.gz \
        ${snps} ${indels} 2> ${meta.id}.merge_filtered.log
    bcftools sort --output-type z --output ${meta.id}.filtered.vcf.gz \
        ${meta.id}.unsorted.vcf.gz 2>> ${meta.id}.merge_filtered.log
    bcftools index --tbi ${meta.id}.filtered.vcf.gz
    """
}
