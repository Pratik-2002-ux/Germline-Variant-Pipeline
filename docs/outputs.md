# Pipeline Outputs

## Overview

The pipeline writes final and intermediate files to the `results/` directory. Each analysis stage has its own subdirectory.

## Directory structure

```text
results/
├── fastqc/
│   ├── raw/
│   └── trimmed/
├── fastp/
├── alignment/
├── bam_qc/
├── variants/
│   ├── raw/
│   ├── gvcf/
│   └── filtered/
├── annotation/
├── evidence_prioritization/
├── prioritized_clinical_report/
├── benchmarking/
├── multiqc/
└── pipeline_info/
```

## FastQC outputs

Location:

```text
results/fastqc/raw/
results/fastqc/trimmed/
```

Typical files:

- FastQC HTML reports
- FastQC ZIP archives
- Raw and trimmed read-quality summaries

## fastp outputs

Location:

```text
results/fastp/
```

Typical files:

- Trimmed R1 FASTQ
- Trimmed R2 FASTQ
- fastp HTML report
- fastp JSON report

## Alignment outputs

Location:

```text
results/alignment/
```

Typical files:

- Sorted BAM
- BAM index
- Alignment summary
- Read-group metadata

## BAM quality-control outputs

Location:

```text
results/bam_qc/
```

Typical files:

- SAMtools flagstat
- SAMtools stats
- SAMtools idxstats
- mosdepth summary
- Coverage distribution files

## Variant calling and filtering

Location:

```text
results/variants/
```

Possible subdirectories:

```text
results/variants/raw/
results/variants/gvcf/
results/variants/filtered/
```

Typical files:

- Raw VCF or gVCF
- Filtered VCF
- Compressed VCF files
- Tabix indexes
- Variant statistics

## Variant annotation

Location:

```text
results/annotation/
```

Typical files:

- Annotated VCF
- Tab-separated annotation table
- Gene-level annotations
- Consequence-level annotations

## Evidence prioritization

Location:

```text
results/evidence_prioritization/
```

Key files:

- `HG001.prioritized_findings.tsv`
- `HG001.prioritized_findings.json`
- `HG001.gene_summary.tsv`
- `HG001.prioritization_summary.json`

### Priority categories

- `HIGH_REVIEW_PRIORITY`
- `MODERATE_REVIEW_PRIORITY`
- `TECHNICAL_REVIEW_REQUIRED`
- `LOW_REVIEW_PRIORITY`
- `BACKGROUND`

### Gene-summary schema

```text
gene
variant_count
high_priority_count
moderate_priority_count
technical_review_count
low_priority_count
background_count
top_priority_score
candidate_evidence
```

For each gene, this invariant must hold:

```text
variant_count =
    high_priority_count
  + moderate_priority_count
  + technical_review_count
  + low_priority_count
  + background_count
```

## Prioritized clinical report

Location:

```text
results/prioritized_clinical_report/
```

Key files:

- `HG001.prioritized_clinical_report.html`
- `HG001.prioritized_clinical_report.json`

The HTML report contains:

- Executive summary
- Priority-category counts
- Highest-priority findings
- Technical-review variants
- Gene-level summary
- Candidate-evidence flags
- Methodology and limitations

## GIAB benchmarking

Location:

```text
results/benchmarking/
```

Possible outputs include:

- True positives
- False positives
- False negatives
- Precision
- Recall
- F1 score
- Genotype concordance
- Benchmarking summary

## MultiQC

Location:

```text
results/multiqc/
```

Typical files:

- MultiQC HTML report
- MultiQC data directory
- Aggregated quality-control metrics

## Pipeline execution metadata

Location:

```text
results/pipeline_info/
```

Outputs may include:

- Nextflow execution report
- Timeline
- Workflow DAG
- Trace file
- Software versions
- Run parameters

## Output validation

Run the validator after pipeline completion:

```bash
python tests/validate_v1_outputs.py \
  --results-dir results \
  --sample-id HG001
```

Successful validation should return:

```text
v1.0 output validation PASSED
```

## Interpretation limitation

Pipeline priority scores and candidate-evidence flags support manual review only. They must not be treated as automated clinical classifications, diagnoses, or medical recommendations.
