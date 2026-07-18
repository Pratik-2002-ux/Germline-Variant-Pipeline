#!/usr/bin/env bash
set -euo pipefail

outdir="${1:-results}"
sample="${2:-HG001}"

required=(
  "${outdir}/variants/gvcf/${sample}.g.vcf.gz"
  "${outdir}/variants/gvcf/${sample}.g.vcf.gz.tbi"
  "${outdir}/variants/raw/${sample}.raw.vcf.gz"
  "${outdir}/variants/raw/${sample}.raw.vcf.gz.tbi"
  "${outdir}/variants/normalized/${sample}.normalized.vcf.gz"
  "${outdir}/variants/filtered/${sample}.filtered.vcf.gz"
  "${outdir}/variants/pass/${sample}.pass.vcf.gz"
  "${outdir}/variants/pass/${sample}.pass.vcf.gz.tbi"
  "${outdir}/variants/stats/${sample}.bcftools.stats.txt"
  "${outdir}/variants/stats/${sample}.variant_eval.txt"
  "${outdir}/variants/stats/${sample}.variant_summary.tsv"
  "${outdir}/variants/stats/${sample}.variant_summary.json"
  "${outdir}/multiqc/multiqc_report.html"
)

for path in "${required[@]}"; do
  test -s "${path}" || { echo "Missing or empty required output: ${path}" >&2; exit 1; }
done

for vcf in \
  "${outdir}/variants/gvcf/${sample}.g.vcf.gz" \
  "${outdir}/variants/raw/${sample}.raw.vcf.gz" \
  "${outdir}/variants/normalized/${sample}.normalized.vcf.gz" \
  "${outdir}/variants/filtered/${sample}.filtered.vcf.gz" \
  "${outdir}/variants/pass/${sample}.pass.vcf.gz"; do
  bcftools index --stats "${vcf}" >/dev/null
  test "$(bcftools query -l "${vcf}")" = "${sample}"
  bcftools view --header-only "${vcf}" | grep -q '^##contig=<ID=chr20,length=64444167>'
done

python3 - "${outdir}/variants/stats/${sample}.variant_summary.json" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as handle:
    summary = json.load(handle)
assert summary["total_raw_variants"] >= summary["pass_variants"] > 0
assert summary["snp_count"] > 0
assert summary["indel_count"] > 0
PY

echo "v0.3 output validation passed for ${sample}"
