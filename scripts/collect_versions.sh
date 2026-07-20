#!/usr/bin/env bash

set -u

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

OUTPUT="results/final_report/software_versions.txt"

{
    echo "GERMLINE PIPELINE SOFTWARE VERSIONS"
    echo "==================================="
    echo
    echo "Generated: $(date)"
    echo "Operating system: $(uname -a)"
    echo
    echo "Nextflow:"
    nextflow -version 2>&1 || true
    echo
    echo "Java:"
    java -version 2>&1 || true
    echo
    echo "BWA:"
    bwa 2>&1 | head -5 || true
    echo
    echo "SAMtools:"
    samtools --version | head -2 || true
    echo
    echo "BCFtools:"
    bcftools --version | head -2 || true
    echo
    echo "GATK:"
    gatk --version 2>&1 || true
    echo
    echo "FastQC:"
    fastqc --version 2>&1 || true
    echo
    echo "fastp:"
    fastp --version 2>&1 || true
    echo
    echo "MultiQC:"
    multiqc --version 2>&1 || true
    echo
    echo "mosdepth:"
    mosdepth --version 2>&1 || true
    echo
    echo "bedtools:"
    bedtools --version 2>&1 || true
    echo
    echo "Docker:"
    docker --version 2>&1 || true
    echo
    echo "hap.py container:"
    echo "quay.io/biocontainers/hap.py:0.3.15--py27hcb73b3d_0"
    echo
    echo "Annotation:"
    echo "bcftools csq"
    echo "Ensembl GRCh38 release 116 GFF3"
    echo
    echo "Truth set:"
    echo "GIAB HG001 GRCh38 v4.2.1"
} > "$OUTPUT"

echo "Created: $OUTPUT"
