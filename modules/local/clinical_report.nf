process CLINICAL_REPORT {

    tag "${meta.id}"

    conda "${projectDir}/envs/acmg_support.yml"

    publishDir "${params.outdir}/clinical_report",
        mode: 'copy',
        overwrite: true,
        pattern: "*.clinical_report.html"

    publishDir "${params.outdir}/clinical_report",
        mode: 'copy',
        overwrite: true,
        pattern: "*.clinical_report_summary.json"

    input:
    tuple val(meta),
          path(evidence_tsv),
          path(evidence_summary)

    output:
    tuple val(meta),
          path("${meta.id}.clinical_report.html"),
          emit: report_html

    tuple val(meta),
          path("${meta.id}.clinical_report_summary.json"),
          emit: report_summary

    script:
    """
    python ${params.clinical_report_script} \
      --sample-id '${meta.id}' \
      --evidence-tsv ${evidence_tsv} \
      --evidence-summary ${evidence_summary} \
      --output-html ${meta.id}.clinical_report.html \
      --output-json ${meta.id}.clinical_report_summary.json
    """
}
