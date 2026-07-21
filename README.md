![CI](https://github.com/Pratik-2002-ux/Germline-Variant-Pipeline/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Nextflow](https://img.shields.io/badge/Nextflow-DSL2-brightgreen)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Platform](https://img.shields.io/badge/macOS-ARM64-lightgrey)



# Germline Variant Pipeline

A modular Nextflow DSL2 workflow for research-grade germline SNP and small-indel
analysis of paired-end Illumina reads. The workflow is intended for research,
training, benchmarking, and portfolio use. It is **not clinically validated** and
must not be used as a diagnostic system.

## Current workflow

FASTQ → read QC → trimming → BWA-MEM alignment → duplicate marking → BAM QC →
HaplotypeCaller GVCF → GenotypeGVCFs → normalization → SNP/indel hard filtering
→ PASS extraction → variant QC → MultiQC.

The calling stages ask which local haplotypes explain the reads and which alleles
are supported in the sample. Filtering flags evidence of weak confidence,
mapping bias, strand bias, or read-position bias; it does not establish clinical
significance.

## Chromosome 20 test

```bash
nextflow run main.nf -profile test -resume
bash tests/test_v03_outputs.sh
```

The supplied test configuration uses a chr20-only GRCh38 reference with reads
sampled from whole-genome sequencing. A mapping rate near 13–14% is therefore
expected and is not a workflow failure. Local test FASTQs and the reference must
exist at the paths in `tests/test_samplesheet.csv` and `conf/test.config`.

## Variant filtering defaults

The configurable research defaults are based on commonly used GATK hard-filter
starting points. SNP filters are QD < 2, QUAL < 30, SOR > 3, FS > 60, MQ < 40,
MQRankSum < -12.5, and ReadPosRankSum < -8. Indel filters are QD < 2, QUAL < 30,
FS > 200, ReadPosRankSum < -20, and SOR > 10. They are not universal or clinical
thresholds and should be reviewed for the assay, cohort, and study design.

Variant stages can be controlled with `--run_variant_calling`,
`--run_variant_filtering`, and `--run_variant_stats`. Set Boolean options in a
configuration file or pass `true`/`false` on the command line.

## Principal v0.3 outputs

- `results/variants/gvcf/`: per-sample indexed GVCF
- `results/variants/raw/`: genotyped raw VCF
- `results/variants/normalized/`: left-aligned, split, reference-checked VCF
- `results/variants/filtered/`: merged filtered SNP and indel calls
- `results/variants/pass/`: indexed PASS callset
- `results/variants/stats/`: bcftools, VariantEval, TSV, and JSON summaries
- `results/multiqc/`: combined QC report

Spanning-deletion `*` alleles may be present after normalization. They are not
independent SNP or indel calls and are excluded during type-specific filtering.
