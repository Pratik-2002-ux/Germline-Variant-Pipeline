#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


GENE_SUMMARY_COLUMNS = {
    "gene",
    "variant_count",
    "high_priority_count",
    "moderate_priority_count",
    "technical_review_count",
    "low_priority_count",
    "background_count",
    "top_priority_score",
    "candidate_evidence",
}

PRIORITY_CLASSES = {
    "HIGH_REVIEW_PRIORITY",
    "MODERATE_REVIEW_PRIORITY",
    "TECHNICAL_REVIEW_REQUIRED",
    "LOW_REVIEW_PRIORITY",
    "BACKGROUND",
}


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")

        if reader.fieldnames is None:
            raise ValueError(f"No TSV header found: {path}")

        return reader.fieldnames, list(reader)


def validate_gene_summary(path: Path) -> list[str]:
    errors: list[str] = []

    if not path.is_file():
        return [f"Missing gene-summary TSV: {path}"]

    try:
        fieldnames, rows = read_tsv(path)
    except Exception as exc:
        return [f"Cannot read gene-summary TSV: {exc}"]

    missing = GENE_SUMMARY_COLUMNS.difference(fieldnames)

    if missing:
        errors.append(
            "Gene-summary TSV is missing columns: "
            + ", ".join(sorted(missing))
        )
        return errors

    if not rows:
        errors.append("Gene-summary TSV contains no data rows.")
        return errors

    for line_number, row in enumerate(rows, start=2):
        gene = row.get("gene", "<unknown>")

        try:
            variant_count = int(row["variant_count"])

            category_total = sum(
                int(row[column])
                for column in (
                    "high_priority_count",
                    "moderate_priority_count",
                    "technical_review_count",
                    "low_priority_count",
                    "background_count",
                )
            )
        except (TypeError, ValueError, KeyError) as exc:
            errors.append(
                f"Invalid count value at line {line_number} "
                f"for gene {gene}: {exc}"
            )
            continue

        if variant_count != category_total:
            errors.append(
                f"Gene-count mismatch for {gene}: "
                f"variant_count={variant_count}, "
                f"category_total={category_total}"
            )

    return errors


def validate_prioritized_findings(path: Path) -> list[str]:
    errors: list[str] = []

    if not path.is_file():
        return [f"Missing prioritized-findings TSV: {path}"]

    try:
        fieldnames, rows = read_tsv(path)
    except Exception as exc:
        return [f"Cannot read prioritized-findings TSV: {exc}"]

    required = {"review_priority"}

    missing = required.difference(fieldnames)

    if missing:
        return [
            "Prioritized-findings TSV is missing columns: "
            + ", ".join(sorted(missing))
        ]

    if not rows:
        return ["Prioritized-findings TSV contains no variants."]

    observed = {
        row["review_priority"].strip()
        for row in rows
        if row.get("review_priority", "").strip()
    }

    unexpected = observed.difference(PRIORITY_CLASSES)

    if unexpected:
        errors.append(
            "Unexpected review-priority values: "
            + ", ".join(sorted(unexpected))
        )

    return errors


def validate_summary_json(
    summary_path: Path,
    prioritized_path: Path,
) -> list[str]:
    errors: list[str] = []

    if not summary_path.is_file():
        return [f"Missing prioritization-summary JSON: {summary_path}"]

    try:
        summary = json.loads(
            summary_path.read_text(encoding="utf-8")
        )
    except Exception as exc:
        return [f"Invalid prioritization-summary JSON: {exc}"]

    try:
        _, rows = read_tsv(prioritized_path)
    except Exception as exc:
        return [
            "Cannot compare prioritization summary with TSV: "
            f"{exc}"
        ]

    total_variants = len(rows)

    priority_counts: dict[str, int] = {
        priority_class: 0
        for priority_class in PRIORITY_CLASSES
    }

    for row in rows:
        priority_class = row.get("review_priority", "").strip()

        if priority_class in priority_counts:
            priority_counts[priority_class] += 1

    summary_total = summary.get("total_variants")

    if summary_total is not None:
        try:
            summary_total_int = int(summary_total)
        except (TypeError, ValueError):
            errors.append(
                "Summary total_variants is not an integer: "
                f"{summary_total!r}"
            )
        else:
            if summary_total_int != total_variants:
                errors.append(
                    "Total-variant mismatch: "
                    f"summary={summary_total_int}, "
                    f"prioritized_tsv={total_variants}"
                )

    summary_counts = (
        summary.get("review_priority_distribution")
        or summary.get("priority_counts")
        or {}
    )

    if summary_counts:
        for priority_class, observed_count in priority_counts.items():
            reported_count = summary_counts.get(priority_class, 0)

            try:
                reported_count_int = int(reported_count)
            except (TypeError, ValueError):
                errors.append(
                    f"Invalid JSON count for {priority_class}: "
                    f"{reported_count!r}"
                )
                continue

            if reported_count_int != observed_count:
                errors.append(
                    f"Priority-count mismatch for {priority_class}: "
                    f"summary={reported_count_int}, "
                    f"prioritized_tsv={observed_count}"
                )

    return errors


def validate_report_files(
    html_path: Path,
    json_path: Path,
) -> list[str]:
    errors: list[str] = []

    if not html_path.is_file():
        errors.append(f"Missing prioritized HTML report: {html_path}")
    else:
        html = html_path.read_text(
            encoding="utf-8",
            errors="replace",
        )

        required_text = (
            "Prioritized Clinical Variant Report",
            "Technical Review Count",
            "Priority scores support manual review only",
        )

        for text in required_text:
            if text not in html:
                errors.append(
                    f"HTML report missing required text: {text}"
                )

    if not json_path.is_file():
        errors.append(f"Missing prioritized JSON report: {json_path}")
    else:
        try:
            json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(
                f"Invalid prioritized JSON report: {exc}"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate v1.0 pipeline outputs."
    )

    parser.add_argument(
        "--results-dir",
        type=Path,
        default=Path("results"),
    )
    parser.add_argument(
        "--sample-id",
        default="HG001",
    )

    args = parser.parse_args()

    sample = args.sample_id
    results = args.results_dir

    gene_summary = (
        results
        / "evidence_prioritization"
        / f"{sample}.gene_summary.tsv"
    )

    prioritized_findings = (
        results
        / "evidence_prioritization"
        / f"{sample}.prioritized_findings.tsv"
    )

    prioritization_summary = (
        results
        / "evidence_prioritization"
        / f"{sample}.prioritization_summary.json"
    )

    report_html = (
        results
        / "prioritized_clinical_report"
        / f"{sample}.prioritized_clinical_report.html"
    )

    report_json = (
        results
        / "prioritized_clinical_report"
        / f"{sample}.prioritized_clinical_report.json"
    )

    errors: list[str] = []

    errors.extend(validate_gene_summary(gene_summary))
    errors.extend(
        validate_prioritized_findings(prioritized_findings)
    )

    if prioritized_findings.is_file():
        errors.extend(
            validate_summary_json(
                prioritization_summary,
                prioritized_findings,
            )
        )

    errors.extend(
        validate_report_files(
            report_html,
            report_json,
        )
    )

    if errors:
        print("v1.0 output validation FAILED")
        print()

        for error in errors:
            print(f"- {error}")

        return 1

    print("v1.0 output validation PASSED")
    print(f"Sample: {sample}")
    print(f"Results directory: {results}")
    print("Gene-level count invariants: PASS")
    print("Priority-class schema: PASS")
    print("Summary consistency: PASS")
    print("HTML/JSON report validation: PASS")

    return 0


if __name__ == "__main__":
    sys.exit(main())
