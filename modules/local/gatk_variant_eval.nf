process GATK_VARIANT_EVAL {

    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_low'
    publishDir "${params.outdir}/variants/stats", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(vcf), path(vcf_tbi)
    path reference
    path reference_fai
    path reference_dict

    output:
    tuple val(meta), path("${meta.id}.variant_eval.txt"), emit: report
    tuple val(meta), path("${meta.id}.variant_eval.log"), emit: log

    script:
    """
    gatk VariantEval --reference ${reference} --eval ${vcf} \
        --output ${meta.id}.variant_eval.txt 2> ${meta.id}.variant_eval.log
    test -s ${meta.id}.variant_eval.txt
    """
}
