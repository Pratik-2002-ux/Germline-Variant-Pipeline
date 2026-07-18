process BWA_MEM_SORT {

    tag "${meta.id}"
    label 'process_high'

    publishDir "${params.outdir}/alignment",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta), path(reads)
    path reference_files

    output:
    tuple val(meta),
          path("${meta.id}.sorted.bam"),
          path("${meta.id}.sorted.bam.bai"),
          emit: bam

    path "${meta.id}.bwa.log", emit: log

    script:
    if (reads.size() != 2) {
        error "BWA_MEM_SORT requires paired-end reads for sample: ${meta.id}"
    }

    def fasta = reference_files.find {
        it.name.endsWith('.fna') ||
        it.name.endsWith('.fa') ||
        it.name.endsWith('.fasta')
    }

    if (!fasta) {
        error "Reference FASTA was not found in the staged reference bundle"
    }

    def read_group = "@RG\\tID:${meta.id}\\tSM:${meta.id}\\tPL:ILLUMINA\\tLB:${meta.id}_LIB1\\tPU:${meta.id}_UNIT1"

    """
    set -euo pipefail

    bwa mem \
        -t ${task.cpus} \
        -R '${read_group}' \
        ${fasta} \
        ${reads[0]} \
        ${reads[1]} \
        2> ${meta.id}.bwa.log |
    samtools sort \
        -@ ${task.cpus} \
        -m 768M \
        -o ${meta.id}.sorted.bam \
        -

    samtools index \
        -@ ${task.cpus} \
        ${meta.id}.sorted.bam
    """
}
