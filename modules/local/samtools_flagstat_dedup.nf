process SAMTOOLS_FLAGSTAT_DEDUP {

    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc/post_dedup",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    tuple val(meta),
          path("${meta.id}.dedup.flagstat.txt"),
          emit: flagstat

    script:
    """
    samtools flagstat \
        --threads ${task.cpus} \
        ${bam} \
        > ${meta.id}.dedup.flagstat.txt
    """
}
