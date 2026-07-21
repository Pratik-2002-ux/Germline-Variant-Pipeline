<div align="center">

# Germline Variant Calling Pipeline

### Reproducible Nextflow DSL2 workflow for germline variant discovery, functional annotation, benchmarking, and visualization using the Genome in a Bottle (GIAB) HG001 (NA12878) reference sample on the GRCh38 human reference genome.

<p align="center">

![CI](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Nextflow](https://img.shields.io/badge/Nextflow-DSL2-brightgreen)
![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux-lightgrey.svg)

</p>

**Author:** Pratik Ramchandra Chaudhari  
**Degree:** M.Tech Biomedical Engineering  
**Institute:** National Institute of Technology Rourkela

**Research Areas**

Computational Genomics • Bioinformatics • Nextflow • Variant Calling • Computational Biology • Reproducible Research

</div>

---




# Overview

This repository contains a reproducible **Nextflow DSL2** workflow for germline variant discovery from paired-end whole genome sequencing (WGS) data. The pipeline integrates widely adopted bioinformatics tools into a modular and reproducible framework that performs quality control, read preprocessing, alignment, variant calling, functional annotation, coverage analysis, benchmarking, and visualization.

The workflow has been implemented using the **Genome in a Bottle (GIAB) HG001 (NA12878)** reference sample aligned to the **GRCh38 No-ALT Analysis Set** human reference genome. The project emphasizes reproducibility, modular pipeline design, and established computational genomics practices while remaining suitable for execution on standard workstation hardware using a demonstration dataset.

The pipeline was developed as a research and portfolio project to demonstrate practical experience with modern NGS workflow development, workflow management systems, and open-source bioinformatics software.

---

# Key Highlights

- Reproducible workflow implemented using **Nextflow DSL2**
- Modular pipeline architecture
- Automated quality control and reporting
- Read trimming and preprocessing
- Sequence alignment using BWA-MEM 
- Germline variant calling using GATK HaplotypeCaller, GenotypeGVCFs, and VariantFiltrationq
- Variant normalization and functional consequence annotation
- Coverage analysis using mosdepth
- Benchmarking against the GIAB truth set using hap.py
- Manual inspection of variants using Integrative Genomics Viewer (IGV)
- Suitable for research, education, and workflow development

---

# Workflow Summary

```text
Paired-End FASTQ
        │
        ▼
     FastQC
        │
        ▼
      fastp
        │
        ▼
  Post-trim FastQC
        │
        ▼
     MultiQC
        │
        ▼
     BWA-MEM
        │
        ▼
SAMtools Sort & Index
        │
        ▼
Sorted and indexed BAM
        │
        ▼
GATK HaplotypeCaller
        │
        ▼
 GenotypeGVCFs
        │
        ▼
VariantFiltration
        │
        ▼
bcftools norm
        │
        ▼
 bcftools csq
        │
        ▼
   mosdepth
        │
        ▼
    hap.py
        │
        ▼
      IGV
```

---

# Repository Goals

The primary objectives of this project are:

- Build a reproducible germline variant calling workflow using modern workflow management practices.
- Integrate widely adopted open-source bioinformatics software into a single automated pipeline.
- Demonstrate end-to-end NGS analysis from raw sequencing reads to annotated variants.
- Benchmark identified variants against a validated reference truth set.
- Generate standardized quality-control reports and analysis outputs.
- Provide a maintainable foundation for future expansion into advanced genomic analyses.

---

# Table of Contents

- [Overview](#overview)
- [Key Highlights](#key-highlights)
- [Workflow Summary](#workflow-summary)
- [Features](#features)
- [Pipeline Workflow](#pipeline-workflow)
- [Repository Structure](#repository-structure)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Input Data](#input-data)
- [Pipeline Outputs](#pipeline-outputs)
- [Example Results](#example-results)
- [Benchmarking](#benchmarking)
- [Software Stack](#software-stack)
- [Applications](#applications)
- [Future Roadmap](#future-roadmap)
- [Citation](#citation)
- [License](#license)
- [Author](#author)

# Features

The Germline Variant Calling Pipeline is designed as a modular, reproducible, and extensible workflow for identifying germline variants from paired-end whole genome sequencing (WGS) data. Built using **Nextflow DSL2**, the pipeline integrates widely adopted bioinformatics software into a unified framework while maintaining reproducibility and scalability.

---

## Quality Control

Initial quality assessment is performed to evaluate sequencing read quality before and after preprocessing.

| Tool | Purpose |
|------|---------|
| **FastQC** | Generates per-sample sequencing quality reports |
| **fastp** | Adapter trimming, quality filtering, and read preprocessing |
| **FastQC (Post-trim)** | Confirms improvement in read quality after preprocessing |
| **MultiQC** | Aggregates quality reports into a single interactive report |

### Output

- Raw FastQC reports
- Trimmed FastQC reports
- MultiQC summary report

---

## Read Alignment

High-quality reads are aligned to the **GRCh38 No-ALT Analysis Set** reference genome.

| Tool | Purpose |
|------|---------|
| **BWA-MEM** | Alignment of paired-end sequencing reads |
| **SAMtools Sort** | Coordinate sorting of BAM files |
| **SAMtools Index** | Creation of BAM index for rapid genomic access |

### Output

- Coordinate-sorted BAM
- BAM index (.bai)

---

## Germline Variant Calling

Variants are identified using a single-sample GATK germline variant-calling workflow.

| Tool | Purpose |
|------|---------|
| **GATK HaplotypeCaller** | Generates genomic VCF (GVCF) |
| **GenotypeGVCFs** | Produces final genotype calls |
| **VariantFiltration** | Applies quality-based variant filtering |
| **bcftools norm** | Normalizes complex variant representations |

### Output

- Raw GVCF
- Raw VCF
- Filtered PASS VCF
- PASS-filtered VCF

---

## Functional Annotation

Predicted functional consequences are assigned to detected variants.

| Tool | Purpose |
|------|---------|
| **bcftools csq** | Functional consequence annotation using gene models |

### Output

- Functionally annotated VCF

---

## Coverage Analysis

Sequencing depth and genomic coverage statistics are calculated.

| Tool | Purpose |
|------|---------|
| **mosdepth** | Efficient genome-wide coverage calculation |

### Output

- Mean coverage
- Depth summary
- Coverage statistics

---

## Benchmarking

Pipeline performance is evaluated against a validated reference dataset.

| Tool | Purpose |
|------|---------|
| **hap.py** | Comparison with Genome in a Bottle (GIAB) truth variants |

### Output

- Benchmark summary
- Precision/Recall metrics
- Variant comparison reports

---

## Visualization

Detected variants can be manually inspected for validation.

| Tool | Purpose |
|------|---------|
| **Integrative Genomics Viewer (IGV)** | Visual inspection of aligned reads and detected variants |

---

# Pipeline Workflow

The pipeline follows a sequential modular architecture in which the output of each stage serves as the input for the subsequent stage.

```text
                    Raw FASTQ
                         │
                         ▼
                  Quality Control
                   (FastQC)
                         │
                         ▼
                 Read Preprocessing
                     (fastp)
                         │
                         ▼
               Post-trim Quality Check
                    (FastQC)
                         │
                         ▼
                Quality Report Summary
                     (MultiQC)
                         │
                         ▼
                 Genome Alignment
                    (BWA-MEM)
                         │
                         ▼
               BAM Sorting & Indexing
                    (SAMtools)
                         │
                         ▼
               Sorted and indexed BAM
                         │
                         ▼
              Germline Variant Calling
             (GATK HaplotypeCaller)
                         │
                         ▼
              Single-Sample Genotyping
               (GenotypeGVCFs)
                         │
                         ▼
                Variant Filtering
               (VariantFiltration)
                         │
                         ▼
             Variant Normalization
                (bcftools norm)
                         │
                         ▼
            Functional Annotation
                 (bcftools csq)
                         │
                         ▼
                Coverage Analysis
                   (mosdepth)
                         │
                         ▼
             GIAB Benchmarking
                    (hap.py)
                         │
                         ▼
             Variant Visualization
                     (IGV)
```

---

# Pipeline Design

The workflow has been implemented using **Nextflow DSL2**, enabling modular execution, reproducibility, and simplified workflow maintenance. Each analysis stage is encapsulated as an independent process, allowing individual modules to be updated or extended without affecting the overall pipeline.

The pipeline follows a logical progression from raw sequencing reads to biologically interpretable variants through standardized preprocessing, alignment, variant discovery, annotation, and validation. This modular design improves readability, facilitates debugging, and supports future enhancements.

---

# Technologies Used

| Category | Technology |
|-----------|------------|
| Workflow Manager | Nextflow DSL2 |
| Programming Language | Python 3.12 |
| Shell Scripting | Bash |
| Version Control | Git |
| Repository Hosting | GitHub |
| Quality Control | FastQC, fastp, MultiQC |
| Alignment | BWA-MEM |
| BAM Processing | SAMtools |
| Variant Calling | GATK |
| Variant Processing | bcftools |
| Coverage Analysis | mosdepth |
| Benchmarking | hap.py |
| Visualization | Integrative Genomics Viewer (IGV) |

---

# Pipeline Characteristics

- Reproducible Nextflow DSL2 workflow
- Modular pipeline architecture
- Automated quality assessment
- Standards-based germline variant calling
- Functional variant annotation
- Coverage estimation
- GIAB benchmarking
- standardized quality-control reports
- Manual variant inspection using IGV
- Extensible framework for future genomics analyses


# Repository Structure

The repository is organized to separate workflow logic, configuration, reference resources, input data, outputs, documentation, and validation assets.

```text
Germline-Variant-Pipeline/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── assets/
│
├── conf/
│
├── data/
│   ├── raw/
│   ├── reference/
│   └── truth_set/
│
├── docs/
│   ├── workflow.png
│   └── images/
│
├── envs/
│
├── logs/
│
├── modules/
│   └── local/
│
├── results/
│   ├── alignment/
│   ├── annotation/
│   ├── bam_qc/
│   │   └── mosdepth/
│   ├── benchmarking/
│   ├── fastp/
│   ├── fastqc/
│   │   ├── raw/
│   │   └── trimmed/
│   ├── multiqc/
│   ├── pipeline_info/
│   └── variants/
│       ├── filtered/
│       ├── gvcf/
│       └── raw/
│
├── scripts/
│
├── tests/
│   └── data/
│
├── .gitignore
├── CITATION.cff
├── LICENSE
├── README.md
├── main.nf
└── nextflow.config
```

## Directory Description

| Path | Description |
|------|-------------|
| `.github/workflows/` | GitHub Actions continuous integration workflow |
| `assets/` | Supporting project assets |
| `conf/` | Nextflow configuration profiles and workflow settings |
| `data/raw/` | Paired-end sequencing reads used as pipeline input |
| `data/reference/` | GRCh38 reference genome and associated index files |
| `data/truth_set/` | GIAB HG001 truth VCF and confident-region BED files |
| `docs/` | Workflow figures, screenshots, and project documentation |
| `envs/` | Software environment specifications |
| `logs/` | Pipeline execution and diagnostic logs |
| `modules/local/` | Local Nextflow DSL2 process modules |
| `results/alignment/` | Sorted BAM files and BAM indexes |
| `results/annotation/` | Functionally annotated variant files |
| `results/bam_qc/` | BAM quality-control and coverage outputs |
| `results/benchmarking/` | hap.py benchmarking results |
| `results/fastp/` | Trimmed reads and fastp reports |
| `results/fastqc/raw/` | FastQC reports for raw sequencing reads |
| `results/fastqc/trimmed/` | FastQC reports for trimmed sequencing reads |
| `results/multiqc/` | Aggregated MultiQC report |
| `results/pipeline_info/` | Nextflow reports, traces, timelines, and execution metadata |
| `results/variants/gvcf/` | GVCF files generated by HaplotypeCaller |
| `results/variants/raw/` | Unfiltered genotype VCF files |
| `results/variants/filtered/` | Filtered and Pass-only VCF files |
| `scripts/` | Helper scripts used for setup, validation, or reporting |
| `tests/data/` | Small test inputs used for workflow validation |
| `main.nf` | Main Nextflow DSL2 workflow |
| `nextflow.config` | Pipeline parameters, process settings, and execution configuration |
| `CITATION.cff` | Citation metadata for the repository |
| `LICENSE` | MIT License |

---

# Software Requirements

The pipeline requires a Unix-like command-line environment with Java and Nextflow. It was developed and tested on macOS ARM64 and is structured for use on compatible Linux environments.

## Core Requirements

| Requirement | Purpose |
|-------------|---------|
| OpenJDK 25 | Version used for development and testing|
| Nextflow 26.04.4 | Workflow orchestration |
| Conda or Mamba | Bioinformatics software environment management |
| Git 2.50.1 | Repository cloning and version control |
| Bash | Command-line execution and helper scripts |

## Bioinformatics Dependencies

| Software | Version | Function |
|----------|---------|----------|
| FastQC | 0.12.1 | Sequencing-read quality assessment |
| fastp | 1.0.1 | Adapter trimming and quality filtering |
| MultiQC | 1.33 | Aggregation of quality-control reports |
| BWA | 0.7.19 | Read alignment to the reference genome |
| SAMtools | 1.23.1 | BAM sorting, indexing, and inspection |
| GATK | 4.6.2.0 | Germline variant calling and filtration |
| bcftools | 1.23.1 | Variant normalization and annotation |
| mosdepth | 0.3.14 | Coverage and sequencing-depth analysis |
| hap.py | Environment-dependent | GIAB variant benchmarking |
| IGV | 2.19 | Manual visualization of alignments and variants |

---

# Environment Setup

## Clone the Repository

```bash
git clone https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline.git
cd Germline-Variant-Pipeline
```

## Verify Java

```bash
java -version
```

The pipeline was developed and tested using OpenJDK 25.

## Verify Nextflow

```bash
nextflow -version
```

The tested Nextflow version is:

```text
Nextflow 26.04.4
```

## Verify Core Tools

```bash
fastqc --version
fastp --version
multiqc --version
bwa 2>&1 | head
samtools --version
gatk --version
bcftools --version
mosdepth --version
```

Tool versions may differ slightly across compatible environments. For reproducible analysis, use the versions documented in this repository whenever possible.

---

# Input Data

The demonstration workflow uses the **Genome in a Bottle HG001 sample**, also known as **NA12878**, with the **GRCh38 No-ALT Analysis Set** reference genome.

## Required Inputs

| Input | Description |
|------|-------------|
| Read 1 FASTQ | Forward paired-end sequencing reads |
| Read 2 FASTQ | Reverse paired-end sequencing reads |
| Reference FASTA | GRCh38 No-ALT Analysis Set |
| FASTA index | SAMtools `.fai` reference index |
| Sequence dictionary | GATK-compatible `.dict` file |
| BWA index | BWA reference index files |
| Gene annotation | Annotation file used by `bcftools csq` |
| GIAB truth VCF | High-confidence HG001 reference variants |
| GIAB confident BED | High-confidence genomic benchmarking regions |

## Demonstration Sample

| Property | Value |
|----------|-------|
| Sample ID | HG001 |
| Common name | NA12878 |
| Sequencing type | Paired-end whole-genome sequencing |
| Reference assembly | GRCh38 |
| Reference configuration | No-ALT Analysis Set |
| Demonstration region | Chromosome 20 |
| Dataset scale | Intentionally downsampled for laptop execution |

---

# Recommended Input Layout

```text
data/
├── raw/
│   ├── HG001_R1.fastq.gz
│   └── HG001_R2.fastq.gz
│
├── reference/
│   ├── GRCh38_no_alt_analysis_set.fna
│   ├── GRCh38_no_alt_analysis_set.fna.fai
│   ├── GRCh38_no_alt_analysis_set.dict
│   ├── GRCh38_no_alt_analysis_set.fna.amb
│   ├── GRCh38_no_alt_analysis_set.fna.ann
│   ├── GRCh38_no_alt_analysis_set.fna.bwt
│   ├── GRCh38_no_alt_analysis_set.fna.pac
│   └── GRCh38_no_alt_analysis_set.fna.sa
│
└── truth_set/
    ├── HG001_GRCh38_chr20.vcf.gz
    ├── HG001_GRCh38_chr20.vcf.gz.tbi
    └── HG001_GRCh38_chr20_confident_regions.bed
```

Actual filenames may differ from the examples above. Paths should match the values defined in `nextflow.config` or supplied through pipeline parameters.

---

# Reference Genome Preparation

The GRCh38 reference must be indexed before alignment and variant calling.

## Create the FASTA Index

```bash
samtools faidx data/reference/GRCh38_no_alt_analysis_set.fna
```

## Create the GATK Sequence Dictionary

```bash
gatk CreateSequenceDictionary \
    -R data/reference/GRCh38_no_alt_analysis_set.fna \
    -O data/reference/GRCh38_no_alt_analysis_set.dict
```

## Create the BWA Index

```bash
bwa index data/reference/GRCh38_no_alt_analysis_set.fna
```

These commands generate the reference assets required by BWA-MEM, SAMtools, and GATK.

---

# GIAB Truth Set

Benchmarking requires a truth-set VCF and a BED file defining high-confidence genomic regions for HG001.

The pipeline uses:

- GIAB HG001 small-variant truth calls
- GRCh38-compatible truth data
- High-confidence genomic regions
- Chromosome 20 subset for the laptop-scale demonstration

Both the truth VCF and BED file must use the same reference assembly and chromosome naming convention as the pipeline output.

For example, all files should consistently use:

```text
chr20
```

rather than mixing:

```text
chr20
```

and:

```text
20
```

Inconsistent chromosome naming can produce empty benchmark comparisons or reference-mismatch errors.

---

# Input Validation

Before running the workflow, confirm that all required files are available.

```bash
ls -lh data/raw/
ls -lh data/reference/
ls -lh data/truth_set/
```

Check compressed FASTQ integrity:

```bash
gzip -t data/raw/HG001_R1.fastq.gz
gzip -t data/raw/HG001_R2.fastq.gz
```

Inspect the first FASTQ record:

```bash
gzip -dc data/raw/HG001_R1.fastq.gz | head -4
gzip -dc data/raw/HG001_R2.fastq.gz | head -4
```

Confirm the reference contig:

```bash
grep -w "chr20" data/reference/GRCh38_no_alt_analysis_set.fna.fai
```

Confirm that the truth VCF is indexed:

```bash
bcftools index -s data/truth_set/HG001_GRCh38_chr20.vcf.gz | head
```

Confirm that truth-set contigs match the reference:

```bash
bcftools query -f '%CHROM\n' \
    data/truth_set/HG001_GRCh38_chr20.vcf.gz \
    | sort -u
```

---

# Configuration

Pipeline paths, parameters, and execution settings are maintained in:

```text
nextflow.config
```

Before execution, verify that the configuration points to the correct:

- paired-end FASTQ files
- reference FASTA
- reference indexes
- sequence dictionary
- gene annotation file
- GIAB truth VCF
- GIAB confident-region BED file
- output directory

Configuration-driven execution keeps the workflow reproducible and avoids hard-coded paths within individual analysis processes.

# Installation

This section describes how to install and execute the Germline Variant Calling Pipeline on a Unix-like operating system.

The pipeline was developed and tested on **macOS (Apple Silicon)** using **Nextflow DSL2**, but the workflow is portable to Linux environments with compatible software versions.

---

## Prerequisites

Ensure that the following software is installed before running the pipeline.

| Software | Tested Version |
|-----------|---------------:|
| Openjdk | 17.0.18 LTS |
| Nextflow | 26.04.4 |
| Git | Latest |
| Conda / Mamba | Recommended |
| Bash | 5+ |

The following bioinformatics tools should also be available within the execution environment.

- FastQC
- fastp
- MultiQC
- BWA
- SAMtools
- GATK
- bcftools
- mosdepth
- hap.py
- IGV (optional for visualization)

---

# Clone the Repository

Clone the repository from GitHub.

```bash
git clone https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline.git

cd Germline-Variant-Pipeline
```

---

# Verify Installation

Check that Java is installed.

```bash
java -version
```

Example

```text
openjdk 25
```

Verify Nextflow.

```bash
nextflow -version
```

Expected

```text
nextflow version 26.04.4
```

---

# Verify Bioinformatics Tools

Run the following commands.

```bash
fastqc --version

fastp --version

multiqc --version

bwa 2>&1 | head

samtools --version

gatk --version

bcftools --version

mosdepth --version
```

Each command should return the installed version without errors.

---

# Prepare Input Data

Organize the input files inside the repository.

```text
data/

├── raw/

│   ├── HG001_R1.fastq.gz

│   └── HG001_R2.fastq.gz

├── reference/

│   ├── GRCh38_no_alt_analysis_set.fna

│   ├── GRCh38_no_alt_analysis_set.dict

│   ├── GRCh38_no_alt_analysis_set.fna.fai

│   └── BWA index files

└── truth_set/

    ├── HG001_truth.vcf.gz

    ├── HG001_truth.vcf.gz.tbi

    └── confident_regions.bed
```

---

# Validate Input Files

Confirm that all required files exist.

```bash
ls data/raw/

ls data/reference/

ls data/truth_set/
```

Verify compressed FASTQ files.

```bash
gzip -t data/raw/HG001_R1.fastq.gz

gzip -t data/raw/HG001_R2.fastq.gz
```

Preview the first sequencing record.

```bash
gzip -dc data/raw/HG001_R1.fastq.gz | head -4

gzip -dc data/raw/HG001_R2.fastq.gz | head -4
```

---

# Running the Pipeline

Execute the complete workflow.

```bash
nextflow run main.nf
```

Nextflow will automatically execute each module in sequence.

1. FastQC

2. fastp

3. FastQC

4. MultiQC

5. BWA-MEM

6. SAMtools

7. GATK HaplotypeCaller

8. GenotypeGVCFs

9. VariantFiltration

10. bcftools norm

11. bcftools csq

12. mosdepth

13. hap.py

---

# Monitoring Pipeline Progress

Nextflow displays live execution status.

Typical output resembles:

```text
executor > local

[12/12] process > HaplotypeCaller

completed at 100%
```

Pipeline metadata is automatically generated inside

```text
results/pipeline_info/
```

including

- execution timeline

- execution trace

- workflow report

- execution log

These reports assist in reproducibility and performance analysis.

---

# Expected Output Structure

Upon successful completion, the results directory will resemble the following.

```text
results/

├── alignment/

├── annotation/

├── bam_qc/

│   └── mosdepth/

├── benchmarking/

├── fastp/

├── fastqc/

│   ├── raw/

│   └── trimmed/

├── multiqc/

├── pipeline_info/

└── variants/

    ├── filtered/

    ├── gvcf/

    └── raw/
```

---

# Primary Output Files

| Category | Output |
|-----------|---------|
| Quality Control | FastQC reports |
| Quality Summary | MultiQC report |
| Alignment | Sorted BAM |
| Alignment Index | BAM (.bai) |
| Variant Calling | GVCF |
| Genotyping | VCF |
| Filtering | PASS VCF |
| PASS variant extraction | PASS-filtered VCF |
| Annotation | Annotated VCF |
| Coverage | mosdepth summary |
| Benchmarking | hap.py reports |

---

# Workflow Completion

A successful workflow produces outputs for each stage without process failures.

Final analysis products include

- Quality-control reports

- Sorted and indexed BAM files

- Germline variant calls

- Filtered variants

- Functionally annotated variants

- Coverage statistics

- GIAB benchmarking reports

- IGV-compatible alignment and variant files

---

# Troubleshooting

## Java Not Found

Verify Java installation.

```bash
java -version
```

---

## Nextflow Not Found

Confirm that Nextflow is available.

```bash
nextflow -version
```

---

## Reference Index Missing

Generate the required indexes.

```bash
samtools faidx reference.fasta

gatk CreateSequenceDictionary \
-R reference.fasta

bwa index reference.fasta
```

---

## Chromosome Naming Errors

Ensure that

- Reference FASTA

- BAM

- Truth VCF

- BED

all use the same chromosome naming convention.

For example

```text
chr20
```

should not be mixed with

```text
20
```

---

## Empty Benchmark Results

Possible causes include

- Incorrect truth-set paths

- Reference mismatch

- BED region mismatch

- Chromosome naming inconsistency

---

## Interrupted Pipeline

Nextflow supports workflow resumption.

```bash
nextflow run main.nf -resume
```

Only incomplete processes will be executed again, improving reproducibility and reducing runtime.

---

# Germline variant calling using GATK HaplotypeCaller, GenotypeGVCFs, and VariantFiltration.

- Keep raw sequencing data unchanged.
- Store reference genomes in a dedicated directory.
- Verify reference indexes before execution.
- Review MultiQC reports prior to variant interpretation.
- Validate important variants using IGV.
- Benchmark against trusted reference datasets whenever possible.
- Use `-resume` for interrupted executions.
- Maintain software version consistency across analyses.

# Pipeline Outputs

The workflow organizes outputs by analysis stage to support traceability, interpretation, and downstream validation.

---

## Quality-Control Outputs

Quality-control reports are generated before and after read preprocessing.

```text
results/fastqc/
├── raw/
│   ├── HG001_R1_fastqc.html
│   ├── HG001_R1_fastqc.zip
│   ├── HG001_R2_fastqc.html
│   └── HG001_R2_fastqc.zip
│
└── trimmed/
    ├── HG001_R1_trimmed_fastqc.html
    ├── HG001_R1_trimmed_fastqc.zip
    ├── HG001_R2_trimmed_fastqc.html
    └── HG001_R2_trimmed_fastqc.zip
```

FastQC reports enable inspection of:

- Per-base sequence quality
- Per-sequence quality distribution
- Adapter content
- Sequence duplication
- GC-content distribution
- Overrepresented sequences
- Read-length distribution

---

## Read-Preprocessing Outputs

The `fastp` stage produces trimmed paired-end reads and preprocessing reports.

```text
results/fastp/
├── HG001_R1.trimmed.fastq.gz
├── HG001_R2.trimmed.fastq.gz
├── HG001.fastp.html
└── HG001.fastp.json
```

The HTML report summarizes:

- Number of reads before and after filtering
- Base-quality distributions
- Adapter trimming
- Read-length changes
- Duplication rate
- GC content
- Filtering statistics

---

## MultiQC Report

MultiQC consolidates quality-control and preprocessing reports into a single interactive HTML document.

```text
results/multiqc/
└── multiqc_report.html
```

The combined report provides a centralized overview of:

- Raw-read quality
- Post-trimming read quality
- fastp filtering statistics
- Sequence duplication
- Adapter removal
- GC-content distribution
- Read-count changes
- Pipeline-level quality trends

### MultiQC Preview

A representative MultiQC quality-control summary is shown in the [Example Results](#example-results) section.

---

## Alignment Outputs

BWA-MEM aligns the processed reads to the GRCh38 No-ALT Analysis Set. SAMtools then sorts and indexes the alignment.

```text
results/alignment/
├── HG001.sorted.bam
└── HG001.sorted.bam.bai
```

| File | Description |
|------|-------------|
| `HG001.sorted.bam` | Coordinate-sorted sequence alignment |
| `HG001.sorted.bam.bai` | BAM index for rapid genomic access |

The BAM and BAI files can be used for:

- Variant calling
- Coverage analysis
- Read-level inspection
- Genomic visualization in IGV
- Alignment quality assessment

---

## Coverage Outputs

mosdepth calculates sequencing depth and genomic coverage statistics.

```text
results/bam_qc/mosdepth/
├── HG001.mosdepth.summary.txt
├── HG001.mosdepth.global.dist.txt
├── HG001.mosdepth.region.dist.txt
├── HG001.per-base.bed.gz
└── HG001.per-base.bed.gz.csi
```

The summary file reports:

- Reference contig length
- Number of covered bases
- Mean depth
- Minimum depth
- Maximum depth
- Total coverage

For the laptop-scale demonstration dataset, the observed mean depth was approximately:

```text
0.02×
```

This low coverage reflects intentional downsampling and is not representative of standard production whole-genome sequencing.

---

## Germline Variant-Calling Outputs

### GVCF

GATK HaplotypeCaller generates an intermediate genomic VCF.

```text
results/variants/gvcf/
├── HG001.g.vcf.gz
└── HG001.g.vcf.gz.tbi
```

The GVCF records:

- Variant sites
- Reference-confidence blocks
- Genotype likelihoods
- Per-site quality information

---

### Raw Genotype VCF

GenotypeGVCFs converts the GVCF into final genotype calls.

```text
results/variants/raw/
├── HG001.raw.vcf.gz
└── HG001.raw.vcf.gz.tbi
```

The raw VCF contains unfiltered SNP and indel calls generated from the HG001 alignment.

---

### Filtered Variant VCF

GATK VariantFiltration applies quality-based filters to the raw variants.

```text
results/variants/filtered/
├── HG001.filtered.vcf.gz
├── HG001.filtered.vcf.gz.tbi
├── HG001.pass.vcf.gz
└── HG001.pass.vcf.gz.tbi
```

| Output | Description |
|--------|-------------|
| Filtered VCF | Contains PASS and flagged variants |
| PASS VCF | Contains variants meeting filtering criteria |
| VCF index | Enables rapid random access |

---

### PASS-Filtered VCF

bcftools normalizes variant representations to improve consistency across tools and truth datasets.

```text
results/variants/filtered/
├── HG001.pass.vcf.gz
└── HG001.pass.vcf.gz.tbi
```

Normalization includes:

- Splitting multiallelic records
- Left-aligning indels
- Standardizing variant representation
- Checking reference alleles

---

## Functional Annotation Outputs

bcftools `csq` predicts functional consequences using the supplied reference genome and gene annotation.

```text
results/annotation/
├── HG001.annotated.vcf.gz
└── HG001.annotated.vcf.gz.tbi
```

The annotated VCF may contain consequences such as:

- Synonymous variant
- Missense variant
- Stop-gained variant
- Splice-region variant
- Intronic variant
- Upstream variant
- Downstream variant
- Intergenic variant

The exact consequence classes depend on the detected variants and the gene-annotation resource used during execution.

---

## Benchmarking Outputs

hap.py compares pipeline calls with the Genome in a Bottle HG001 truth set within high-confidence genomic regions.

```text
results/benchmarking/
├── HG001.summary.csv
├── HG001.extended.csv
├── HG001.metrics.json.gz
├── HG001.roc.all.csv.gz
├── HG001.roc.snp.csv.gz
└── HG001.roc.indel.csv.gz
```

These outputs support evaluation of:

- True positives
- False positives
- False negatives
- Precision
- Recall
- F1 score
- SNP performance
- Indel performance

Benchmark values are not presented as production accuracy because the demonstration dataset was intentionally downsampled to approximately 0.02× mean coverage.

---

## Pipeline Execution Metadata

Nextflow generates reports describing workflow execution and computational performance.

```text
results/pipeline_info/
├── execution_report.html
├── execution_timeline.html
├── execution_trace.txt
└── pipeline_dag.html
```

| Report | Purpose |
|--------|---------|
| Execution report | Process-level resource and runtime summary |
| Timeline | Visual representation of process execution |
| Trace | Tabular task metadata |
| DAG | Workflow dependency graph |

These files improve auditability, debugging, and reproducibility.

---

# Example Results

The following figures summarize the principal outputs generated during the HG001 chromosome 20 demonstration run.

## Workflow Architecture

<p align="center">
  <img src="docs/workflow.png"
       width="95%"
       alt="Germline variant calling pipeline workflow">
</p>

<p align="center">
  <em>Architecture of the Nextflow DSL2 germline variant-calling pipeline, covering read quality control, preprocessing, alignment, variant discovery, normalization, annotation, coverage assessment, benchmarking, and visualization.</em>
</p>

## Quality-Control Summary

<p align="center">
  <img src="docs/images/multiqc.png"
       width="90%"
       alt="MultiQC quality-control summary">
</p>

<p align="center">
  <em>MultiQC summary of FastQC status checks for the HG001 paired-end sequencing data. The report provides a consolidated overview of sequencing-quality modules, including base-quality profiles, GC content, duplication, adapter content, and sequence composition.</em>
</p>

## Read-Quality Profile

<p align="center">
  <img src="docs/images/fastp_sequence_quality.png"
       width="90%"
       alt="fastp sequence-quality profile">
</p>

<p align="center">
  <em>Per-base sequence-quality profile generated by fastp for the HG001 demonstration reads. Most read positions retain high Phred quality scores, supporting their suitability for downstream alignment and germline variant calling.</em>
</p>

## Variant Inspection in IGV

<p align="center">
  <img src="docs/images/igv_chr20.png"
       width="95%"
       alt="IGV visualization of HG001 variants on chromosome 20">
</p>

<p align="center">
  <em>Manual inspection of normalized PASS variants on chromosome 20 using IGV. The view combines the VCF track, BAM alignments, coverage profile, and GRCh38 reference sequence to assess read-level support for detected germline variants.</em>
</p>

# Output Summary

| Analysis Stage | Primary Outputs | Directory |
|----------------|-----------------|-----------|
| Raw-read QC | FastQC HTML and ZIP reports | `results/fastqc/raw/` |
| Read trimming | Trimmed FASTQ and fastp reports | `results/fastp/` |
| Post-trim QC | FastQC HTML and ZIP reports | `results/fastqc/trimmed/` |
| Aggregated QC | MultiQC HTML report | `results/multiqc/` |
| Alignment | Sorted BAM and BAI | `results/alignment/` |
| Coverage | mosdepth summary and depth files | `results/bam_qc/mosdepth/` |
| Variant calling | Compressed GVCF | `results/variants/gvcf/` |
| Genotyping | Raw VCF | `results/variants/raw/` |
| Filtering | Filtered and PASS VCF | `results/variants/filtered/` |
| PASS variant extraction | PASS-filtered VCF | `results/variants/filtered/` |
| Annotation | Consequence-annotated VCF | `results/annotation/` |
| Benchmarking | hap.py metrics and reports | `results/benchmarking/` |
| Execution tracking | Nextflow reports and traces | `results/pipeline_info/` |

---

# Result Interpretation

Pipeline outputs should be interpreted collectively rather than relying on a single file or metric.

A recommended review sequence is:

1. Examine the raw FastQC reports.
2. Review the fastp filtering summary.
3. Confirm post-trimming improvements using FastQC.
4. Inspect the aggregated MultiQC report.
5. Verify BAM generation and indexing.
6. Review mosdepth coverage statistics.
7. Inspect raw, filtered, and PASS-filtered VCF files.
8. Review functional consequences in the annotated VCF.
9. Examine hap.py benchmarking outputs.
10. Validate selected variants manually in IGV.

---

# Important Result Limitation

The included demonstration analysis uses a deliberately small, low-coverage chromosome 20 dataset to enable execution on standard laptop hardware.

The measured mean coverage of approximately `0.02×` is substantially below typical production whole-genome sequencing depth. Consequently:

- Many true variants may not be observed.
- Genotype confidence may be limited.
- False-negative rates may be elevated.
- Precision and recall may be unstable.
- Benchmarking values must not be interpreted as clinical or production-grade performance.

The demonstration confirms the execution and integration of the workflow components. It does not establish production WGS accuracy.


# Benchmarking and Validation

The pipeline was benchmarked against the **Genome in a Bottle (GIAB) HG001 truth set** using `hap.py`. Benchmarking was restricted to GIAB high-confidence regions compatible with the GRCh38 reference assembly.

The benchmark step compares detected variants with validated reference calls and classifies them as true positives, false positives, or false negatives.

---

## Benchmarking Strategy

The benchmarking workflow uses the following components:

| Component | Role |
|---|---|
| Query VCF | Filtered and normalized pipeline variant calls |
| Truth VCF | GIAB HG001 high-confidence small-variant calls |
| Confident-region BED | Genomic regions suitable for reliable comparison |
| Reference genome | GRCh38 No-ALT Analysis Set |
| Benchmarking tool | hap.py |

The truth VCF, confident-region BED file, query VCF, and reference genome must use the same genome assembly and chromosome naming convention.

---

## Benchmarking Workflow

```text
Normalized HG001 VCF
          │
          ▼
GIAB HG001 Truth VCF
          │
          ▼
High-confidence BED Regions
          │
          ▼
Reference and Contig Validation
          │
          ▼
        hap.py
          │
          ▼
SNP and Indel Comparison
          │
          ▼
Precision, Recall, and F1 Metrics
```

---

## Evaluation Metrics

### True Positives

A true positive is a variant identified by the pipeline that matches a variant in the GIAB truth set within the evaluated high-confidence regions.

### False Positives

A false positive is a pipeline variant that is not supported by the GIAB truth set within the evaluated regions.

### False Negatives

A false negative is a GIAB truth variant that was not detected by the pipeline.

### Precision

Precision describes the proportion of reported variants that are correct.

```text
Precision = TP / (TP + FP)
```

### Recall

Recall describes the proportion of known truth variants detected by the pipeline.

```text
Recall = TP / (TP + FN)
```

### F1 Score

The F1 score is the harmonic mean of precision and recall.

```text
F1 = 2 × (Precision × Recall) / (Precision + Recall)
```

---

## Variant-Class Evaluation

hap.py generates separate results for:

- Single-nucleotide polymorphisms
- Insertions and deletions
- Combined small variants
- Genotype-level agreement
- High-confidence genomic regions

SNP and indel performance should be examined independently because these variant classes differ in alignment complexity and calling difficulty.

---

## Demonstration Dataset Limitation

The benchmark was generated using an intentionally downsampled HG001 chromosome 20 dataset with approximately:

```text
0.02× mean coverage
```

This dataset was selected to demonstrate complete pipeline execution on standard laptop hardware.

It is not representative of conventional production whole-genome sequencing, which typically uses substantially higher sequencing depth.

Because of the low coverage:

- Many true variants may have no supporting reads.
- Heterozygous variants may be supported by only one allele or no reads.
- Genotype calls may have low confidence.
- False negatives are expected.
- Precision and recall values may be unstable.
- SNP and indel results may vary strongly with small changes in read sampling.

The benchmark therefore validates the computational workflow rather than production-level variant-calling performance.

> **Important:** Results from this demonstration must not be interpreted as clinical, diagnostic, or production WGS accuracy.

---

## What the Benchmark Demonstrates

The benchmarking stage confirms that the pipeline can:

- Produce a standards-compatible compressed VCF
- Normalize variant representation
- Compare calls against a trusted truth dataset
- Restrict evaluation to validated genomic regions
- Generate SNP- and indel-specific metrics
- Produce reproducible benchmarking reports
- Identify reference, contig, or representation inconsistencies
- Support future evaluation using higher-coverage datasets

---

## Benchmark Output Review

The principal hap.py summary file can be inspected using:

```bash
column -s, -t < results/benchmarking/HG001.summary.csv | less -S
```

Compressed ROC files can be inspected using:

```bash
gzip -dc results/benchmarking/HG001.roc.snp.csv.gz | head
```

```bash
gzip -dc results/benchmarking/HG001.roc.indel.csv.gz | head
```

The benchmark directory can be reviewed with:

```bash
find results/benchmarking -maxdepth 1 -type f -print
```

---

## Benchmarking Preconditions

Before running hap.py, verify that:

- The query VCF is compressed using bgzip.
- The query VCF has a valid tabix index.
- The truth VCF is compressed and indexed.
- The confident-region BED file matches the reference assembly.
- All files use the same contig naming convention.
- The reference FASTA is indexed.
- Variants are normalized before comparison.
- Multiallelic records are represented consistently.

Check the query VCF:

```bash
bcftools view -h results/variants/filtered/HG001.pass.vcf.gz | head
```

Check contig names:

```bash
bcftools query -f '%CHROM\n' \
    results/variants/filtered/HG001.pass.vcf.gz\
    | sort -u
```

Check the truth-set contigs:

```bash
bcftools query -f '%CHROM\n' \
    data/truth_set/HG001_GRCh38_chr20.vcf.gz \
    | sort -u
```

Confirm the reference contig:

```bash
grep -w "chr20" \
    data/reference/GRCh38_no_alt_analysis_set.fna.fai
```

---

# Manual Variant Inspection Using IGV

Automated benchmarking was supplemented with read-level inspection using the **Integrative Genomics Viewer**.

IGV provides a visual representation of:

- Read alignments
- Base mismatches
- Insertions and deletions
- Mapping quality
- Strand orientation
- Coverage depth
- Variant locations
- Local sequence context

---

## Files Loaded into IGV

The following files are required for manual inspection:

| File | Purpose |
|---|---|
| GRCh38 reference FASTA | Reference sequence |
| Reference FASTA index | Enables genomic navigation |
| Sorted BAM | Read alignment |
| BAM index | Rapid BAM access |
| Filtered or annotated VCF | Variant positions |

---

## Validated Demonstration Loci

Selected chromosome 20 positions were inspected manually:

```text
chr20:60134
chr20:60158
```

At each position, the following features should be reviewed:

- Total read support
- Alternate-allele support
- Reference-allele support
- Mapping quality
- Base quality
- Read orientation
- Strand balance
- Nearby mismatches
- Local indel complexity
- Agreement between BAM and VCF

---

## IGV Interpretation

A credible variant typically shows:

- Clear alternate-allele support
- Consistent alignment across multiple reads
- Adequate base and mapping quality
- Support on both read orientations where coverage permits
- Limited evidence of local misalignment
- Agreement between the reported VCF allele and displayed bases

For the very low-coverage demonstration dataset, some positions may have only one or a few supporting reads. Such observations are useful for confirming file compatibility and coordinate consistency but are insufficient for strong biological interpretation.

---

# Validation Layers

This project uses multiple complementary validation layers.

| Validation Layer | Question Addressed |
|---|---|
| FastQC | Are the sequencing reads technically acceptable? |
| fastp | Were adapters and low-quality bases processed? |
| MultiQC | Are quality trends consistent across pipeline stages? |
| SAMtools | Was a valid sorted and indexed BAM produced? |
| mosdepth | Is the observed sequencing coverage sufficient? |
| GATK and bcftools | Were variants called, filtered, and normalized correctly? |
| hap.py | How do pipeline calls compare with GIAB truth variants? |
| IGV | Is there read-level support at selected loci? |
| Nextflow reports | Did all workflow processes execute reproducibly? |

No single validation method is sufficient on its own. Together, these layers evaluate data quality, software execution, variant representation, benchmark concordance, and visual read support.

---

# Reproducibility

Nextflow records task execution details and preserves intermediate process metadata. This supports reproducible reruns and efficient recovery from interrupted executions.

Resume a previous run with:

```bash
nextflow run main.nf -resume
```

Review the execution trace:

```bash
column -t results/pipeline_info/execution_trace.txt | less -S
```

Open the workflow report:

```bash
open results/pipeline_info/execution_report.html
```

On Linux:

```bash
xdg-open results/pipeline_info/execution_report.html
```

---

# Known Limitations

The current implementation has the following limitations:

- The demonstration dataset is intentionally low coverage.
- The analysis focuses on chromosome 20 rather than a complete production-scale genome.
- Variant filtration uses hard filtering rather than VQSR.
- The workflow evaluates small germline variants only.
- Structural variants are not included.
- Copy-number variants are not included.
- Single-Sample Genotyping across multiple samples is not implemented.
- Containerized execution is not yet included.
- Cloud and cluster profiles are not yet implemented.
- The workflow is not designed for clinical diagnosis.
- The included benchmark does not represent clinical-grade accuracy.

These limitations define the current project scope and provide a clear roadmap for future development.

---

# Appropriate Use

The current pipeline is suitable for:

- Learning germline variant-calling concepts
- Demonstrating Nextflow DSL2 development
- Testing bioinformatics software integration
- Practising GRCh38 reference preparation
- Evaluating VCF processing and normalization
- Learning GIAB-based benchmarking
- Demonstrating IGV-based variant inspection
- Building a computational genomics portfolio
- Providing a foundation for higher-coverage analyses

---

# Inappropriate Use

The current demonstration should not be used for:

- Clinical diagnosis
- Patient-specific medical decisions
- Production variant reporting
- Population-level genomic inference
- Rare-disease diagnosis
- Cancer somatic variant analysis
- Regulatory submissions
- Clinical-grade benchmarking claims

---

# Applications

## Research and Method Development

The repository provides a transparent foundation for testing germline variant-calling methods, variant filtering strategies, and benchmark workflows.

## Bioinformatics Education

The pipeline demonstrates the complete progression from raw FASTQ files to annotated and benchmarked variants.

## Computational Genomics Training

Users can practise:

- Read-quality assessment
- Alignment
- BAM processing
- Germline variant calling
- VCF normalization
- Variant annotation
- Coverage analysis
- Truth-set benchmarking
- Genome-browser validation

## Workflow Engineering

The Nextflow DSL2 structure provides experience in:

- Process modularization
- Channel-based data flow
- Reproducible task execution
- Pipeline resumption
- Output organization
- Execution reporting
- Continuous integration

## Portfolio Demonstration

The project demonstrates practical experience with:

- NGS analysis
- Genome reference management
- GATK-based variant calling
- Variant annotation
- Benchmarking
- Git and GitHub
- Technical documentation
- Reproducible bioinformatics workflows

---

# Validation Status

| Component | Status |
|---|---|
| Raw-read quality control | Completed |
| Read trimming | Completed |
| Post-trim quality control | Completed |
| MultiQC aggregation | Completed |
| BWA-MEM alignment | Completed |
| BAM sorting and indexing | Completed |
| GATK HaplotypeCaller | Completed |
| GenotypeGVCFs | Completed |
| Variant filtration | Completed |
| Variant normalization | Completed |
| Functional annotation | Completed |
| mosdepth coverage analysis | Completed |
| GIAB benchmarking | Completed |
| IGV inspection | Completed |
| GitHub Actions CI | Passing |


# Future Roadmap

The current release provides a complete laptop-scale germline variant calling workflow for paired-end sequencing data. Future development will focus on improving variant-calling accuracy, deployment portability, scalability, and support for additional variant classes.

---

## Completed

- [x] Raw-read quality assessment with FastQC
- [x] Read trimming and preprocessing with fastp
- [x] Post-trimming quality assessment
- [x] Aggregated reporting with MultiQC
- [x] Paired-end alignment with BWA-MEM
- [x] BAM sorting and indexing with SAMtools
- [x] Germline calling with GATK HaplotypeCaller
- [x] Genotyping with GenotypeGVCFs
- [x] Hard filtering with VariantFiltration
- [x] Variant normalization with bcftools
- [x] Functional consequence annotation with bcftools csq
- [x] Coverage analysis with mosdepth
- [x] Benchmarking against GIAB HG001 with hap.py
- [x] Manual variant inspection with IGV
- [x] Nextflow execution reporting
- [x] GitHub Actions continuous integration
- [x] MIT License
- [x] Citation metadata through `CITATION.cff`

---

## Planned Variant-Calling Enhancements

- [ ] Add DeepVariant as an alternative germline caller
- [ ] Add GATK CNNScoreVariants support
- [ ] Add Variant Quality Score Recalibration
- [ ] Support caller-comparison workflows
- [ ] Add configurable filtering profiles
- [ ] Add genotype-quality and depth-based filtering summaries
- [ ] Add separate SNP and indel filtering workflows
- [ ] Add multi-sample Single-Sample Genotyping
- [ ] Add cohort-level VCF generation

---

## Planned Variant-Class Expansion

- [ ] Structural variant calling
- [ ] Copy-number variant analysis
- [ ] Mobile-element insertion analysis
- [ ] Mitochondrial variant analysis
- [ ] Short tandem repeat analysis
- [ ] Expanded annotation for clinically relevant variant classes

---

## Planned Reproducibility Improvements

- [ ] Docker container support
- [ ] Singularity or Apptainer support
- [ ] Conda-locked software environments
- [ ] Automated reference-data validation
- [ ] Automated test-data download
- [ ] Expanded GitHub Actions testing
- [ ] End-to-end workflow integration tests
- [ ] Versioned configuration profiles
- [ ] Automated release artifacts

---

## Planned Execution Profiles

- [ ] Local workstation profile
- [ ] Sequence alignment using BWA-MEM computing profile
- [ ] SLURM execution profile
- [ ] Cloud execution profile
- [ ] AWS Batch support
- [ ] Google Cloud support
- [ ] Azure support
- [ ] Resource-aware process configuration

---

## Planned Reporting Improvements

- [ ] Automated HTML summary report
- [ ] Variant-count summaries
- [ ] SNP-to-indel ratio reporting
- [ ] Transition-to-transversion ratio reporting
- [ ] Variant consequence summaries
- [ ] Coverage distribution plots
- [ ] Benchmark comparison plots
- [ ] Runtime and resource-use summaries
- [ ] Automated IGV session generation

---

## Long-Term Development Direction

The long-term goal is to evolve this repository from a laptop-scale demonstration pipeline into a broader germline genomics workflow framework that supports:

- Full-genome WGS execution
- Higher-coverage datasets
- Multi-sample analyses
- Multiple variant callers
- Small and structural variant analysis
- Reproducible containerized deployment
- High-performance and cloud execution
- Automated reporting and benchmark comparison
- Research-grade workflow validation

Future additions will be introduced incrementally and documented through tagged GitHub releases.

---

# Citation

Citation metadata is provided in:

```text
CITATION.cff
```

GitHub can use this file to display a **Cite this repository** option in the repository interface.

## Recommended Citation

```text
Chaudhari, Pratik Ramchandra. Germline Variant Calling Pipeline:
A reproducible Nextflow DSL2 workflow for germline variant discovery,
functional annotation, benchmarking, and visualization using GIAB HG001
on the GRCh38 human reference genome. GitHub repository.
```

## BibTeX

```bibtex
@software{chaudhari_germline_variant_pipeline,
  author       = {Chaudhari, Pratik Ramchandra},
  title        = {Germline Variant Calling Pipeline},
  year         = {2026},
  publisher    = {GitHub},
  url          = {https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline},
  note         = {Reproducible Nextflow DSL2 workflow for germline variant calling,
                  annotation, benchmarking, and visualization using GIAB HG001
                  on the GRCh38 human reference genome}
}
```

For the most current citation details, use the metadata stored in `CITATION.cff`.

---

# License

This project is released under the **MIT License**.

You are permitted to:

- Use the software
- Copy the software
- Modify the software
- Merge changes
- Publish derivative work
- Distribute the software
- Sublicense the software

These permissions are subject to the conditions described in the repository license.

See:

```text
LICENSE
```

for the complete license text.

---

# Responsible Use

This repository is intended for:

- Research
- Education
- Bioinformatics training
- Workflow development
- Computational genomics demonstration
- Software portfolio development

The workflow and demonstration results are not intended for clinical diagnosis, treatment selection, regulatory reporting, or patient-specific decision-making.

Users are responsible for validating the workflow, software versions, reference resources, parameters, and results before applying it to independent research datasets.

---

# Data and Reference Disclaimer

This repository does not distribute protected patient data.

The demonstration is based on the publicly characterized Genome in a Bottle HG001 reference sample. Users should obtain reference genomes, sequencing reads, truth sets, and annotation files from their appropriate official sources and comply with the corresponding terms of use.

Large sequencing files and reference datasets are excluded from version control.

---

# Contributions

Contributions that improve reproducibility, documentation, testing, compatibility, or scientific utility are welcome.

## Suggested Contribution Areas

- Bug fixes
- Documentation improvements
- Test-data development
- Linux compatibility testing
- Container support
- Additional execution profiles
- Benchmarking improvements
- Reporting enhancements
- New modular processes
- Variant-calling extensions

## Contribution Workflow

1. Fork the repository.
2. Create a feature branch.
3. Make focused and documented changes.
4. Test the modified workflow.
5. Commit using a descriptive message.
6. Push the branch to your fork.
7. Open a pull request.

Example:

```bash
git checkout -b feature/add-new-module
```

```bash
git add .
git commit -m "Add new workflow module"
git push origin feature/add-new-module
```

Changes should remain within the documented project scope and should not introduce unsupported claims about analytical or clinical performance.

---

# Issue Reporting

Use GitHub Issues to report:

- Reproducible workflow errors
- Documentation problems
- Installation difficulties
- Reference compatibility issues
- Unexpected output behavior
- Enhancement requests

A useful issue report should include:

- Operating system
- Processor architecture
- Java version
- Nextflow version
- Tool versions
- Command used
- Relevant configuration
- Error message
- Nextflow log excerpt
- Minimal steps needed to reproduce the problem

Do not upload sensitive, confidential, or identifiable genomic data to public issues.

---

# Versioning and Releases

Stable project milestones can be published as tagged GitHub releases.

The first complete portfolio release may use:

```text
v1.0.0
```

Recommended release title:

```text
Germline Variant Calling Pipeline v1.0.0
```

A release should summarize:

- Implemented workflow stages
- Tested software versions
- Demonstration dataset
- Validation status
- Known limitations
- Installation instructions
- Major output files

Semantic versioning may be followed for future releases:

```text
MAJOR.MINOR.PATCH
```

Where:

- `MAJOR` indicates incompatible workflow changes.
- `MINOR` indicates backward-compatible functionality.
- `PATCH` indicates backward-compatible corrections.

---

# Project Status

| Category | Status |
|---|---|
| Core workflow | Complete |
| Documentation | Complete |
| Functional annotation | Complete |
| Coverage analysis | Complete |
| GIAB benchmarking | Complete |
| IGV inspection | Complete |
| Continuous integration | Passing |
| Container support | Planned |
| Multi-sample execution | Planned |
| Structural variant analysis | Planned |
| Cloud execution | Planned |

The current release is suitable as a reproducible educational and portfolio demonstration of an end-to-end germline variant calling workflow.


# Author

## Pratik Ramchandra Chaudhari

M.Tech in Biomedical Engineering  
National Institute of Technology Rourkela

Pratik Ramchandra Chaudhari is a computational biology and bioinformatics researcher with interests in:

- Germline variant analysis
- Genomics and next-generation sequencing
- Computational systems biology
- Genome-scale metabolic modelling
- Reproducible bioinformatics workflows
- Biological data analysis
- Scientific software development
- Artificial intelligence applications in life sciences

This repository was developed as a practical computational genomics project to demonstrate end-to-end germline variant calling, workflow engineering, variant annotation, benchmarking, and genomic visualization.

---

## Technical Skills Demonstrated

This project demonstrates practical experience with:

| Category | Skills and Tools |
|---|---|
| Workflow management | Nextflow DSL2 |
| Programming | Python, Bash |
| Read quality control | FastQC, fastp, MultiQC |
| Read alignment | BWA-MEM |
| Alignment processing | SAMtools |
| Germline variant calling | GATK HaplotypeCaller |
| Variant genotyping | GATK GenotypeGVCFs |
| Variant filtering | GATK VariantFiltration |
| Variant processing | bcftools |
| Variant annotation | bcftools csq |
| Coverage assessment | mosdepth |
| Variant benchmarking | hap.py |
| Genome visualization | IGV |
| Reference data | GRCh38 No-ALT Analysis Set |
| Benchmark data | GIAB HG001 |
| Version control | Git and GitHub |
| Continuous integration | GitHub Actions |
| Documentation | Markdown, technical reporting |

---

## Research Interests

The author’s primary research interests include:

- Computational genomics
- Precision medicine
- Genome interpretation
- NGS pipeline development
- Variant calling and annotation
- Systems biology
- Metabolic network modelling
- Transcriptomics-guided biological analysis
- Artificial intelligence in bioinformatics
- Reproducible scientific computing

---

## Related Project Experience

### FluxForge

FluxForge is a computational systems biology platform designed for genome-scale metabolic modelling and metabolic engineering analysis.

The platform includes workflows for:

- Flux balance analysis
- Flux variability analysis
- Gene essentiality analysis
- Gene knockout analysis
- Reaction knockout analysis
- Pathway prioritization
- Engineering-target ranking
- Product prioritization
- Production-envelope analysis
- Transcriptomics-guided metabolic analysis
- Biological evidence integration

### Transcriptomics-Constrained Systems Biology

The author has also worked on a computational framework for integrating transcriptomics data with genome-scale metabolic models for sustainable bioproduct optimization.

This work includes:

- RNA-seq expression integration
- Constraint-based metabolic modelling
- Environmental condition screening
- Flux variability analysis
- Driver identification
- Bioproduct optimization
- Systems-level interpretation

---

# Contact

For questions, collaboration, technical discussions, or research opportunities, use the contact options below.

| Platform | Details |
|---|---|
| GitHub | [Pratik-2002-ux](https://github.com/Pratik-2002-ux) |
| Repository | [Germline-Variant-Pipeline](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline) |
| LinkedIn | https://www.linkedin.com/in/pratik-chaudhari-a50a97249 |
| Email | pratikchaudhari790@gmail.com |

 LinkedIn and email entries with your actual professional details before publishing the README.

---

# Repository Links

- [Source Code](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline)
- [Issues](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/issues)
- [Actions](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/actions)
- [Releases](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/releases)
- [License](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/blob/main/LICENSE)

---

# Acknowledgements

This project uses open-source tools and publicly available genomic resources developed and maintained by the international bioinformatics and genomics community.

The author acknowledges the developers and maintainers of:

- Nextflow
- FastQC
- fastp
- MultiQC
- BWA
- SAMtools
- GATK
- bcftools
- mosdepth
- hap.py
- IGV
- Genome in a Bottle
- Genome Reference Consortium
- GitHub Actions

These tools and resources make reproducible genomic analysis accessible to researchers, students, and developers.

---

## Genome in a Bottle

The Genome in a Bottle Consortium provides extensively characterized human reference genomes and high-confidence variant truth sets.

The HG001 sample used in this project is also widely known as:

```text
NA12878
```

The GIAB truth set provides a reliable standard for evaluating germline small-variant calls within high-confidence regions.

---

## Human Reference Genome

The workflow uses the GRCh38 No-ALT Analysis Set as the reference genome.

Using a consistent reference assembly across:

- FASTA
- BAM
- VCF
- BED
- GFF or GTF
- Benchmarking resources

is essential for accurate and reproducible variant analysis.

---

# Frequently Asked Questions

## Is this a complete germline variant-calling pipeline?

Yes. The workflow includes raw-read quality assessment, trimming, alignment, BAM processing, germline calling, genotyping, filtering, normalization, annotation, coverage analysis, benchmarking, and visualization.

---

## Can the pipeline run on a laptop?

Yes, when using a small or downsampled dataset.

The demonstration dataset was intentionally restricted to a small number of reads and chromosome 20 so that the workflow could run on standard laptop hardware.

Full-scale whole-genome sequencing requires substantially more memory, storage, and processing time.

---

## Is the demonstration result production-grade?

No.

The demonstration dataset has approximately:

```text
0.02× mean depth
```

This depth is sufficient to test workflow execution but is not sufficient for reliable production or clinical germline variant calling.

---

## Can this workflow analyse full WGS data?

The workflow architecture can support full WGS data, but runtime and resource requirements will increase significantly.

Full-scale execution may require:

- More CPU cores
- Larger RAM capacity
- Hundreds of gigabytes of storage
- Longer runtimes
- HPC or cloud infrastructure

---

## Can this pipeline be used for whole-exome sequencing?

The core workflow can be adapted for WES, but target interval handling should be added.

A production WES workflow should include:

- Capture-target BED intervals
- Interval-restricted alignment assessment
- Target-specific coverage analysis
- Exome-aware benchmarking
- Appropriate filtering thresholds

---

## Does the pipeline analyse cancer variants?

No.

This project is designed for germline variant calling. Somatic cancer analysis requires different tools, models, filtering logic, and matched tumour-normal workflows.

---

## Does the workflow detect structural variants?

Not in the current release.

The current implementation focuses on small germline variants, primarily SNPs and short insertions and deletions.

Structural variant calling is included in the future roadmap.

---

## Why was HG001 selected?

HG001 was selected because it is one of the most extensively characterized human reference samples and has well-established GIAB truth sets.

This allows transparent benchmarking of variant calls.

---

## Why was chromosome 20 used?

Chromosome 20 provides a manageable test region for demonstrating the complete workflow on laptop hardware while retaining realistic human genomic sequence complexity.

---

## Why is the coverage low?

The FASTQ dataset was intentionally downsampled to reduce:

- Runtime
- Memory requirements
- Storage requirements
- Computational cost

The purpose was to validate workflow integration rather than achieve production-level accuracy.

---

## Why use Nextflow?

Nextflow provides:

- Modular workflow development
- Process isolation
- Automatic task execution
- Workflow resumption
- Execution traceability
- Portability across computing environments
- Support for local, HPC, container, and cloud execution

---

## Why use GATK HaplotypeCaller?

GATK HaplotypeCaller is widely used for germline SNP and indel discovery.

It performs local haplotype assembly and supports genomic VCF generation for downstream genotyping.

---

## Why normalize variants?

The same biological variant may be represented differently across VCF files.

Normalization helps ensure consistent:

- Indel alignment
- Multiallelic decomposition
- Reference matching
- Benchmark comparison
- Downstream interpretation

---

## Why benchmark only within confident regions?

Truth-set accuracy is not uniform across the entire genome.

GIAB confident-region BED files identify genomic regions where variant calls can be compared reliably.

Restricting benchmarking to these regions reduces misleading classifications.

---

## Can the pipeline be resumed after interruption?

Yes.

Use:

```bash
nextflow run main.nf -resume
```

Nextflow will reuse successfully completed tasks from the previous execution cache.

---

## Can I use my own FASTQ files?

Yes.

Replace the example FASTQ files with your paired-end sequencing files and update the relevant configuration paths.

The sample identifier and reference resources should also be checked before execution.

---

## Can I use another genome reference?

Yes, but all related resources must match the new reference assembly.

This includes:

- FASTA
- FASTA index
- Sequence dictionary
- BWA index
- Gene annotation
- Truth VCF
- Confident-region BED
- Contig naming convention

---

# Project Impact

This repository demonstrates the development of a complete, modular, and reproducible germline variant-calling workflow using widely adopted genomics tools.

The project is especially relevant for roles involving:

- Bioinformatics analysis
- NGS data processing
- Genomics pipeline development
- Computational biology
- Variant interpretation
- Workflow engineering
- Research software development
- Precision medicine
- Scientific data analysis

The repository provides direct evidence of practical skills beyond theoretical familiarity with genomics software.

---

# Portfolio Value

The project demonstrates that the author can:

- Design an end-to-end NGS workflow
- Integrate multiple command-line bioinformatics tools
- Manage genomic reference resources
- Implement a modular Nextflow DSL2 pipeline
- Organize pipeline outputs professionally
- Benchmark against a trusted truth set
- Evaluate sequencing coverage
- Perform manual genomic validation
- Document technical workflows clearly
- Use Git and GitHub for version control
- Implement continuous integration
- Communicate limitations responsibly

---

# Final Project Summary

The Germline Variant Calling Pipeline is a reproducible Nextflow DSL2 workflow that processes paired-end sequencing reads through:

```text
Quality Control
        ↓
Read Preprocessing
        ↓
Reference Alignment
        ↓
BAM Processing
        ↓
Germline Variant Calling
        ↓
Genotyping
        ↓
Variant Filtering
        ↓
Normalization
        ↓
Functional Annotation
        ↓
Coverage Assessment
        ↓
GIAB Benchmarking
        ↓
IGV inspection
```

The project uses the GIAB HG001 sample and the GRCh38 No-ALT Analysis Set to demonstrate transparent and reproducible germline variant analysis.

The current release is intended for:

- Education
- Research training
- Workflow development
- Technical demonstration
- Portfolio presentation

It is not intended for clinical diagnosis or patient-specific decision-making.

---

<p align="center">
  <strong>Developed by Pratik Ramchandra Chaudhari</strong>
</p>

<p align="center">
  M.Tech Biomedical Engineering · Computational Biology · Bioinformatics · Genomics
</p>

<p align="center">
  <a href="https://github.com/Pratik-2002-ux">
    GitHub Profile
  </a>
  ·
  <a href="https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline">
    Project Repository
  </a>
  ·
  <a href="https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/issues">
    Report an Issue
  </a>
</p>

<p align="center">
  <em>Built with Nextflow, GATK, bcftools, GIAB, and open-source genomics tools.</em>
</p>


