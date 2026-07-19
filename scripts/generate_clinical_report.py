#!/usr/bin/env python3

import argparse
import csv
import html
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


DISCLAIMER = (
    "This pipeline provides evidence-supporting information only. "
    "It does not perform automated ACMG/AMP variant classification, "
    "diagnosis, or clinical decision-making. All findings require review "
    "by qualified clinical genetics professionals."
)


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize(value: Any, default: str = "Not available") -> str:
    """Convert missing-value placeholders into a consistent default value."""
    if value is None:
        return default

    text = str(value).strip()

    missing_tokens = {
        "",
        ".",
        "-",
        "NA",
        "N/A",
        "None",
        "null",
        "NULL",
    }

    return default if text in missing_tokens else text


def parse_list(value: str) -> list[str]:
    """Parse multi-value fields while removing missing-value placeholders."""
    if not value:
        return []

    cleaned = value.replace("|", ",").replace(";", ",")

    missing_tokens = {
        "",
        ".",
        "-",
        "NA",
        "N/A",
        "None",
        "null",
        "NULL",
        "Not available",
        "Not specified",
    }

    return [
        item.strip()
        for item in cleaned.split(",")
        if item.strip() not in missing_tokens
    ]


def count_values(
    rows: list[dict[str, str]],
    column: str,
) -> dict[str, int]:
    counter = Counter(
        normalize(row.get(column), "Not specified")
        for row in rows
    )

    return dict(
        sorted(
            counter.items(),
            key=lambda item: (-item[1], item[0]),
        )
    )


def variant_label(row: dict[str, str]) -> str:
    chrom = normalize(row.get("chrom") or row.get("CHROM"), "?")
    pos = normalize(row.get("pos") or row.get("POS"), "?")
    ref = normalize(row.get("ref") or row.get("REF"), "?")
    alt = normalize(row.get("alt") or row.get("ALT"), "?")

    return f"{chrom}:{pos} {ref}>{alt}"


