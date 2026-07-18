#!/usr/bin/env bash

set -euo pipefail

OUTDIR="${1:-data/truth_set}"
GIAB_BASE="https://ftp.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/NA12878_HG001/NISTv4.2.1/GRCh38"

FULL_VCF="${OUTDIR}/HG001_GRCh38_1_22_v4.2.1_benchmark.vcf.gz"
FULL_TBI="${FULL_VCF}.tbi"
FULL_BED="${OUTDIR}/HG001_GRCh38_1_22_v4.2.1_benchmark.bed"

CHR20_VCF="${OUTDIR}/HG001_GRCh38_chr20_v4.2.1_benchmark.vcf.gz"
CHR20_BED="${OUTDIR}/HG001_GRCh38_chr20_v4.2.1_benchmark.bed"

mkdir -p "$OUTDIR"

download_file() {
    local url="$1"
    local output="$2"

    if [[ -s "$output" ]]; then
        echo "Skipping existing file: $output"
    else
        echo "Downloading: $output"
        curl -4 -L --fail --retry 5 --retry-delay 5 \
            --show-error \
            -o "$output" \
            "$url"
    fi
}

download_file \
    "${GIAB_BASE}/HG001_GRCh38_1_22_v4.2.1_benchmark.vcf.gz" \
    "$FULL_VCF"

download_file \
    "${GIAB_BASE}/HG001_GRCh38_1_22_v4.2.1_benchmark.vcf.gz.tbi" \
    "$FULL_TBI"

download_file \
    "${GIAB_BASE}/HG001_GRCh38_1_22_v4.2.1_benchmark.bed" \
    "$FULL_BED"

echo "Validating compressed VCF..."
gzip -t "$FULL_VCF"

echo "Extracting chromosome 20 VCF..."
bcftools view \
    -r chr20 \
    -Oz \
    -o "$CHR20_VCF" \
    "$FULL_VCF"

tabix -f -p vcf "$CHR20_VCF"

echo "Extracting chromosome 20 benchmark regions..."
awk '$1 == "chr20"' "$FULL_BED" > "$CHR20_BED"

echo
echo "GIAB truth preparation complete."
echo "Truth variants: $(bcftools view -H "$CHR20_VCF" | wc -l | tr -d ' ')"
echo "BED intervals:  $(wc -l < "$CHR20_BED" | tr -d ' ')"
