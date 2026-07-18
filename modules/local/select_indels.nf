process SELECT_INDELS {
    tag "${meta.id}"
    label 'process_low'

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)

    output:
    tuple val(meta), path("${meta.id}.indels.vcf.gz"), path("${meta.id}.indels.vcf.gz.tbi"), emit: vcf

    script:
    """
    set -euo pipefail
    bcftools view --types indels --output-type z --output ${meta.id}.indels.vcf.gz ${vcf}
    bcftools index --tbi ${meta.id}.indels.vcf.gz
    """
}
