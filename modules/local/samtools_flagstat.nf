process SAMTOOLS_FLAGSTAT {

    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    path "${meta.id}.flagstat.txt", emit: report

    script:
    """
    samtools flagstat \
        -@ ${task.cpus} \
        ${bam} \
        > ${meta.id}.flagstat.txt
    """
}
