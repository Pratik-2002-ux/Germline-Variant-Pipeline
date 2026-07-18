nextflow.enable.dsl = 2

include { FASTQC_RAW     } from './modules/local/fastqc_raw'
include { FASTP          } from './modules/local/fastp'
include { FASTQC_TRIMMED } from './modules/local/fastqc_trimmed'
include { MULTIQC        } from './modules/local/multiqc'

workflow {

    if (!params.input) {
        error """
        Missing input samplesheet.

        Usage:
        nextflow run main.nf --input samplesheet.csv
        """
    }

    /*
     * Read the CSV samplesheet.
     *
     * Required columns:
     * sample,fastq_1,fastq_2
     */
    samples_ch = Channel
        .fromPath(params.input, checkIfExists: true)
        .splitCsv(header: true)
        .map { row ->

            if (!row.sample) {
                error "Missing sample name in samplesheet"
            }

            if (!row.fastq_1 || !row.fastq_2) {
                error "Missing paired FASTQ files for sample: ${row.sample}"
            }

            def meta = [
                id: row.sample.toString()
            ]

            def reads = [
                file(row.fastq_1, checkIfExists: true),
                file(row.fastq_2, checkIfExists: true)
            ]

            tuple(meta, reads)
        }

    /*
     * Raw read quality control
     */
    FASTQC_RAW(samples_ch)

    /*
     * Adapter trimming and quality filtering
     */
    FASTP(samples_ch)

    /*
     * Quality control after trimming
     */
    FASTQC_TRIMMED(FASTP.out.reads)

    /*
     * Gather all QC reports for MultiQC
     */
    multiqc_input_ch = FASTQC_RAW.out.zip
        .mix(FASTP.out.json)
        .mix(FASTP.out.log)
        .mix(FASTQC_TRIMMED.out.zip)
        .collect()

    MULTIQC(multiqc_input_ch)
}
