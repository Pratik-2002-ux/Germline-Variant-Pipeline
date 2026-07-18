process MULTIQC {

    label 'process_low'

    publishDir "${params.outdir}/multiqc",
        mode: 'copy',
        overwrite: true

    input:
    path qc_files, stageAs: 'qc_files/*'

    output:
    path "multiqc_report.html",      emit: report
    path "multiqc_report_data",      emit: data

    script:
    """
    multiqc \
        qc_files \
        --force \
        --filename multiqc_report.html \
        --outdir .
    """
}