def select_review_variants(
    rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    """Select variants containing evidence, review flags, or ClinVar significance."""
    selected: list[dict[str, str]] = []

    for row in rows:
        evidence = parse_list(
            normalize(
                row.get("acmg_evidence_candidates"),
                "",
            )
        )

        review_flags = parse_list(
            normalize(
                row.get("acmg_review_flags"),
                "",
            )
        )

        technical_flags = parse_list(
            normalize(
                row.get("technical_review_flags"),
                "",
            )
        )

        clinvar = normalize(
            row.get("clinvar_clnsig")
            or row.get("CLNSIG")
            or row.get("clinvar_significance"),
            "",
        )

        clinvar_lower = clinvar.lower()

        clinically_significant = (
            "pathogenic" in clinvar_lower
            or "likely pathogenic" in clinvar_lower
            or "likely_pathogenic" in clinvar_lower
        )

        if (
            evidence
            or review_flags
            or technical_flags
            or clinically_significant
        ):
            selected.append(row)

    return selected


def build_report_data(
    sample_id: str,
    evidence_rows: list[dict[str, str]],
    evidence_summary: dict[str, Any],
) -> dict[str, Any]:
    review_variants = select_review_variants(evidence_rows)

    pvs1_candidates = [
        row
        for row in evidence_rows
        if "PVS1_CANDIDATE"
        in normalize(
            row.get("acmg_evidence_candidates"),
            "",
        )
    ]

    evidence_counts: Counter[str] = Counter()
    missing_counts: Counter[str] = Counter()
    technical_flag_counts: Counter[str] = Counter()

    for row in evidence_rows:
        evidence_counts.update(
            parse_list(
                normalize(
                    row.get("acmg_evidence_candidates"),
                    "",
                )
            )
        )

        missing_counts.update(
            parse_list(
                normalize(
                    row.get("missing_evidence_types"),
                    "",
                )
            )
        )

        technical_flag_counts.update(
            parse_list(
                normalize(
                    row.get("technical_review_flags"),
                    "",
                )
            )
        )

    return {
        "sample_id": sample_id,
        "generated_at": datetime.now()
        .astimezone()
        .isoformat(timespec="seconds"),
        "disclaimer": DISCLAIMER,
        "total_variants": len(evidence_rows),
        "review_variant_count": len(review_variants),
        "pvs1_candidate_count": len(pvs1_candidates),
        "technical_confidence_counts": count_values(
            evidence_rows,
            "technical_confidence",
        ),
        "evidence_candidate_counts": dict(evidence_counts),
        "missing_evidence_counts": dict(missing_counts),
        "technical_review_flag_counts": dict(
            technical_flag_counts
        ),
        "review_variants": review_variants,
        "pvs1_candidates": pvs1_candidates,
        "acmg_summary": evidence_summary,
        "limitations": evidence_summary.get(
            "limitations",
            [],
        ),
    }


def render_counts(
    title: str,
    counts: dict[str, int],
) -> str:
    if not counts:
        return (
            f"<section><h2>{html.escape(title)}</h2>"
            "<p>None reported.</p></section>"
        )

    items = "".join(
        (
            "<li>"
            f"<span>{html.escape(str(key))}</span>"
            f"<strong>{value}</strong>"
            "</li>"
        )
        for key, value in counts.items()
    )

    return (
        f"<section><h2>{html.escape(title)}</h2>"
        f"<ul class='metric-list'>{items}</ul>"
        "</section>"
    )


def render_table(
    rows: list[dict[str, str]],
    limit: int = 100,
) -> str:
    if not rows:
        return "<p>No variants met the review-table criteria.</p>"

    columns = [
        ("Variant", None),
        ("Gene", "gene"),
        ("Consequence", "consequence"),
        ("ClinVar", "clinvar_clnsig"),
        (
            "ACMG-support candidates",
            "acmg_evidence_candidates",
        ),
        (
            "Technical confidence",
            "technical_confidence",
        ),
        (
            "Technical flags",
            "technical_review_flags",
        ),
        (
            "Review flags",
            "acmg_review_flags",
        ),
    ]

    body_rows: list[str] = []

    for row in rows[:limit]:
        cells: list[str] = []

        for _, key in columns:
            if key is None:
                value = variant_label(row)
            else:
                value = (
                    row.get(key)
                    or row.get(key.upper())
                    or row.get(key.lower())
                    or "Not available"
                )

            cells.append(
                f"<td>{html.escape(normalize(value))}</td>"
            )

        body_rows.append(
            "<tr>" + "".join(cells) + "</tr>"
        )

    header = "".join(
        f"<th>{html.escape(title)}</th>"
        for title, _ in columns
    )

    note = ""

    if len(rows) > limit:
        note = (
            f"<p class='note'>Showing the first {limit} "
            f"of {len(rows)} review-relevant variants.</p>"
        )

    return (
        note
        + "<div class='table-wrap'>"
        + "<table><thead><tr>"
        + header
        + "</tr></thead><tbody>"
        + "".join(body_rows)
        + "</tbody></table></div>"
    )


def render_html(data: dict[str, Any]) -> str:
    limitations = data.get("limitations") or [
        "No additional limitations were provided."
    ]

    limitations_html = "".join(
        f"<li>{html.escape(normalize(item))}</li>"
        for item in limitations
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data["sample_id"])} clinical evidence report</title>

<style>
body {{
    font-family: Arial, Helvetica, sans-serif;
    margin: 0;
    background: #f4f6f8;
    color: #20242a;
}}

main {{
    max-width: 1200px;
    margin: 0 auto;
    padding: 32px;
}}

header,
section {{
    background: white;
    border-radius: 10px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 1px 5px rgba(0, 0, 0, 0.08);
}}

h1,
h2 {{
    margin-top: 0;
}}

.summary-grid {{
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(190px, 1fr));
    gap: 16px;
}}

