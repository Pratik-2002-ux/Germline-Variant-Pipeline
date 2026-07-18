process VARIANT_SUMMARY {
    tag "${meta.id}"
    label 'process_low'
    publishDir "${params.outdir}/variants/stats", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(raw_vcf), path(raw_tbi), path(normalized_vcf), path(normalized_tbi), path(filtered_vcf), path(filtered_tbi), path(pass_vcf), path(pass_tbi), path(stats)

    output:
    tuple val(meta), path("${meta.id}.variant_summary.tsv"), path("${meta.id}.variant_summary.json"), emit: summary

    script:
    """
    python3 ${projectDir}/scripts/summarize_variants.py \
        --sample '${meta.id}' \
        --raw ${raw_vcf} \
        --normalized ${normalized_vcf} \
        --filtered ${filtered_vcf} \
        --pass-vcf ${pass_vcf} \
        --stats ${stats} \
        --tsv ${meta.id}.variant_summary.tsv \
        --json ${meta.id}.variant_summary.json
    """
}
