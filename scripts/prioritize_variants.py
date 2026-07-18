#!/usr/bin/env python3

import argparse
import csv
import gzip
import json
import re
from collections import Counter
from pathlib import Path


CLINVAR_SCORE = {
    "Pathogenic": 50,
    "Likely_pathogenic": 40,
    "Pathogenic/Likely_pathogenic": 45,
    "Conflicting_classifications_of_pathogenicity": 15,
    "Uncertain_significance": 10,
    "Likely_benign": -10,
    "Benign/Likely_benign": -15,
    "Benign": -20,
}

REVIEW_SCORE = {
    "practice_guideline": 20,
    "reviewed_by_expert_panel": 15,
    "criteria_provided,_multiple_submitters,_no_conflicts": 10,
    "criteria_provided,_conflicting_classifications": 5,
    "criteria_provided,_single_submitter": 3,
    "no_assertion_criteria_provided": 0,
    "no_assertion_provided": 0,
}

IMPACT_SCORE = {
    "HIGH": 25,
    "MODERATE": 15,
    "LOW": 5,
    "MODIFIER": 0,
}

CONSEQUENCE_SCORE = {
    "transcript_ablation": 25,
    "splice_acceptor_variant": 25,
    "splice_donor_variant": 25,
    "stop_gained": 25,
    "frameshift_variant": 25,
    "stop_lost": 22,
    "start_lost": 22,
    "inframe_insertion": 15,
    "inframe_deletion": 15,
    "missense_variant": 12,
    "protein_altering_variant": 10,
    "splice_region_variant": 8,
    "synonymous_variant": 2,
    "intron_variant": 0,
    "intergenic_region": 0,
}


def open_text(path):
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path, "r", encoding="utf-8")


def parse_info(text):
    info = {}
    if not text or text == ".":
        return info

    for item in text.split(";"):
        if "=" in item:
            key, value = item.split("=", 1)
            info[key] = value
        else:
            info[item] = "True"

    return info


def safe_float(value):
    if value in (None, "", "."):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def safe_int(value):
    number = safe_float(value)
    return int(number) if number is not None else None


def parse_sample(format_text, sample_text):
    if not format_text or format_text == "." or not sample_text:
        return {}

    keys = format_text.split(":")
    values = sample_text.split(":")
    return dict(zip(keys, values))


def clinvar_score(value):
    if not value or value == ".":
        return 0

    normalized = value.replace(" ", "_")

    if normalized in CLINVAR_SCORE:
        return CLINVAR_SCORE[normalized]

    scores = []
    for part in re.split(r"[|,]", normalized):
        if part in CLINVAR_SCORE:
            scores.append(CLINVAR_SCORE[part])

    return max(scores) if scores else 0


def review_score(value):
    if not value or value == ".":
        return 0

    normalized = value.replace(" ", "_")

    if normalized in REVIEW_SCORE:
        return REVIEW_SCORE[normalized]

    return max(
        (score for label, score in REVIEW_SCORE.items() if label in normalized),
        default=0,
    )


def parse_ann(ann_text):
    empty = {
        "consequence": ".",
        "primary_consequence": ".",
        "impact": ".",
        "gene_name": ".",
        "gene_id": ".",
        "feature_id": ".",
        "hgvs_c": ".",
        "hgvs_p": ".",
    }

    if not ann_text or ann_text == ".":
        return empty

    annotations = []

    for annotation in ann_text.split(","):
        fields = annotation.split("|")
        fields += [""] * (16 - len(fields))

        consequence = fields[1] or "."
        impact = fields[2] or "MODIFIER"
        consequence_terms = consequence.split("&")

        primary_consequence = max(
            consequence_terms,
            key=lambda term: CONSEQUENCE_SCORE.get(term, 0),
        )

        annotations.append(
            {
                "consequence": consequence,
                "primary_consequence": primary_consequence,
                "impact": impact,
                "gene_name": fields[3] or ".",
                "gene_id": fields[4] or ".",
                "feature_id": fields[6] or ".",
                "hgvs_c": fields[9] or ".",
                "hgvs_p": fields[10] or ".",
            }
        )

    return max(
        annotations,
        key=lambda item: (
            IMPACT_SCORE.get(item["impact"], 0),
            CONSEQUENCE_SCORE.get(item["primary_consequence"], 0),
        ),
    )


def quality_score(qual, dp, gq):
    score = 0

    if qual is not None:
        if qual >= 100:
            score += 5
        elif qual >= 30:
            score += 3

    if dp is not None:
        if dp >= 20:
            score += 5
        elif dp >= 10:
            score += 3
        elif dp < 5:
            score -= 5

    if gq is not None:
        if gq >= 30:
            score += 5
        elif gq >= 20:
            score += 3
        elif gq < 10:
            score -= 5

    return score


def priority_tier(score):
    if score >= 70:
        return "Tier_1_High"
    if score >= 40:
        return "Tier_2_Moderate"
    if score >= 15:
        return "Tier_3_Review"
    return "Tier_4_Low"


