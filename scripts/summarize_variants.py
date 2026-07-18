#!/usr/bin/env python3
"""Create a compact, factual per-sample germline variant QC summary."""

import argparse
import csv
import gzip
import json
from pathlib import Path


def records(path: str):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith("#"):
                yield line.rstrip("\n").split("\t")


def count(path: str) -> int:
    return sum(1 for _ in records(path))


def filtered_count(path: str) -> int:
    return sum(1 for row in records(path) if row[6] not in {"PASS", "."})


def genotype_means(path: str):
    depths, qualities = [], []
    for row in records(path):
        if len(row) < 10:
            continue
        keys, values = row[8].split(":"), row[9].split(":")
        sample = dict(zip(keys, values))
        for key, target in (("DP", depths), ("GQ", qualities)):
            try:
                target.append(float(sample[key]))
            except (KeyError, TypeError, ValueError):
                pass
    mean = lambda values: round(sum(values) / len(values), 3) if values else None
    return mean(depths), mean(qualities)


def parse_stats(path: str):
    snps = indels = None
    titv = None
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if fields[:3] == ["SN", "0", "number of SNPs:"]:
                snps = int(fields[3])
            elif fields[:3] == ["SN", "0", "number of indels:"]:
                indels = int(fields[3])
            elif fields[:2] == ["TSTV", "0"] and len(fields) > 4:
                try:
                    titv = float(fields[4])
                except ValueError:
                    pass
    return snps, indels, titv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", required=True)
    parser.add_argument("--raw", required=True)
    parser.add_argument("--normalized", required=True)
    parser.add_argument("--filtered", required=True)
    parser.add_argument("--pass-vcf", required=True)
    parser.add_argument("--stats", required=True)
    parser.add_argument("--tsv", required=True)
    parser.add_argument("--json", required=True)
    args = parser.parse_args()

    snps, indels, titv = parse_stats(args.stats)
    mean_dp, mean_gq = genotype_means(args.pass_vcf)
    summary = {
        "sample_id": args.sample,
        "total_raw_variants": count(args.raw),
        "normalized_variants": count(args.normalized),
        "snp_count": snps,
        "indel_count": indels,
        "pass_variants": count(args.pass_vcf),
        "filtered_variants": filtered_count(args.filtered),
        "ti_tv": titv,
        "mean_depth": mean_dp,
        "mean_genotype_quality": mean_gq,
    }
    Path(args.json).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with open(args.tsv, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=summary.keys(), delimiter="\t")
        writer.writeheader()
        writer.writerow(summary)


if __name__ == "__main__":
    main()
