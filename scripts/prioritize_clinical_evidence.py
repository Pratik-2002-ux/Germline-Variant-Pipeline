#!/usr/bin/env python3

"""
Evidence-aware prioritization of germline variants.

This module supports clinical review but does not assign ACMG/AMP
pathogenicity classifications or provide a clinical diagnosis.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


MISSING_VALUES = {
    "",
    ".",
    "-",
    "na",
    "n/a",
    "nan",
    "none",
    "null",
    "not_available",
    "not available",
    "unknown",
}


COLUMN_ALIASES = {
    "chrom": [
        "CHROM",
        "#CHROM",
        "chrom",
        "chromosome",
    ],
    "pos": [
        "POS",
        "position",
        "pos",
    ],
    "ref": [
        "REF",
        "ref",
    ],
    "alt": [
        "ALT",
        "alt",
    ],
    "gene": [
        "GENE",
        "Gene",
        "gene",
        "gene_name",
        "SYMBOL",
        "Gene_Name",
    ],
    "consequence": [
        "Consequence",
        "consequence",
        "ANN_Consequence",
        "effect",
        "Effect",
        "Annotation",
    ],
    "impact": [
        "IMPACT",
        "Impact",
        "impact",
        "ANN_Impact",
    ],
    "clinvar": [
        "clinvar_significance",
        "CLNSIG",
        "ClinVar",
        "clinvar",
        "clinical_significance",
        "CLINVAR_CLNSIG",
    ],
    "filter": [
        "FILTER",
        "filter",
        "Filter",
    ],
    "pvs1": [
        "PVS1",
        "pvs1",
        "PVS1_CANDIDATE",
        "pvs1_candidate",
    ],
    "acmg_evidence": [
        "acmg_evidence_candidates",
        "ACMG_EVIDENCE",
        "acmg_evidence",
        "candidate_evidence",
        "evidence_codes",
        "supporting_evidence",
    ],
    "technical_flags": [
        "technical_review_flags",
        "acmg_review_flags",
        "TECHNICAL_FLAGS",
        "technical_flags",
        "review_flags",
    ],
    "technical_confidence": [
        "TECHNICAL_CONFIDENCE",
        "technical_confidence",
        "confidence",
    ],
    "depth": [
        "DP",
        "depth",
        "read_depth",
    ],
    "genotype_quality": [
        "GQ",
        "genotype_quality",
    ],
    "allele_depth": [
        "AD",
        "allele_depth",
        "alt_depth",
    ],
    "population_frequency": [
        "AF",
        "gnomAD_AF",
        "population_frequency",
        "gnomad_af",
        "MAX_AF",
    ],
}


HIGH_IMPACT_TERMS = {
    "transcript_ablation",
    "splice_acceptor_variant",
    "splice_donor_variant",
    "stop_gained",
    "frameshift_variant",
    "stop_lost",
    "start_lost",
    "exon_loss_variant",
}


MODERATE_IMPACT_TERMS = {
    "missense_variant",
    "inframe_insertion",
    "inframe_deletion",
    "protein_altering_variant",
}


LOW_IMPACT_TERMS = {
    "synonymous_variant",
    "stop_retained_variant",
    "start_retained_variant",
    "splice_region_variant",
}


TECHNICAL_PENALTIES = {
    "LOW_DEPTH": -2.0,
    "LOW_ALT_READ_SUPPORT": -2.0,
    "LOW_GENOTYPE_QUALITY": -2.0,
    "ALLELE_BALANCE_WARNING": -1.0,
    "MULTIALLELIC_SITE": -0.5,
    "FILTERED_VARIANT": -2.0,
}


def normalize(value: Any) -> str:
    if value is None:
        return ""

    text = str(value).strip()

    if text.lower() in MISSING_VALUES:
        return ""

    return text


def split_values(value: Any) -> list[str]:
    text = normalize(value)

    if not text:
        return []

    parts = re.split(r"[,;|&]+", text)

    return [
        part.strip()
        for part in parts
        if normalize(part)
    ]


def first_available(
    row: dict[str, Any],
    aliases: Iterable[str],
) -> str:
    for alias in aliases:
        if alias in row:
            value = normalize(row.get(alias))

            if value:
                return value

    return ""


def parse_float(value: Any) -> float | None:
    text = normalize(value)

    if not text:
        return None

    try:
        number = float(text)

        if math.isnan(number) or math.isinf(number):
            return None

        return number
    except ValueError:
        return None


def truthy(value: Any) -> bool:
    text = normalize(value).lower()

    return text in {
        "1",
        "true",
        "yes",
        "y",
        "candidate",
        "pvs1",
        "pvs1_candidate",
        "present",
    }


def variant_identifier(row: dict[str, Any]) -> str:
    chrom = first_available(row, COLUMN_ALIASES["chrom"])
    pos = first_available(row, COLUMN_ALIASES["pos"])
    ref = first_available(row, COLUMN_ALIASES["ref"])
    alt = first_available(row, COLUMN_ALIASES["alt"])

    if chrom and pos and ref and alt:
        return f"{chrom}:{pos}:{ref}>{alt}"

    for candidate in [
        "variant_id",
        "Variant_ID",
        "ID",
        "id",
    ]:
        value = normalize(row.get(candidate))

        if value:
            return value

    return "UNRESOLVED_VARIANT"


def consequence_terms(value: Any) -> set[str]:
    terms = set()

    for item in split_values(value):
        normalized = item.strip().lower().replace(" ", "_")
        terms.add(normalized)

    return terms


def classify_consequence(
    consequence: str,
    impact: str,
) -> tuple[str, float, list[str]]:
    terms = consequence_terms(consequence)
    impact_upper = normalize(impact).upper()
    reasons: list[str] = []

    if terms.intersection(HIGH_IMPACT_TERMS) or impact_upper == "HIGH":
        reasons.append("High-impact molecular consequence")
        return "HIGH", 3.0, reasons

    if terms.intersection(MODERATE_IMPACT_TERMS) or impact_upper == "MODERATE":
        reasons.append("Moderate-impact molecular consequence")
        return "MODERATE", 2.0, reasons

    if terms.intersection(LOW_IMPACT_TERMS) or impact_upper == "LOW":
        reasons.append("Low-impact molecular consequence")
        return "LOW", 0.5, reasons

    if impact_upper == "MODIFIER":
        return "MODIFIER", 0.0, reasons

    return "UNRESOLVED", 0.0, reasons


def classify_clinvar(
    value: str,
) -> tuple[str, float, list[str]]:
    text = normalize(value).lower()
    reasons: list[str] = []

    if not text:
        return "UNAVAILABLE", 0.0, reasons

    normalized = re.sub(r"[_/]+", " ", text)

    if "conflicting" in normalized:
        reasons.append("Conflicting ClinVar interpretations")
        return "CONFLICTING", 1.0, reasons

    if (
        "pathogenic" in normalized
        and "likely pathogenic" not in normalized
    ):
        reasons.append("ClinVar pathogenic assertion present")
        return "PATHOGENIC", 5.0, reasons

    if "likely pathogenic" in normalized:
        reasons.append("ClinVar likely pathogenic assertion present")
        return "LIKELY_PATHOGENIC", 4.0, reasons

    if "uncertain significance" in normalized or "vus" in normalized:
        reasons.append("ClinVar uncertain-significance assertion present")
        return "UNCERTAIN_SIGNIFICANCE", 1.0, reasons

    if "likely benign" in normalized:
        return "LIKELY_BENIGN", -3.0, reasons

    if "benign" in normalized:
        return "BENIGN", -4.0, reasons

    return "OTHER", 0.0, reasons


def extract_evidence_codes(row: dict[str, Any]) -> list[str]:
    codes: set[str] = set()

    evidence_text = first_available(
        row,
        COLUMN_ALIASES["acmg_evidence"],
    )

    for item in split_values(evidence_text):
        code = item.upper().strip()

        if code:
            codes.add(code)

    pvs1_value = first_available(
        row,
        COLUMN_ALIASES["pvs1"],
    )

    if truthy(pvs1_value):
        codes.add("PVS1_CANDIDATE")

    for key, value in row.items():
        key_upper = key.upper()

        if key_upper.startswith(
            (
                "PVS",
                "PS",
                "PM",
                "PP",
                "BA",
                "BS",
                "BP",
            )
        ) and truthy(value):
            codes.add(key_upper)

    return sorted(codes)


def extract_technical_flags(row: dict[str, Any]) -> list[str]:
    flags: set[str] = set()

    flag_text = first_available(
        row,
        COLUMN_ALIASES["technical_flags"],
    )

    for item in split_values(flag_text):
        flag = (
            item.strip()
            .upper()
            .replace(" ", "_")
            .replace("-", "_")
        )

        if flag:
            flags.add(flag)

    filter_value = first_available(
        row,
        COLUMN_ALIASES["filter"],
    )

    if filter_value and filter_value.upper() not in {"PASS", "."}:
        flags.add("FILTERED_VARIANT")

    return sorted(flags)


def score_variant(
    row: dict[str, Any],
) -> dict[str, Any]:
    reasons: list[str] = []
    score = 0.0

    consequence = first_available(
        row,
        COLUMN_ALIASES["consequence"],
    )
    impact = first_available(
        row,
        COLUMN_ALIASES["impact"],
    )

    consequence_class, consequence_score, consequence_reasons = (
        classify_consequence(
            consequence,
            impact,
        )
    )

    score += consequence_score
    reasons.extend(consequence_reasons)

    clinvar_raw = first_available(
        row,
        COLUMN_ALIASES["clinvar"],
    )

    clinvar_class, clinvar_score, clinvar_reasons = classify_clinvar(
        clinvar_raw
    )

    score += clinvar_score
    reasons.extend(clinvar_reasons)

    evidence_codes = extract_evidence_codes(row)

    if "PVS1_CANDIDATE" in evidence_codes or "PVS1" in evidence_codes:
        score += 5.0
        reasons.append("PVS1 candidate evidence detected")

    non_pvs1_codes = [
        code
        for code in evidence_codes
        if code not in {"PVS1", "PVS1_CANDIDATE"}
    ]

    if non_pvs1_codes:
        evidence_bonus = min(len(non_pvs1_codes) * 0.5, 2.0)
        score += evidence_bonus
        reasons.append(
            f"{len(non_pvs1_codes)} additional candidate evidence code(s)"
        )

    filter_value = first_available(
        row,
        COLUMN_ALIASES["filter"],
    )

    if filter_value.upper() == "PASS":
        reasons.append("Variant passed upstream filtering")

    technical_flags = extract_technical_flags(row)

    biological_score = score
    technical_penalty = 0.0

    for flag in technical_flags:
        technical_penalty += TECHNICAL_PENALTIES.get(flag, -0.25)

    if technical_penalty:
        score += technical_penalty
        reasons.append(
            f"Technical review penalty {technical_penalty:g}"
        )

    technical_confidence = first_available(
        row,
        COLUMN_ALIASES["technical_confidence"],
    ).upper()

    if technical_confidence in {"HIGH", "HIGH_CONFIDENCE"}:
        score += 1.0
        reasons.append("High technical confidence")
    elif technical_confidence in {"LOW", "LOW_CONFIDENCE"}:
        score -= 1.0
        reasons.append("Low technical confidence")

    population_frequency = parse_float(
        first_available(
            row,
            COLUMN_ALIASES["population_frequency"],
        )
    )

    if population_frequency is not None:
        if population_frequency >= 0.05:
            score -= 4.0
            reasons.append("Common population frequency")
        elif population_frequency >= 0.01:
            score -= 2.0
            reasons.append("Population frequency above 1%")
        elif population_frequency <= 0.001:
            score += 1.0
            reasons.append("Rare population frequency")

    severe_technical_flags = {
        "LOW_DEPTH",
        "LOW_ALT_READ_SUPPORT",
        "LOW_GENOTYPE_QUALITY",
        "FILTERED_VARIANT",
    }

    severe_flag_count = len(
        severe_technical_flags.intersection(technical_flags)
    )

    if severe_flag_count >= 3:
        technical_status = "LOW_CONFIDENCE"
    elif severe_flag_count >= 1:
        technical_status = "REVIEW_REQUIRED"
    else:
        technical_status = "ACCEPTABLE"

    has_candidate_evidence = bool(evidence_codes)

    if has_candidate_evidence and severe_flag_count >= 3:
        priority = "TECHNICAL_REVIEW_REQUIRED"
        reasons.append(
            "Potentially important consequence requires technical "
            "validation before clinical prioritization"
        )
    elif score >= 7:
        priority = "HIGH_REVIEW_PRIORITY"
    elif score >= 4:
        priority = "MODERATE_REVIEW_PRIORITY"
    elif score >= 1:
        priority = "LOW_REVIEW_PRIORITY"
    else:
        priority = "BACKGROUND"

    gene = first_available(
        row,
        COLUMN_ALIASES["gene"],
    )

    return {
        "variant_id": variant_identifier(row),
        "chrom": first_available(row, COLUMN_ALIASES["chrom"]),
        "pos": first_available(row, COLUMN_ALIASES["pos"]),
        "ref": first_available(row, COLUMN_ALIASES["ref"]),
        "alt": first_available(row, COLUMN_ALIASES["alt"]),
        "gene": gene or "UNRESOLVED_GENE",
        "consequence": consequence,
        "consequence_class": consequence_class,
        "impact": impact,
        "clinvar_significance": clinvar_raw,
        "clinvar_category": clinvar_class,
        "candidate_evidence": ";".join(evidence_codes),
        "technical_flags": ";".join(technical_flags),
        "technical_confidence": technical_confidence,
        "population_frequency": (
            population_frequency
            if population_frequency is not None
            else ""
        ),
        "biological_score": round(biological_score, 3),
        "technical_penalty": round(technical_penalty, 3),
        "priority_score": round(score, 3),
        "technical_status": technical_status,
        "review_priority": priority,
        "prioritization_reasons": "; ".join(reasons),
    }


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")

        if reader.fieldnames is None:
            raise ValueError(f"No TSV header found in {path}")

        rows = [dict(row) for row in reader]

    return list(reader.fieldnames), rows


def write_tsv(
    path: Path,
    rows: list[dict[str, Any]],
    fieldnames: list[str],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
            delimiter="\t",
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as handle:
        json.dump(
            payload,
            handle,
            indent=2,
            ensure_ascii=False,
        )
        handle.write("\n")


def build_gene_summary(
    variants: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for variant in variants:
        grouped[variant["gene"]].append(variant)

    summary_rows = []

    for gene, gene_variants in grouped.items():
        priority_counts = Counter(
            variant["review_priority"]
            for variant in gene_variants
        )

        evidence_codes: set[str] = set()

        for variant in gene_variants:
            evidence_codes.update(
                split_values(variant["candidate_evidence"])
            )

        top_score = max(
            float(variant["priority_score"])
            for variant in gene_variants
        )

        summary_rows.append(
            {
                "gene": gene,
                "variant_count": len(gene_variants),
                "high_priority_count": priority_counts[
                    "HIGH_REVIEW_PRIORITY"
                ],
                "moderate_priority_count": priority_counts[
                    "MODERATE_REVIEW_PRIORITY"
                ],
                "technical_review_count": priority_counts[
                    "TECHNICAL_REVIEW_REQUIRED"
                ],
                "low_priority_count": priority_counts[
                    "LOW_REVIEW_PRIORITY"
                ],
                "background_count": priority_counts["BACKGROUND"],
                "top_priority_score": round(top_score, 3),
                "candidate_evidence": ";".join(
                    sorted(evidence_codes)
                ),
            }
        )

    return sorted(
        summary_rows,
        key=lambda row: (
            -row["high_priority_count"],
            -row["moderate_priority_count"],
            -row["technical_review_count"],
            -row["low_priority_count"],
            -row["top_priority_score"],
            row["gene"],
        ),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Generate evidence-aware germline variant prioritization "
            "outputs without assigning ACMG classifications."
        )
    )

    parser.add_argument("--sample-id", required=True)
    parser.add_argument("--evidence-tsv", required=True, type=Path)
    parser.add_argument("--evidence-summary", type=Path)
    parser.add_argument("--output-tsv", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--gene-summary-tsv", required=True, type=Path)
    parser.add_argument("--summary-json", required=True, type=Path)

    return parser


def main() -> None:
    args = build_parser().parse_args()

    _, input_rows = read_tsv(args.evidence_tsv)

    scored_variants = [
        score_variant(row)
        for row in input_rows
    ]

    priority_order = {
        "HIGH_REVIEW_PRIORITY": 0,
        "MODERATE_REVIEW_PRIORITY": 1,
        "TECHNICAL_REVIEW_REQUIRED": 2,
        "LOW_REVIEW_PRIORITY": 3,
        "BACKGROUND": 4,
    }

    scored_variants.sort(
        key=lambda variant: (
            priority_order[variant["review_priority"]],
            -float(variant["priority_score"]),
            variant["gene"],
            variant["variant_id"],
        )
    )

    priority_counts = Counter(
        variant["review_priority"]
        for variant in scored_variants
    )

    consequence_counts = Counter(
        variant["consequence_class"]
        for variant in scored_variants
    )

    clinvar_counts = Counter(
        variant["clinvar_category"]
        for variant in scored_variants
    )

    gene_summary = build_gene_summary(scored_variants)

    output_fields = [
        "variant_id",
        "chrom",
        "pos",
        "ref",
        "alt",
        "gene",
        "consequence",
        "consequence_class",
        "impact",
        "clinvar_significance",
        "clinvar_category",
        "candidate_evidence",
        "technical_flags",
        "technical_confidence",
        "population_frequency",
        "biological_score",
        "technical_penalty",
        "priority_score",
        "technical_status",
        "review_priority",
        "prioritization_reasons",
    ]

    gene_fields = [
        "gene",
        "variant_count",
        "high_priority_count",
        "moderate_priority_count",
        "technical_review_count",
        "low_priority_count",
        "background_count",
        "top_priority_score",
        "candidate_evidence",
    ]

    generated_at = datetime.now(timezone.utc).isoformat()

    summary = {
        "sample_id": args.sample_id,
        "generated_at": generated_at,
        "module": "evidence_prioritization",
        "module_version": "0.8.0",
        "total_variants": len(scored_variants),
        "priority_counts": dict(priority_counts),
        "consequence_counts": dict(consequence_counts),
        "clinvar_counts": dict(clinvar_counts),
        "genes_with_variants": len(gene_summary),
        "scoring_notice": (
            "Priority scores support manual review only. They are not "
            "ACMG/AMP pathogenicity classifications."
        ),
        "limitations": [
            (
                "Priority scoring is heuristic and must not be used as "
                "an independent clinical interpretation."
            ),
            (
                "Missing population, phenotype, segregation, functional, "
                "and curated disease-gene evidence may alter prioritization."
            ),
            (
                "Candidate ACMG evidence codes are not equivalent to a "
                "final ACMG/AMP classification."
            ),
        ],
    }

    report_payload = {
        "sample_id": args.sample_id,
        "generated_at": generated_at,
        "summary": summary,
        "prioritized_findings": scored_variants,
        "gene_summary": gene_summary,
    }

    write_tsv(
        args.output_tsv,
        scored_variants,
        output_fields,
    )

    write_json(
        args.output_json,
        report_payload,
    )

    write_tsv(
        args.gene_summary_tsv,
        gene_summary,
        gene_fields,
    )

    write_json(
        args.summary_json,
        summary,
    )

    print(
        f"Prioritized {len(scored_variants)} variants for "
        f"sample {args.sample_id}"
    )
    print(
        "Priority counts: "
        + ", ".join(
            f"{key}={priority_counts.get(key, 0)}"
            for key in [
                "HIGH_REVIEW_PRIORITY",
                "MODERATE_REVIEW_PRIORITY",
                "TECHNICAL_REVIEW_REQUIRED",
                "LOW_REVIEW_PRIORITY",
                "BACKGROUND",
            ]
        )
    )


if __name__ == "__main__":
    main()
