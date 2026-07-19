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
include { HAPLOTYPECALLER }             from './modules/local/haplotypecaller'
include { GENOTYPE_GVCFS }              from './modules/local/genotype_gvcfs'
include { BCFTOOLS_NORM }               from './modules/local/bcftools_norm'
include { SELECT_SNPS }                 from './modules/local/select_snps'
include { SELECT_INDELS }               from './modules/local/select_indels'
include { FILTER_SNPS }                 from './modules/local/filter_snps'
include { FILTER_INDELS }               from './modules/local/filter_indels'
include { MERGE_FILTERED_VARIANTS }     from './modules/local/merge_filtered_variants'
include { EXTRACT_PASS_VARIANTS }       from './modules/local/extract_pass_variants'
include { SNPEFF_ANNOTATE }       from './modules/local/snpeff_annotate'
include { CLINVAR_ANNOTATE }      from './modules/local/clinvar_annotate'
include { VARIANT_PRIORITIZATION } from './modules/local/variant_prioritization'
include { ACMG_EVIDENCE } from './modules/local/acmg_evidence'
include { CLINICAL_REPORT } from './modules/local/clinical_report'
include { EVIDENCE_PRIORITIZATION } from './modules/local/evidence_prioritization'
include { PRIORITIZED_CLINICAL_REPORT } from './modules/local/prioritized_clinical_report'
include { BCFTOOLS_STATS }              from './modules/local/bcftools_stats'
include { GATK_VARIANT_EVAL }           from './modules/local/gatk_variant_eval'
include { VARIANT_SUMMARY }             from './modules/local/variant_summary'

workflow {
    def run_variant_calling = params.run_variant_calling.toString().toBoolean()
    def run_variant_filtering = params.run_variant_filtering.toString().toBoolean()
    def run_variant_stats = params.run_variant_stats.toString().toBoolean()
    def run_annotation = params.run_annotation.toString().toBoolean()

    /*
     * v0.5 clinical annotation resources
     */
    clinvar_vcf_ch = Channel.value(
        file(params.clinvar_vcf, checkIfExists: true)
    )

    clinvar_index_ch = Channel.value(
        file(params.clinvar_index, checkIfExists: true)
    )

    prioritization_script_ch = Channel.value(
        file(params.prioritization_script, checkIfExists: true)
    )

    /*
     * Reference FASTA channel for GATK/Picard processes
     */
    reference_fasta_ch = Channel.value(
        file(params.reference, checkIfExists: true)
    )

    reference_fai_ch = Channel.value(
        file(params.reference_fai ?: "${params.reference}.fai", checkIfExists: true)
    )

    reference_dict_ch = Channel.value(
        file(params.reference_dict, checkIfExists: true)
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
     * Germline discovery asks which local haplotypes explain the reads, then
     * assigns diploid genotypes and normalizes calls against the reference.
     */
    if (run_variant_calling) {
        HAPLOTYPECALLER(
            MARKDUPLICATES.out.bam,
            reference_fasta_ch,
            reference_fai_ch,
            reference_dict_ch
        )

        GENOTYPE_GVCFS(
            HAPLOTYPECALLER.out.gvcf,
            reference_fasta_ch,
            reference_fai_ch,
            reference_dict_ch
        )

        BCFTOOLS_NORM(
            GENOTYPE_GVCFS.out.vcf,
            reference_fasta_ch,
            reference_fai_ch
        )

        if (run_variant_filtering) {
            SELECT_SNPS(BCFTOOLS_NORM.out.vcf)
            SELECT_INDELS(BCFTOOLS_NORM.out.vcf)

            FILTER_SNPS(
                SELECT_SNPS.out.vcf,
                reference_fasta_ch,
                reference_fai_ch,
                reference_dict_ch
            )
            FILTER_INDELS(
                SELECT_INDELS.out.vcf,
                reference_fasta_ch,
                reference_fai_ch,
                reference_dict_ch
            )

            filtered_types_ch = FILTER_SNPS.out.vcf.join(FILTER_INDELS.out.vcf)
            MERGE_FILTERED_VARIANTS(filtered_types_ch, reference_fai_ch)
            EXTRACT_PASS_VARIANTS(MERGE_FILTERED_VARIANTS.out.vcf)

            if (run_annotation) {
                SNPEFF_ANNOTATE(
                    EXTRACT_PASS_VARIANTS.out.vcf
                )

                CLINVAR_ANNOTATE(
                    SNPEFF_ANNOTATE.out.annotated_vcf,
                    clinvar_vcf_ch,
                    clinvar_index_ch
                )

                VARIANT_PRIORITIZATION(
                    CLINVAR_ANNOTATE.out.vcf,
                    prioritization_script_ch
                )

                ACMG_EVIDENCE(
                    VARIANT_PRIORITIZATION.out.prioritized_variants
                )

                acmg_evidence_joined_ch = ACMG_EVIDENCE.out.evidence_tsv
                    .join(ACMG_EVIDENCE.out.evidence_summary)

                EVIDENCE_PRIORITIZATION(acmg_evidence_joined_ch)

                prioritized_report_input_ch =
                    EVIDENCE_PRIORITIZATION.out.prioritized_findings
                        .join(
                            EVIDENCE_PRIORITIZATION.out.prioritized_json
                        )
                        .join(
                            EVIDENCE_PRIORITIZATION.out.gene_summary
                        )
                        .join(
                            EVIDENCE_PRIORITIZATION.out.prioritization_summary
                        )

                PRIORITIZED_CLINICAL_REPORT(
                    prioritized_report_input_ch
                )

                CLINICAL_REPORT(acmg_evidence_joined_ch)
            }

            if (run_variant_stats) {
                BCFTOOLS_STATS(EXTRACT_PASS_VARIANTS.out.vcf)
                GATK_VARIANT_EVAL(
                    EXTRACT_PASS_VARIANTS.out.vcf,
                    reference_fasta_ch,
                    reference_fai_ch,
                    reference_dict_ch
                )

                summary_input_ch = GENOTYPE_GVCFS.out.vcf
                    .join(BCFTOOLS_NORM.out.vcf)
                    .join(MERGE_FILTERED_VARIANTS.out.vcf)
                    .join(EXTRACT_PASS_VARIANTS.out.vcf)
                    .join(BCFTOOLS_STATS.out.stats)
                VARIANT_SUMMARY(summary_input_ch)
            }
        }
    }

    /*
     * Collect QC outputs for MultiQC
     */
    multiqc_files_ch = FASTQC_RAW.out.zip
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
    if (run_variant_calling && run_variant_filtering && run_variant_stats) {
        multiqc_files_ch = multiqc_files_ch
            .mix(BCFTOOLS_STATS.out.stats.map { meta, stats -> stats })
            .mix(GATK_VARIANT_EVAL.out.report.map { meta, report -> report })
    }

    MULTIQC(multiqc_files_ch.collect())
}
