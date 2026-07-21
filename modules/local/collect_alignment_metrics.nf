process COLLECT_ALIGNMENT_METRICS {


    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc/picard",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)
    path reference

    output:
    tuple val(meta),
          path("${meta.id}.alignment_summary_metrics.txt"),
          emit: metrics

    path "${meta.id}.alignment_summary_metrics.log",
         emit: log

    script:
    """
    gatk --java-options "-Xmx2g" CollectAlignmentSummaryMetrics \
        --INPUT ${bam} \
        --OUTPUT ${meta.id}.alignment_summary_metrics.txt \
        --REFERENCE_SEQUENCE ${reference} \
        --VALIDATION_STRINGENCY SILENT \
        2> ${meta.id}.alignment_summary_metrics.log
    """
}
