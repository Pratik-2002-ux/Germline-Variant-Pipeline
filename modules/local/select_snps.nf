process SELECT_SNPS {
    tag "${meta.id}"
    label 'process_low'

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)

    output:
    tuple val(meta), path("${meta.id}.snps.vcf.gz"), path("${meta.id}.snps.vcf.gz.tbi"), emit: vcf

    script:
    """
    set -euo pipefail
    bcftools view --types snps --output-type z --output ${meta.id}.snps.vcf.gz ${vcf}
    bcftools index --tbi ${meta.id}.snps.vcf.gz
    """
}
