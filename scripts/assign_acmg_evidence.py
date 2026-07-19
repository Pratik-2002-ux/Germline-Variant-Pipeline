#!/usr/bin/env python3

import argparse
import json
from pathlib import Path

import pandas as pd


LOF_CONSEQUENCES = {
    "frameshift_variant",
    "stop_gained",
    "splice_acceptor_variant",
    "splice_donor_variant",
    "start_lost",
    "transcript_ablation",
}

CLINVAR_PATHOGENIC_TERMS = {
    "pathogenic",
    "likely_pathogenic",
    "pathogenic/likely_pathogenic",
    "likely_pathogenic/pathogenic",
}

CLINVAR_BENIGN_TERMS = {
    "benign",
    "likely_benign",
    "benign/likely_benign",
    "likely_benign/benign",
}


def clean_text(value) -> str:
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value == ".":
        return ""

    return value


def normalized_significance(value) -> str:
    return (
        clean_text(value)
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )


def safe_int(value):
    try:
        return int(float(clean_text(value)))
    except (TypeError, ValueError):
        return None


def parse_alt_depth(value):
    text = clean_text(value)

    if not text:
        return None

    try:
        values = [int(item) for item in text.split(",")]
    except ValueError:
        return None

    if len(values) < 2:
        return None

    return sum(values[1:])


