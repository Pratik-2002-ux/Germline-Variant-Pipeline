process BCFTOOLS_NORM {
    tag "${meta.id}"
    label 'process_medium'
    publishDir "${params.outdir}/variants/normalized", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)
    path reference
    path reference_fai

    output:
    tuple val(meta), path("${meta.id}.normalized.vcf.gz"), path("${meta.id}.normalized.vcf.gz.tbi"), emit: vcf
    tuple val(meta), path("${meta.id}.bcftools_norm.log"), emit: log

    script:
    """
    set -euo pipefail
    bcftools norm --fasta-ref ${reference} --multiallelics -any \
        --check-ref exit --output-type z --output ${meta.id}.normalized.vcf.gz ${vcf} \
        2> ${meta.id}.bcftools_norm.log
    bcftools index --tbi --force ${meta.id}.normalized.vcf.gz
    bcftools index --stats ${meta.id}.normalized.vcf.gz >> ${meta.id}.bcftools_norm.log
    """
}
