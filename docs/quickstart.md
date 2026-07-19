# Quick Start

## 1. Activate the environment

```bash
conda activate germline-variant-pipeline
```

## 2. Confirm the main inputs

Before running the workflow, confirm that the configured paths exist for:

- paired-end FASTQ files
- GRCh38 reference FASTA
- reference index files
- known-sites resources
- target-region BED file
- annotation resources
- GIAB truth VCF and confident-region BED files, when benchmarking is enabled

## 3. Check the configuration

```bash
nextflow config
```

Review the parameters in `nextflow.config` and any profile-specific configuration files.

## 4. Run the workflow

```bash
nextflow run main.nf -resume
```

Use `-resume` to reuse successfully completed processes from the Nextflow cache.

## 5. Inspect the results

The main outputs are written under:

```text
results/
```

Important directories include:

```text
results/fastqc/
results/fastp/
results/alignment/
results/bam_qc/
results/variants/
results/annotation/
results/evidence_prioritization/
results/prioritized_clinical_report/
results/benchmarking/
results/multiqc/
```

## 6. Validate the final outputs

```bash
python tests/validate_v1_outputs.py   --results-dir results   --sample-id HG001
```

Expected result:

```text
v1.0 output validation PASSED
```

## Current demonstration dataset

The current validated demonstration workflow uses HG001/NA12878 chromosome 20 data aligned to GRCh38.
