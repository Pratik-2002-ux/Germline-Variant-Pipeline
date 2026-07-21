process GENOTYPE_GVCFS {

    conda "${projectDir}/envs/gatk.yml"
    tag "${meta.id}"
    label 'process_high'
    publishDir "${params.outdir}/variants/raw", mode: 'copy', overwrite: true

    input:
    tuple val(meta), path(gvcf), path(gvcf_tbi)
    path reference
    path reference_fai
    path reference_dict

    output:
    tuple val(meta), path("${meta.id}.raw.vcf.gz"), path("${meta.id}.raw.vcf.gz.tbi"), emit: vcf
    tuple val(meta), path("${meta.id}.genotype_gvcfs.log"), emit: log

    script:
    def interval = params.interval ? "--intervals ${params.interval}" : ''
    def java_mem = Math.max(1, (task.memory.toGiga() as int) - 1)
    """
    set -euo pipefail
    gatk --java-options "-Xmx${java_mem}g" GenotypeGVCFs \
        --reference ${reference} \
        --variant ${gvcf} \
        --output ${meta.id}.raw.vcf.gz \
        ${interval} \
        2> ${meta.id}.genotype_gvcfs.log
    gatk ValidateVariants --reference ${reference} --variant ${meta.id}.raw.vcf.gz \
        --validation-type-to-exclude ALLELES 2>> ${meta.id}.genotype_gvcfs.log
    bcftools index --tbi --force ${meta.id}.raw.vcf.gz
    """
}
