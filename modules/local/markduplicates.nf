process MARKDUPLICATES {


    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_medium'

    publishDir "${params.outdir}/alignment/deduplicated",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    tuple val(meta),
          path("${meta.id}.dedup.bam"),
          path("${meta.id}.dedup.bam.bai"),
          emit: bam

    tuple val(meta),
          path("${meta.id}.markduplicates.metrics.txt"),
          emit: metrics

    path "${meta.id}.markduplicates.log",
         emit: log

    script:
    """
    gatk --java-options "-Xmx4g" MarkDuplicates \
        --INPUT ${bam} \
        --OUTPUT ${meta.id}.dedup.bam \
        --METRICS_FILE ${meta.id}.markduplicates.metrics.txt \
        --CREATE_INDEX false \
        --VALIDATION_STRINGENCY SILENT \
        --ASSUME_SORT_ORDER coordinate \
        --TMP_DIR . \
        2> ${meta.id}.markduplicates.log

    samtools quickcheck -v ${meta.id}.dedup.bam

    samtools index \
        -@ ${task.cpus} \
        -o ${meta.id}.dedup.bam.bai \
        ${meta.id}.dedup.bam

    test -s ${meta.id}.dedup.bam
    test -s ${meta.id}.dedup.bam.bai
    test -s ${meta.id}.markduplicates.metrics.txt
    """
}
