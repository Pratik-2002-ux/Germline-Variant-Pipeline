process PRIORITIZED_CLINICAL_REPORT {

    tag "${meta.id}"

    publishDir "${params.outdir}/prioritized_clinical_report",
        mode: 'copy',
        overwrite: true

    input:
    tuple val(meta),
          path(prioritized_tsv),
          path(prioritized_json),
          path(gene_summary),
          path(prioritization_summary)

    output:
    tuple val(meta),
          path("${meta.id}.prioritized_clinical_report.html"),
          emit: html_report

    tuple val(meta),
          path("${meta.id}.prioritized_clinical_report.json"),
          emit: json_report

    script:
    """
    python ${params.prioritized_clinical_report_script} \
      --sample-id '${meta.id}' \
      --prioritized-tsv '${prioritized_tsv}' \
      --prioritized-json '${prioritized_json}' \
      --gene-summary '${gene_summary}' \
      --prioritization-summary '${prioritization_summary}' \
      --output-html '${meta.id}.prioritized_clinical_report.html' \
      --output-json '${meta.id}.prioritized_clinical_report.json'
    """
}
