process VARIANT_PRIORITIZATION {

    tag "${meta.id}"

    conda "${projectDir}/envs/clinical_annotation.yml"

    publishDir "${params.outdir}/clinical_annotation/prioritization",
        mode: 'copy',
        overwrite: true,
        pattern: "*.prioritized_variants.tsv"

    publishDir "${params.outdir}/clinical_annotation/prioritization",
        mode: 'copy',
        overwrite: true,
        pattern: "*.prioritization_summary.json"

    input:
    tuple val(meta), path(vcf), path(vcf_index)
    path prioritization_script

    output:
    tuple val(meta),
          path("${meta.id}.prioritized_variants.tsv"),
          emit: prioritized_variants

    tuple val(meta),
          path("${meta.id}.prioritization_summary.json"),
          emit: summary

    path "versions.yml",
          emit: versions

    script:
    """
    python ${prioritization_script} \
        --vcf ${vcf} \
        --sample-id ${meta.id} \
        --output-tsv ${meta.id}.prioritized_variants.tsv \
        --summary-json ${meta.id}.prioritization_summary.json

    cat > versions.yml <<VERSIONS
"${task.process}":
    python: "\$(python --version 2>&1 | awk '{print \$2}')"
VERSIONS
    """
}