def main():
    parser = argparse.ArgumentParser(
        description="Research-use germline variant prioritization"
    )
    parser.add_argument("--vcf", required=True, type=Path)
    parser.add_argument("--output-tsv", required=True, type=Path)
    parser.add_argument("--summary-json", required=True, type=Path)
    parser.add_argument("--sample-id", required=True)
    args = parser.parse_args()

    if not args.vcf.exists():
        raise FileNotFoundError(f"Input VCF not found: {args.vcf}")

    rows = []
    sample_name = args.sample_id

    with open_text(args.vcf) as handle:
        for line in handle:
            if line.startswith("##"):
                continue

            if line.startswith("#CHROM"):
                header = line.rstrip("\n").split("\t")
                if len(header) > 9:
                    sample_name = header[9]
                continue

            fields = line.rstrip("\n").split("\t")
            if len(fields) < 8:
                continue

            chrom, pos, variant_id, ref, alt, qual_text, filt, info_text = fields[:8]
            format_text = fields[8] if len(fields) > 8 else "."
            sample_text = fields[9] if len(fields) > 9 else "."

            info = parse_info(info_text)
            sample = parse_sample(format_text, sample_text)
            ann = parse_ann(info.get("ANN", "."))

            qual = safe_float(qual_text)
            dp = safe_int(sample.get("DP") or info.get("DP"))
            gq = safe_int(sample.get("GQ"))

            c_score = clinvar_score(info.get("CLNSIG", "."))
            r_score = review_score(info.get("CLNREVSTAT", "."))
            i_score = IMPACT_SCORE.get(ann["impact"], 0)
            consequence_value = CONSEQUENCE_SCORE.get(
                ann["primary_consequence"], 0
            )
            q_score = quality_score(qual, dp, gq)

            total_score = (
                c_score
                + r_score
                + i_score
                + consequence_value
                + q_score
            )

            rows.append(
                {
                    "sample": sample_name,
                    "chrom": chrom,
                    "pos": int(pos),
                    "ref": ref,
                    "alt": alt,
                    "variant_id": variant_id,
                    "filter": filt,
                    "qual": qual_text,
                    "genotype": sample.get("GT", "."),
                    "depth": dp if dp is not None else ".",
                    "genotype_quality": gq if gq is not None else ".",
                    "allele_depth": sample.get("AD", "."),
                    "gene": ann["gene_name"],
                    "gene_id": ann["gene_id"],
                    "impact": ann["impact"],
                    "consequence": ann["consequence"],
                    "primary_consequence": ann["primary_consequence"],
                    "transcript": ann["feature_id"],
                    "hgvs_c": ann["hgvs_c"],
                    "hgvs_p": ann["hgvs_p"],
                    "clinvar_allele_id": info.get("ALLELEID", "."),
                    "rs_id": info.get("RS", "."),
                    "clinvar_significance": info.get("CLNSIG", "."),
                    "clinvar_review_status": info.get("CLNREVSTAT", "."),
                    "clinvar_condition": info.get("CLNDN", "."),
                    "clinvar_disease_database": info.get("CLNDISDB", "."),
                    "clinvar_variant_type": info.get("CLNVC", "."),
                    "clinvar_score": c_score,
                    "review_score": r_score,
                    "impact_score": i_score,
                    "consequence_score": consequence_value,
                    "quality_score": q_score,
                    "priority_score": total_score,
                    "priority_tier": priority_tier(total_score),
                }
            )

    rows.sort(
        key=lambda row: (
            -row["priority_score"],
            row["chrom"],
            row["pos"],
        )
    )

    args.output_tsv.parent.mkdir(parents=True, exist_ok=True)
    args.summary_json.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(rows[0].keys()) if rows else []

    with open(args.output_tsv, "w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=fieldnames,
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerows(rows)

    matched = sum(
        row["clinvar_allele_id"] not in ("", ".")
        for row in rows
    )

    summary = {
        "sample": sample_name,
        "input_vcf": str(args.vcf),
        "total_variants": len(rows),
        "clinvar_matched_variants": matched,
        "priority_tiers": dict(
            Counter(row["priority_tier"] for row in rows)
        ),
        "snpeff_impacts": dict(
            Counter(row["impact"] for row in rows)
        ),
        "clinvar_significance": dict(
            Counter(
                row["clinvar_significance"]
                for row in rows
                if row["clinvar_significance"] not in ("", ".")
            )
        ),
        "disclaimer": (
            "Research-use prioritization only. Scores are heuristic and are "
            "not ACMG classifications, diagnoses, or clinical recommendations."
        ),
    }

    with open(args.summary_json, "w", encoding="utf-8") as output:
        json.dump(summary, output, indent=2)

    print(f"Processed variants: {len(rows)}")
    print(f"ClinVar matched variants: {matched}")
    print(f"Prioritized TSV: {args.output_tsv}")
    print(f"Summary JSON: {args.summary_json}")


if __name__ == "__main__":
    main()
