process SAMTOOLS_STATS {

    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    path "${meta.id}.samtools.stats.txt", emit: report

    script:
    """
    samtools stats \
        -@ ${task.cpus} \
        ${bam} \
        > ${meta.id}.samtools.stats.txt
    """
}
