process FILTER_INDELS {

    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_low'

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)
    path reference
    path reference_fai
    path reference_dict

    output:
    tuple val(meta), path("${meta.id}.indels.filtered.vcf.gz"), path("${meta.id}.indels.filtered.vcf.gz.tbi"), emit: vcf
    tuple val(meta), path("${meta.id}.indels.filter.log"), emit: log

    script:
    """
    set -euo pipefail
    gatk VariantFiltration --reference ${reference} --variant ${vcf} \
        --output ${meta.id}.indels.filtered.vcf.gz \
        --filter-name QD2 --filter-expression 'QD < ${params.indel_filter_qd}' \
        --filter-name QUAL30 --filter-expression 'QUAL < ${params.indel_filter_qual}' \
        --filter-name FS200 --filter-expression 'FS > ${params.indel_filter_fs}' \
        --filter-name ReadPosRankSum-20 --filter-expression 'ReadPosRankSum < ${params.indel_filter_read_pos_rank_sum}' \
        --filter-name SOR10 --filter-expression 'SOR > ${params.indel_filter_sor}' \
        2> ${meta.id}.indels.filter.log
    bcftools index --tbi --force ${meta.id}.indels.filtered.vcf.gz
    """
}
