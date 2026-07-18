process MOSDEPTH {

    tag "${meta.id}"
    label 'process_medium'

    publishDir "${params.outdir}/bam_qc/mosdepth",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)

    output:
    path "${meta.id}.mosdepth.summary.txt",     emit: summary
    path "${meta.id}.mosdepth.global.dist.txt", emit: global_distribution
    path "${meta.id}.regions.bed.gz",           emit: regions
    path "${meta.id}.regions.bed.gz.csi",       emit: regions_index

    script:
    """
    mosdepth \
        --threads ${task.cpus} \
        --by ${params.coverage_window} \
        ${meta.id} \
        ${bam}
    """
}
