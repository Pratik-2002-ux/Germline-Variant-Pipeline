process SAMTOOLS_IDXSTATS {

    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/bam_qc",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    path "${meta.id}.idxstats.txt", emit: report

    script:
    """
    samtools idxstats \
        ${bam} \
        > ${meta.id}.idxstats.txt
    """
}
