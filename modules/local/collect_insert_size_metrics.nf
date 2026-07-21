process COLLECT_INSERT_SIZE_METRICS {


    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc/picard",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    tuple val(meta),
          path("${meta.id}.insert_size_metrics.txt"),
          path("${meta.id}.insert_size_histogram.pdf"),
          emit: metrics

    path "${meta.id}.insert_size_metrics.log",
         emit: log

    script:
    """
    gatk --java-options "-Xmx2g" CollectInsertSizeMetrics \
        --INPUT ${bam} \
        --OUTPUT ${meta.id}.insert_size_metrics.txt \
        --Histogram_FILE ${meta.id}.insert_size_histogram.pdf \
        --MINIMUM_PCT 0.01 \
        --VALIDATION_STRINGENCY SILENT \
        2> ${meta.id}.insert_size_metrics.log

    test -s ${meta.id}.insert_size_metrics.txt
    test -s ${meta.id}.insert_size_histogram.pdf
    """
}
