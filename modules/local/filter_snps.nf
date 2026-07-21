process FILTER_SNPS {

    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_low'

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)
    path reference
    path reference_fai
    path reference_dict

    output:
    tuple val(meta), path("${meta.id}.snps.filtered.vcf.gz"), path("${meta.id}.snps.filtered.vcf.gz.tbi"), emit: vcf
    tuple val(meta), path("${meta.id}.snps.filter.log"), emit: log

    script:
    """
    set -euo pipefail
    gatk VariantFiltration --reference ${reference} --variant ${vcf} \
        --output ${meta.id}.snps.filtered.vcf.gz \
        --filter-name QD2 --filter-expression 'QD < ${params.snp_filter_qd}' \
        --filter-name QUAL30 --filter-expression 'QUAL < ${params.snp_filter_qual}' \
        --filter-name SOR3 --filter-expression 'SOR > ${params.snp_filter_sor}' \
        --filter-name FS60 --filter-expression 'FS > ${params.snp_filter_fs}' \
        --filter-name MQ40 --filter-expression 'MQ < ${params.snp_filter_mq}' \
        --filter-name MQRankSum-12.5 --filter-expression 'MQRankSum < ${params.snp_filter_mq_rank_sum}' \
        --filter-name ReadPosRankSum-8 --filter-expression 'ReadPosRankSum < ${params.snp_filter_read_pos_rank_sum}' \
        2> ${meta.id}.snps.filter.log
    bcftools index --tbi --force ${meta.id}.snps.filtered.vcf.gz
    """
}
