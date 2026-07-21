process HAPLOTYPECALLER {

    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_high_memory'

    publishDir "${params.outdir}/variants/gvcf", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(bam), path(bai)
    path reference
    path reference_fai
    path reference_dict

    output:
    tuple val(meta), path("${meta.id}.g.vcf.gz"), path("${meta.id}.g.vcf.gz.tbi"), emit: gvcf
    tuple val(meta), path("${meta.id}.haplotypecaller.log"), emit: log
    path "versions.yml", emit: versions

    script:
    def interval = params.interval ? "--intervals ${params.interval}" : ''
    def java_mem = Math.max(1, (task.memory.toGiga() as int) - 1)
    """
    set -euo pipefail
    gatk --java-options "-Xmx${java_mem}g" HaplotypeCaller \
        --reference ${reference} \
        --input ${bam} \
        --output ${meta.id}.g.vcf.gz \
        --emit-ref-confidence GVCF \
        --native-pair-hmm-threads ${task.cpus} \
        ${interval} \
        2> ${meta.id}.haplotypecaller.log

    gatk ValidateVariants \
        --reference ${reference} \
        --variant ${meta.id}.g.vcf.gz \
        --validation-type-to-exclude ALLELES \
        2>> ${meta.id}.haplotypecaller.log
    bcftools index --tbi --force ${meta.id}.g.vcf.gz
    bcftools index --stats ${meta.id}.g.vcf.gz >> ${meta.id}.haplotypecaller.log
    printf 'HAPLOTYPECALLER:\n  gatk: "%s"\n' "\$(gatk --version 2>&1 | grep 'Genome Analysis Toolkit' | head -1)" > versions.yml
    """
}
