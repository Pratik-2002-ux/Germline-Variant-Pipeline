process EVIDENCE_PRIORITIZATION {

    tag "${meta.id}"

    publishDir "${params.outdir}/evidence_prioritization",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta),
          path(evidence_tsv),
          path(evidence_summary)

    output:
    tuple val(meta),
          path("${meta.id}.prioritized_findings.tsv"),
          emit: prioritized_findings

    tuple val(meta),
          path("${meta.id}.prioritized_findings.json"),
          emit: prioritized_json

    tuple val(meta),
          path("${meta.id}.gene_summary.tsv"),
          emit: gene_summary

    tuple val(meta),
          path("${meta.id}.prioritization_summary.json"),
          emit: prioritization_summary

    script:
    """
    # schema-v0.8.1-technical-review-count
    python ${params.evidence_prioritization_script} \
      --sample-id '${meta.id}' \
      --evidence-tsv '${evidence_tsv}' \
      --evidence-summary '${evidence_summary}' \
      --output-tsv '${meta.id}.prioritized_findings.tsv' \
      --output-json '${meta.id}.prioritized_findings.json' \
      --gene-summary-tsv '${meta.id}.gene_summary.tsv' \
      --summary-json '${meta.id}.prioritization_summary.json'
    """
}