.card {{
    border: 1px solid #d9dee5;
    border-radius: 8px;
    padding: 18px;
}}

.card strong {{
    display: block;
    font-size: 28px;
    margin-top: 8px;
}}

.disclaimer {{
    border-left: 6px solid #b42318;
}}

.metric-list {{
    list-style: none;
    padding: 0;
}}

.metric-list li {{
    display: flex;
    justify-content: space-between;
    border-bottom: 1px solid #e7e9ed;
    padding: 10px 0;
}}

.table-wrap {{
    overflow-x: auto;
}}

table {{
    border-collapse: collapse;
    width: 100%;
    font-size: 13px;
}}

th,
td {{
    border: 1px solid #d9dee5;
    padding: 9px;
    text-align: left;
    vertical-align: top;
}}

th {{
    background: #eef1f5;
}}

.note {{
    font-size: 13px;
    color: #606872;
}}

footer {{
    font-size: 12px;
    color: #606872;
    margin-top: 20px;
}}
</style>
</head>

<body>
<main>

<header>
<h1>Germline Variant Evidence Report</h1>
<p><strong>Sample:</strong> {html.escape(data["sample_id"])}</p>
<p><strong>Generated:</strong> {html.escape(data["generated_at"])}</p>
</header>

<section class="disclaimer">
<h2>Important disclaimer</h2>
<p>{html.escape(data["disclaimer"])}</p>
</section>

<section>
<h2>Analysis summary</h2>
<div class="summary-grid">
<div class="card">
Variants evaluated
<strong>{data["total_variants"]}</strong>
</div>

<div class="card">
Review-relevant variants
<strong>{data["review_variant_count"]}</strong>
</div>

<div class="card">
PVS1 candidates
<strong>{data["pvs1_candidate_count"]}</strong>
</div>
</div>
</section>

{render_counts(
    "Technical confidence",
    data["technical_confidence_counts"],
)}

{render_counts(
    "ACMG-supporting candidate evidence",
    data["evidence_candidate_counts"],
)}

{render_counts(
    "Technical review flags",
    data["technical_review_flag_counts"],
)}

{render_counts(
    "Unavailable or missing evidence",
    data["missing_evidence_counts"],
)}

<section>
<h2>Review-relevant variants</h2>
{render_table(data["review_variants"])}
</section>

<section>
<h2>Reported limitations</h2>
<ul>{limitations_html}</ul>
</section>

<footer>
<p>
Generated by the Germline Variant Pipeline
v0.7 clinical-report module.
</p>
</footer>

</main>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate an HTML and JSON clinical "
            "evidence report."
        )
    )

    parser.add_argument(
        "--sample-id",
        required=True,
    )

    parser.add_argument(
        "--evidence-tsv",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--evidence-summary",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--output-html",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--output-json",
        required=True,
        type=Path,
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    evidence_rows = read_tsv(args.evidence_tsv)
    evidence_summary = read_json(
        args.evidence_summary
    )

    report_data = build_report_data(
        sample_id=args.sample_id,
        evidence_rows=evidence_rows,
        evidence_summary=evidence_summary,
    )

    args.output_html.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output_json.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output_html.write_text(
        render_html(report_data),
        encoding="utf-8",
    )

    with args.output_json.open(
        "w",
        encoding="utf-8",
    ) as handle:
        json.dump(
            report_data,
            handle,
            indent=2,
            ensure_ascii=False,
        )

    print(
        f"Clinical report written: "
        f"{args.output_html}"
    )

    print(
        f"Report summary written: "
        f"{args.output_json}"
    )

    print(
        f"Variants evaluated: "
        f"{report_data['total_variants']}"
    )

    print(
        f"Review-relevant variants: "
        f"{report_data['review_variant_count']}"
    )

    print(
        f"PVS1 candidates: "
        f"{report_data['pvs1_candidate_count']}"
    )


if __name__ == "__main__":
    main()
