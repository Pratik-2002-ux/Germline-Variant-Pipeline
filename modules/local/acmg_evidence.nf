process ACMG_EVIDENCE {

    tag "${meta.id}"

    conda "${projectDir}/envs/acmg_support.yml"

    publishDir "${params.outdir}/acmg_support",
        mode: 'copy',
        overwrite: true,
        pattern: "*.acmg_evidence.tsv"

    publishDir "${params.outdir}/acmg_support",
        mode: 'copy',
        overwrite: true,
        pattern: "*.acmg_evidence_summary.json"

    input:
    tuple val(meta), path(prioritized_tsv)

    output:
    tuple val(meta),
          path("${meta.id}.acmg_evidence.tsv"),
          emit: evidence_tsv

    tuple val(meta),
          path("${meta.id}.acmg_evidence_summary.json"),
          emit: evidence_summary

    script:
    """
    python ${params.acmg_evidence_script} \
      --input ${prioritized_tsv} \
      --output-tsv ${meta.id}.acmg_evidence.tsv \
      --output-json ${meta.id}.acmg_evidence_summary.json
    """
}
