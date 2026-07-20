#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

OUTPUT="results/final_report/HG001_pipeline_metrics.txt"

INPUT_VCF="results/variants/normalized/HG001.pass.normalized.vcf.gz"
ANNOTATED_VCF="results/annotation/HG001.bcftools_csq.vcf.gz"
HAPPY_WHOLE="results/benchmarking/happy/HG001_chr20.summary.csv"
HAPPY_CALLABLE="results/benchmarking/happy_callable_restricted/HG001_chr20_depth3.summary.csv"
CALLABLE_BED="results/benchmarking/callable/HG001_chr20.depth3_GIAB.bed"

BAM="$(find results/alignment -type f -name '*.bam' | head -1)"

if [[ -z "${BAM}" ]]; then
    echo "ERROR: No BAM found in results/alignment" >&2
    exit 1
fi

TOTAL_VARIANTS=$(bcftools view -H "$INPUT_VCF" | wc -l | tr -d ' ')
SNPS=$(bcftools view -H -v snps "$INPUT_VCF" | wc -l | tr -d ' ')
INDELS=$(bcftools view -H -v indels "$INPUT_VCF" | wc -l | tr -d ' ')

ANNOTATED=$(bcftools query -f '%INFO/BCSQ\n' "$ANNOTATED_VCF" \
    | awk '$1!="." {n++} END {print n+0}')

CALLABLE_INTERVALS=$(wc -l < "$CALLABLE_BED" | tr -d ' ')
CALLABLE_BASES=$(awk '{sum += $3-$2} END {print sum+0}' "$CALLABLE_BED")

{
    echo "HG001 GERMLINE VARIANT PIPELINE — FINAL METRICS"
    echo "================================================"
    echo
    echo "Project"
    echo "-------"
    echo "Sample: HG001 / NA12878"
    echo "Reference assembly: GRCh38"
    echo "Analysis region: chr20"
    echo "Input size: approximately 100,000 paired-end reads"
    echo
    echo "Alignment"
    echo "---------"
    echo "BAM: $BAM"
    samtools flagstat "$BAM"
    echo
    echo "Coverage"
    echo "--------"
    samtools coverage -r chr20 "$BAM"
    echo
    echo "Variant calls"
    echo "-------------"
    echo "Total normalized PASS variants: $TOTAL_VARIANTS"
    echo "SNPs: $SNPS"
    echo "INDELs: $INDELS"
    echo
    echo "Functional annotation"
    echo "---------------------"
    echo "Variants containing BCSQ annotation: $ANNOTATED"
    awk -v a="$ANNOTATED" -v t="$TOTAL_VARIANTS" \
        'BEGIN {printf "Annotated percentage: %.2f%%\n", (a/t)*100}'
    echo
    echo "Callable-region definition"
    echo "--------------------------"
    echo "Minimum depth: 3"
    echo "Minimum mapping quality: 20"
    echo "Minimum base quality: 20"
    echo "Callable GIAB intervals: $CALLABLE_INTERVALS"
    echo "Callable GIAB bases: $CALLABLE_BASES"
    echo
    echo "Whole-chromosome GIAB benchmark"
    echo "-------------------------------"
    cat "$HAPPY_WHOLE"
    echo
    echo "Callable-region GIAB benchmark"
    echo "------------------------------"
    cat "$HAPPY_CALLABLE"
} > "$OUTPUT"

echo "Created: $OUTPUT"
