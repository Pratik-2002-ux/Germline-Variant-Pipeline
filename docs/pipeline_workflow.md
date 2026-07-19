# Pipeline Workflow

## Overview

This pipeline implements a reproducible germline short-variant analysis workflow for paired-end human sequencing data. It covers the main stages from raw read quality control to evidence-aware clinical reporting.

## Workflow stages

1. Raw read quality control
2. Adapter and quality trimming
3. Post-trimming quality control
4. Reference genome alignment
5. BAM sorting and indexing
6. Alignment and coverage quality assessment
7. Variant calling
8. Variant filtering
9. Variant annotation
10. Evidence-aware variant prioritization
11. Prioritized clinical reporting
12. GIAB benchmarking
13. MultiQC aggregation

## Simplified data flow

```text
FASTQ R1 + FASTQ R2
        |
        v
Raw FastQC -> fastp -> Trimmed FastQC
        |
        v
BWA Alignment -> Sorted BAM
        |
        +--> BAM QC / mosdepth
        |
        v
GATK Variant Calling
        |
        v
Variant Filtering
        |
        v
Variant Annotation
        |
        v
Evidence Prioritization
        |
        v
Clinical HTML + JSON Report
        |
        +--> GIAB Benchmarking
        |
        v
MultiQC Report
```

## Key pipeline components

### Nextflow

The workflow is orchestrated using Nextflow. Each major step is implemented as a modular process under `modules/local/`.

### Python reporting scripts

Python scripts under `scripts/` perform structured evidence prioritization, summary generation, and HTML/JSON reporting.

### Results directory

Pipeline outputs are published to the `results/` directory. Each analysis stage has its own subdirectory.

## Current validated demonstration

The current demonstration workflow uses HG001/NA12878 chromosome 20 data aligned to GRCh38.

## Validation philosophy

The pipeline separates technical analysis from clinical interpretation. Priority scores are intended to support manual review and must not be treated as standalone clinical classifications.
