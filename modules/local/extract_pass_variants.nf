process EXTRACT_PASS_VARIANTS {
    tag "${meta.id}"
    label 'process_low'
    publishDir "${params.outdir}/variants/pass", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)

    output:
    tuple val(meta), path("${meta.id}.pass.vcf.gz"), path("${meta.id}.pass.vcf.gz.tbi"), emit: vcf

    script:
    """
    set -euo pipefail
    bcftools view --apply-filters PASS,. --output-type z --output ${meta.id}.pass.vcf.gz ${vcf}
    bcftools index --tbi ${meta.id}.pass.vcf.gz
    """
}
