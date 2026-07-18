nextflow.enable.dsl = 2

include { FASTQC_RAW        } from './modules/local/fastqc_raw'
include { FASTP             } from './modules/local/fastp'
include { FASTQC_TRIMMED    } from './modules/local/fastqc_trimmed'
include { BWA_MEM_SORT      } from './modules/local/bwa_mem_sort'
include { SAMTOOLS_FLAGSTAT } from './modules/local/samtools_flagstat'
include { SAMTOOLS_STATS    } from './modules/local/samtools_stats'
include { SAMTOOLS_IDXSTATS } from './modules/local/samtools_idxstats'
include { MOSDEPTH          } from './modules/local/mosdepth'
include { MULTIQC           } from './modules/local/multiqc'
include { MARKDUPLICATES }              from './modules/local/markduplicates'
include { COLLECT_ALIGNMENT_METRICS }   from './modules/local/collect_alignment_metrics'
include { COLLECT_INSERT_SIZE_METRICS } from './modules/local/collect_insert_size_metrics'
include { SAMTOOLS_FLAGSTAT_DEDUP }     from './modules/local/samtools_flagstat_dedup'

workflow {

    /*
     * Reference FASTA channel for GATK/Picard processes
     */
    reference_fasta_ch = Channel.value(
        file(params.reference, checkIfExists: true)
    )


    /*
     * Validate required parameters
     */
    if (!params.input) {
        error """
        Missing input samplesheet.

        Usage:
        nextflow run main.nf \
            --input tests/test_samplesheet.csv \
            -resume
        """
    }

    if (!params.reference) {
        error "Missing reference FASTA: use --reference /path/to/reference.fna"
    }

    /*
     * Read samplesheet
     */
    samples_ch = Channel
        .fromPath(params.input, checkIfExists: true)
        .splitCsv(header: true)
        .map { row ->

            if (!row.sample) {
                error "Missing sample name in samplesheet"
            }

            if (!row.fastq_1 || !row.fastq_2) {
                error "Missing paired FASTQ paths for sample: ${row.sample}"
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
     * Stage reference FASTA and BWA index files.
     *
     * This collects:
     * reference.fna
     * reference.fna.amb
     * reference.fna.ann
     * reference.fna.bwt
     * reference.fna.pac
     * reference.fna.sa
     * reference.fna.fai
     */
    reference_bundle_ch = Channel
        .fromPath("${params.reference}*", checkIfExists: true)
        .collect()

    /*
     * Raw-read quality control
     */
    FASTQC_RAW(samples_ch)

    /*
     * Adapter and quality trimming
     */
    FASTP(samples_ch)

    /*
     * Post-trimming quality control
     */
    FASTQC_TRIMMED(FASTP.out.reads)

    /*
     * Alignment, coordinate sorting and BAM indexing
     */
    BWA_MEM_SORT(
        FASTP.out.reads,
        reference_bundle_ch
    )

    /*
     * BAM quality-control processes
     */
    SAMTOOLS_FLAGSTAT(BWA_MEM_SORT.out.bam)
    SAMTOOLS_STATS(BWA_MEM_SORT.out.bam)
    SAMTOOLS_IDXSTATS(BWA_MEM_SORT.out.bam)
    MOSDEPTH(BWA_MEM_SORT.out.bam)

    /*
     * Duplicate marking and post-duplicate BAM QC
     */
    MARKDUPLICATES(BWA_MEM_SORT.out.bam)

    COLLECT_ALIGNMENT_METRICS(
        MARKDUPLICATES.out.bam,
        reference_fasta_ch
    )

    COLLECT_INSERT_SIZE_METRICS(
        MARKDUPLICATES.out.bam
    )

    SAMTOOLS_FLAGSTAT_DEDUP(
        MARKDUPLICATES.out.bam
    )

    /*
     * Collect QC outputs for MultiQC
     */
    multiqc_input_ch = FASTQC_RAW.out.zip
        .mix(FASTP.out.json)
        .mix(FASTP.out.log)
        .mix(FASTQC_TRIMMED.out.zip)
        .mix(BWA_MEM_SORT.out.log)
        .mix(SAMTOOLS_FLAGSTAT.out.report)
        .mix(SAMTOOLS_STATS.out.report)
        .mix(SAMTOOLS_IDXSTATS.out.report)
        .mix(MOSDEPTH.out.summary)
        .mix(MOSDEPTH.out.global_distribution)
        .mix(
            MARKDUPLICATES.out.metrics.map { meta, metrics ->
                metrics
            }
        )
        .mix(
            COLLECT_ALIGNMENT_METRICS.out.metrics.map { meta, metrics ->
                metrics
            }
        )
        .mix(
            COLLECT_INSERT_SIZE_METRICS.out.metrics.flatMap {
                meta, metrics, histogram ->
                    [metrics, histogram]
            }
        )
        .mix(
            SAMTOOLS_FLAGSTAT_DEDUP.out.flagstat.map {
                meta, flagstat ->
                    flagstat
            }
        )
        .collect()

    MULTIQC(multiqc_input_ch)
}
