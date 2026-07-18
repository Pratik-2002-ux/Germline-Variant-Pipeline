process FASTQC_TRIMMED {

    tag "${meta.id}"
    label 'process_low'

    publishDir "${params.outdir}/fastqc/trimmed",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(reads)

    output:
    path "*_fastqc.html", emit: html
    path "*_fastqc.zip",  emit: zip

    script:
    def read_args = reads.join(' ')

    """
    fastqc \
        --threads ${task.cpus} \
        --outdir . \
        ${read_args}
    """
}
