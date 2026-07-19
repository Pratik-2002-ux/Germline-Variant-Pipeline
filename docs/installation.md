# Installation

## System requirements

The pipeline supports Linux and macOS environments.

Minimum requirements for testing, chromosome-level analysis, and small demonstration datasets:

- 4 CPU cores
- 8 GB RAM
- 50–100 GB free disk space
- Java 17 or later
- Nextflow
- Conda or Mamba

Recommended requirements:

- 8 CPU cores
- 16 GB RAM
- 100 GB or more free disk space

The current HG001 chromosome 20 workflow can run on a system with 8 GB RAM when conservative process settings are used.

Whole-genome analysis may require substantially more memory, storage, and execution time. For full human whole-genome analysis, 16–32 GB RAM or more is recommended depending on sequencing coverage, parallelization, and selected tools.

## Required software

The pipeline uses the following primary tools:

- Nextflow
- Python
- FastQC
- fastp
- MultiQC
- BWA
- SAMtools
- BCFtools
- GATK
- BEDTools
- mosdepth

Optional tools may be required for annotation and benchmarking.

## Clone the repository

```bash
git clone <repository-url>
cd Germline-Variant-Pipeline
```

Replace `<repository-url>` with the GitHub repository URL.

## Create the Conda environment

When an environment file is available:

```bash
conda env create -f envs/environment.yml
conda activate germline-variant-pipeline
```

Alternatively, install the required tools manually:

```bash
conda create -n germline-variant-pipeline \
  -c conda-forge \
  -c bioconda \
  python nextflow fastqc fastp multiqc bwa samtools \
  bcftools gatk4 bedtools mosdepth
```

Activate the environment:

```bash
conda activate germline-variant-pipeline
```

## Verify tool installation

```bash
nextflow -version
python --version
fastqc --version
fastp --version
multiqc --version
bwa
samtools --version
bcftools --version
gatk --version
bedtools --version
mosdepth --version
```

## Validate the repository

Compile the Python validation script:

```bash
python -m py_compile tests/validate_v1_outputs.py
```

After running the pipeline, validate the generated outputs:

```bash
python tests/validate_v1_outputs.py \
  --results-dir results \
  --sample-id HG001
```

A successful run should report:

```text
v1.0 output validation PASSED
```
