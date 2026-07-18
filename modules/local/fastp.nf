process FASTP {

    tag "${meta.id}"
    label 'process_medium'

    publishDir "${params.outdir}/fastp",
        mode: 'copy',
        overwrite: true,
        saveAs: { filename ->
            filename.endsWith('.fastq.gz') ? null : filename
        }

    input:
    tuple val(meta), path(reads)

    output:
    tuple val(meta),
          path("${meta.id}_R{1,2}.trimmed.fastq.gz"),
          emit: reads

    path "${meta.id}.fastp.html", emit: html
    path "${meta.id}.fastp.json", emit: json
    path "${meta.id}.fastp.log",  emit: log

    script:
    if (reads.size() != 2) {
        error "FASTP requires paired-end reads for sample: ${meta.id}"
    }

    """
    fastp \
        --in1 ${reads[0]} \
        --in2 ${reads[1]} \
        --out1 ${meta.id}_R1.trimmed.fastq.gz \
        --out2 ${meta.id}_R2.trimmed.fastq.gz \
        --html ${meta.id}.fastp.html \
        --json ${meta.id}.fastp.json \
        --thread ${task.cpus} \
        --length_required ${params.min_read_length} \
        2> ${meta.id}.fastp.log
    """
}