def evaluate_variant(row: pd.Series) -> dict:
    consequence = clean_text(row.get("primary_consequence"))
    impact = clean_text(row.get("impact")).upper()
    clinvar_sig = normalized_significance(
        row.get("clinvar_significance")
    )

    depth = safe_int(row.get("depth"))
    genotype_quality = safe_int(row.get("genotype_quality"))
    alt_depth = parse_alt_depth(row.get("allele_depth"))

    evidence_candidates = []
    review_flags = []
    rationale = []
    technical_flags = []

    if consequence in LOF_CONSEQUENCES and impact == "HIGH":
        evidence_candidates.append("PVS1_CANDIDATE")

        review_flags.extend(
            [
                "CONFIRM_GENE_DISEASE_VALIDITY",
                "CONFIRM_LOF_DISEASE_MECHANISM",
                "REVIEW_TRANSCRIPT_RELEVANCE",
                "ASSESS_NMD_OR_CRITICAL_REGION",
            ]
        )

        rationale.append(
            f"High-impact predicted loss-of-function consequence: "
            f"{consequence}. PVS1 is not assigned automatically."
        )

    if clinvar_sig in CLINVAR_PATHOGENIC_TERMS:
        review_flags.append(
            "REVIEW_CLINVAR_PATHOGENIC_EVIDENCE"
        )

        rationale.append(
            "ClinVar contains a pathogenic or likely pathogenic "
            "assertion; review the underlying submitter evidence "
            "independently."
        )

    elif clinvar_sig in CLINVAR_BENIGN_TERMS:
        review_flags.append(
            "REVIEW_CLINVAR_BENIGN_EVIDENCE"
        )

        rationale.append(
            "ClinVar contains a benign or likely benign assertion; "
            "review the underlying submitter evidence independently."
        )

    elif clinvar_sig:
        review_flags.append("REVIEW_CLINVAR_ASSERTION")

        rationale.append(
            f"ClinVar significance requires manual review: "
            f"{clinvar_sig}."
        )

    if depth is None:
        technical_flags.append("DEPTH_MISSING")
    elif depth < 10:
        technical_flags.append("LOW_DEPTH")

    if genotype_quality is None:
        technical_flags.append("GENOTYPE_QUALITY_MISSING")
    elif genotype_quality < 20:
        technical_flags.append("LOW_GENOTYPE_QUALITY")

    if alt_depth is None:
        technical_flags.append("ALT_DEPTH_MISSING")
    elif alt_depth < 3:
        technical_flags.append("LOW_ALT_READ_SUPPORT")

    technical_confidence = (
        "PASS"
        if not technical_flags
        else "REVIEW_REQUIRED"
    )

    missing_evidence = []

    population_columns = {
        "gnomad_af",
        "population_af",
        "max_af",
        "allele_frequency",
    }

    prediction_columns = {
        "revel",
        "cadd",
        "alphamissense",
        "spliceai",
    }

    if not population_columns.intersection(row.index):
        missing_evidence.append("POPULATION_FREQUENCY")

    if not prediction_columns.intersection(row.index):
        missing_evidence.append(
            "CALIBRATED_COMPUTATIONAL_PREDICTION"
        )

    return {
        "acmg_evidence_candidates": (
            ";".join(evidence_candidates) or "."
        ),
        "acmg_review_flags": (
            ";".join(sorted(set(review_flags))) or "."
        ),
        "missing_evidence_types": (
            ";".join(missing_evidence) or "."
        ),
        "technical_confidence": technical_confidence,
        "technical_review_flags": (
            ";".join(technical_flags) or "."
        ),
        "alternate_read_depth": (
            alt_depth if alt_depth is not None else "."
        ),
        "acmg_support_rationale": (
            " ".join(rationale)
            or (
                "No ACMG-supporting evidence candidate detected "
                "from available fields."
            )
        ),
        "automated_classification": "NOT_PERFORMED",
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Generate transparent ACMG-supporting evidence "
            "candidates and technical review flags."
        )
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Prioritized TSV input file",
    )

    parser.add_argument(
        "--output-tsv",
        required=True,
        help="Output ACMG evidence TSV",
    )

    parser.add_argument(
        "--output-json",
        required=True,
        help="Output summary JSON",
    )

    args = parser.parse_args()

    input_path = Path(args.input)
    output_tsv = Path(args.output_tsv)
    output_json = Path(args.output_json)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    df = pd.read_csv(
        input_path,
        sep="\t",
        dtype=str,
        keep_default_na=False,
    )

    required_columns = {
        "sample",
        "chrom",
        "pos",
        "ref",
        "alt",
        "impact",
        "primary_consequence",
        "clinvar_significance",
        "depth",
        "genotype_quality",
        "allele_depth",
    }

    missing_columns = sorted(
        required_columns - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            "Input TSV is missing required columns: "
            + ", ".join(missing_columns)
        )

    evidence_df = df.apply(
        evaluate_variant,
        axis=1,
        result_type="expand",
    )

    result = pd.concat(
        [df, evidence_df],
        axis=1,
    )

    output_tsv.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_json.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        output_tsv,
        sep="\t",
        index=False,
    )

    pvs1_mask = (
        result["acmg_evidence_candidates"]
        .str.contains(
            "PVS1_CANDIDATE",
            regex=False,
            na=False,
        )
    )

    technical_pass_mask = (
        result["technical_confidence"] == "PASS"
    )

    candidate_counts = (
        result["acmg_evidence_candidates"]
        .value_counts(dropna=False)
        .to_dict()
    )

    technical_counts = (
        result["technical_confidence"]
        .value_counts(dropna=False)
        .to_dict()
    )

    summary = {
        "input_file": str(input_path),
        "total_variants": int(len(result)),
        "variants_with_evidence_candidates": int(
            (
                result["acmg_evidence_candidates"] != "."
            ).sum()
        ),
        "pvs1_candidate_variants": int(
            pvs1_mask.sum()
        ),
        "pvs1_candidates_passing_technical_filters": int(
            (pvs1_mask & technical_pass_mask).sum()
        ),
        "pvs1_candidates_requiring_technical_review": int(
            (pvs1_mask & ~technical_pass_mask).sum()
        ),
        "automated_final_classification_performed": False,
        "candidate_counts": {
            str(key): int(value)
            for key, value in candidate_counts.items()
        },
        "technical_confidence_counts": {
            str(key): int(value)
            for key, value in technical_counts.items()
        },
        "technical_thresholds": {
            "minimum_depth": 10,
            "minimum_genotype_quality": 20,
            "minimum_alternate_read_depth": 3,
        },
        "limitations": [
            (
                "PVS1 candidates require gene-disease mechanism, "
                "transcript and NMD review."
            ),
            "PP5 and BP6 are not applied.",
            (
                "PM2 is not applied without population-frequency "
                "evidence."
            ),
            (
                "PP3 and BP4 are not applied without calibrated "
                "prediction evidence."
            ),
            (
                "Technical confidence flags are screening aids and "
                "do not replace manual variant review."
            ),
            (
                "Results are research-use evidence support and "
                "require expert review."
            ),
        ],
    }

    with output_json.open(
        "w",
        encoding="utf-8",
    ) as handle:
        json.dump(
            summary,
            handle,
            indent=2,
        )

    print(f"Processed variants: {len(result)}")
    print(
        "PVS1 candidates:",
        summary["pvs1_candidate_variants"],
    )
    print(
        "PVS1 technical PASS:",
        summary[
            "pvs1_candidates_passing_technical_filters"
        ],
    )
    print(
        "PVS1 requiring review:",
        summary[
            "pvs1_candidates_requiring_technical_review"
        ],
    )
    print(f"TSV written: {output_tsv}")
    print(f"JSON written: {output_json}")


if __name__ == "__main__":
    main()
