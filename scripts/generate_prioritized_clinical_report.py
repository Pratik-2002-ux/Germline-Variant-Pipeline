#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PRIORITY_ORDER = {
    "HIGH_REVIEW_PRIORITY": 0,
    "MODERATE_REVIEW_PRIORITY": 1,
    "TECHNICAL_REVIEW_REQUIRED": 2,
    "LOW_REVIEW_PRIORITY": 3,
    "BACKGROUND": 4,
}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def split_values(value: str) -> list[str]:
    if not value:
        return []

    normalized = value.replace(",", ";").replace("|", ";")

    return [
        item.strip()
        for item in normalized.split(";")
        if item.strip()
    ]


def variant_label(row: dict[str, str]) -> str:
    variant_id = row.get("variant_id", "").strip()

    if variant_id:
        return variant_id

    chrom = row.get("chrom", "")
    pos = row.get("pos", "")
    ref = row.get("ref", "")
    alt = row.get("alt", "")

    return f"{chrom}:{pos}:{ref}>{alt}"


def sort_variants(
    rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    return sorted(
        rows,
        key=lambda row: (
            PRIORITY_ORDER.get(
                row.get("review_priority", ""),
                99,
            ),
            -as_float(row.get("priority_score")),
            row.get("gene", ""),
            variant_label(row),
        ),
    )


def compact_variant(
    row: dict[str, str],
) -> dict[str, Any]:
    return {
        "variant_id": variant_label(row),
        "gene": row.get("gene", ""),
        "consequence": row.get("consequence", ""),
        "impact": row.get("impact", ""),
        "clinvar_significance": row.get(
            "clinvar_significance",
            "",
        ),
        "candidate_evidence": split_values(
            row.get("candidate_evidence", "")
        ),
        "technical_flags": split_values(
            row.get("technical_flags", "")
        ),
        "technical_confidence": row.get(
            "technical_confidence",
            "",
        ),
        "technical_status": row.get(
            "technical_status",
            "",
        ),
        "biological_score": as_float(
            row.get("biological_score")
        ),
        "technical_penalty": as_float(
            row.get("technical_penalty")
        ),
        "priority_score": as_float(
            row.get("priority_score")
        ),
        "review_priority": row.get(
            "review_priority",
            "",
        ),
        "prioritization_reasons": split_values(
            row.get("prioritization_reasons", "")
        ),
    }


def build_narrative(
    summary: dict[str, Any],
) -> list[str]:
    counts = summary.get("priority_counts", {})

    high = counts.get("HIGH_REVIEW_PRIORITY", 0)
    moderate = counts.get(
        "MODERATE_REVIEW_PRIORITY",
        0,
    )
    technical = counts.get(
        "TECHNICAL_REVIEW_REQUIRED",
        0,
    )
    low = counts.get("LOW_REVIEW_PRIORITY", 0)

    statements = []

    if high:
        statements.append(
            f"{high} variant(s) were assigned high "
            "manual-review priority."
        )

    if moderate:
        statements.append(
            f"{moderate} variant(s) were assigned moderate "
            "manual-review priority."
        )

    if technical:
        statements.append(
            f"{technical} potentially important variant(s) "
            "require technical validation before clinical "
            "interpretation."
        )

    if low:
        statements.append(
            f"{low} additional variant(s) were assigned low "
            "manual-review priority."
        )

    if not statements:
        statements.append(
            "No variants exceeded the configured manual-review "
            "thresholds."
        )

    statements.append(
        "Priority scores support variant review and are not "
        "independent ACMG/AMP pathogenicity classifications."
    )

    return statements


def build_report(
    sample_id: str,
    prioritized_rows: list[dict[str, str]],
    prioritized_json: Any,
    gene_rows: list[dict[str, str]],
    summary: dict[str, Any],
) -> dict[str, Any]:
    ordered_rows = sort_variants(prioritized_rows)

    review_rows = [
        row
        for row in ordered_rows
        if row.get("review_priority") != "BACKGROUND"
    ]

    highest_priority = [
        compact_variant(row)
        for row in review_rows
        if row.get("review_priority")
        in {
            "HIGH_REVIEW_PRIORITY",
            "MODERATE_REVIEW_PRIORITY",
        }
    ]

    technical_review = [
        compact_variant(row)
        for row in review_rows
        if row.get("review_priority")
        == "TECHNICAL_REVIEW_REQUIRED"
    ]

    low_priority = [
        compact_variant(row)
        for row in review_rows
        if row.get("review_priority")
        == "LOW_REVIEW_PRIORITY"
    ]

    candidate_lof = [
        compact_variant(row)
        for row in ordered_rows
        if "PVS1_CANDIDATE"
        in split_values(
            row.get("candidate_evidence", "")
        )
    ]

    evidence_counts: Counter[str] = Counter()
    technical_flag_counts: Counter[str] = Counter()
    technical_status_counts: Counter[str] = Counter()

    for row in ordered_rows:
        evidence_counts.update(
            split_values(
                row.get("candidate_evidence", "")
            )
        )

        technical_flag_counts.update(
            split_values(
                row.get("technical_flags", "")
            )
        )

        status = row.get("technical_status", "")

        if status:
            technical_status_counts[status] += 1

    return {
        "report_metadata": {
            "sample_id": sample_id,
            "generated_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "module": "prioritized_clinical_report",
            "module_version": "0.8.0",
        },
        "executive_summary": {
            "total_variants": summary.get(
                "total_variants",
                len(prioritized_rows),
            ),
            "genes_with_variants": summary.get(
                "genes_with_variants",
                len(gene_rows),
            ),
            "priority_counts": summary.get(
                "priority_counts",
                {},
            ),
            "consequence_counts": summary.get(
                "consequence_counts",
                {},
            ),
            "clinvar_counts": summary.get(
                "clinvar_counts",
                {},
            ),
        },
        "clinical_narrative": build_narrative(summary),
        "highest_priority_findings": highest_priority,
        "technical_review_findings": technical_review,
        "low_priority_findings": low_priority,
        "candidate_loss_of_function": candidate_lof,
        "gene_summary": gene_rows,
        "evidence_counts": dict(
            evidence_counts.most_common()
        ),
        "technical_flag_counts": dict(
            technical_flag_counts.most_common()
        ),
        "technical_status_counts": dict(
            technical_status_counts.most_common()
        ),
        "prioritization_summary": summary,
        "prioritized_findings_source": prioritized_json,
        "limitations": summary.get("limitations", []),
        "disclaimer": summary.get(
            "scoring_notice",
            (
                "Priority scores support manual review only "
                "and are not ACMG/AMP classifications."
            ),
        ),
    }


def metric_card(
    label: str,
    value: Any,
    css_class: str = "",
) -> str:
    return (
        f"<div class='metric {css_class}'>"
        f"<span>{html.escape(str(label))}</span>"
        f"<strong>{html.escape(str(value))}</strong>"
        "</div>"
    )


def render_count_list(
    counts: dict[str, Any],
) -> str:
    if not counts:
        return "<p class='muted'>None reported.</p>"

    return (
        "<ul class='count-list'>"
        + "".join(
            (
                "<li>"
                f"<span>{html.escape(str(key))}</span>"
                f"<strong>{html.escape(str(value))}</strong>"
                "</li>"
            )
            for key, value in counts.items()
        )
        + "</ul>"
    )


def render_variant_table(
    rows: list[dict[str, Any]],
) -> str:
    if not rows:
        return (
            "<p class='muted'>"
            "No variants were reported in this category."
            "</p>"
        )

    table_rows = []

    for row in rows:
        evidence = ", ".join(
            row.get("candidate_evidence", [])
        ) or "—"

        flags = ", ".join(
            row.get("technical_flags", [])
        ) or "—"

        reasons = "; ".join(
            row.get("prioritization_reasons", [])
        ) or "—"

        table_rows.append(
            "<tr>"
            f"<td>{html.escape(row['gene'] or '—')}</td>"
            f"<td>{html.escape(row['variant_id'])}</td>"
            f"<td>{html.escape(row['consequence'] or '—')}</td>"
            f"<td>{html.escape(evidence)}</td>"
            f"<td>{row['biological_score']:.1f}</td>"
            f"<td>{row['technical_penalty']:.1f}</td>"
            f"<td>{row['priority_score']:.1f}</td>"
            f"<td>{html.escape(row['technical_status'] or '—')}</td>"
            f"<td>{html.escape(flags)}</td>"
            f"<td>{html.escape(reasons)}</td>"
            "</tr>"
        )

    return (
        "<div class='table-wrap'><table>"
        "<thead><tr>"
        "<th>Gene</th>"
        "<th>Variant</th>"
        "<th>Consequence</th>"
        "<th>Candidate evidence</th>"
        "<th>Biological score</th>"
        "<th>Technical penalty</th>"
        "<th>Final score</th>"
        "<th>Technical status</th>"
        "<th>Technical flags</th>"
        "<th>Prioritization rationale</th>"
        "</tr></thead>"
        f"<tbody>{''.join(table_rows)}</tbody>"
        "</table></div>"
    )


def render_gene_table(
    rows: list[dict[str, str]],
    limit: int = 30,
) -> str:
    if not rows:
        return "<p class='muted'>No gene summary available.</p>"

    columns = list(rows[0].keys())

    header = "".join(
        f"<th>{html.escape(column.replace('_', ' ').title())}</th>"
        for column in columns
    )

    body = []

    for row in rows[:limit]:
        body.append(
            "<tr>"
            + "".join(
                f"<td>{html.escape(str(row.get(column, '')))}</td>"
                for column in columns
            )
            + "</tr>"
        )

    return (
        "<div class='table-wrap'><table>"
        f"<thead><tr>{header}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody>"
        "</table></div>"
    )


def render_html(data: dict[str, Any]) -> str:
    metadata = data["report_metadata"]
    summary = data["executive_summary"]
    priority_counts = summary["priority_counts"]

    narrative = "".join(
        f"<li>{html.escape(statement)}</li>"
        for statement in data["clinical_narrative"]
    )

    limitations = "".join(
        f"<li>{html.escape(str(item))}</li>"
        for item in data["limitations"]
    ) or "<li>No additional limitations reported.</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(metadata['sample_id'])} Clinical Report</title>
<style>
:root {{
  --navy: #15324a;
  --blue: #24577a;
  --light: #f4f7f9;
  --border: #d9e2e8;
  --text: #24313a;
  --warning: #fff4d6;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: Arial, Helvetica, sans-serif;
  background: var(--light);
  color: var(--text);
}}
header {{
  background: linear-gradient(120deg, var(--navy), var(--blue));
  color: white;
  padding: 34px 42px;
}}
main {{
  max-width: 1500px;
  margin: 0 auto;
  padding: 28px;
}}
section {{
  background: white;
  margin-bottom: 22px;
  padding: 24px;
  border: 1px solid var(--border);
  border-radius: 10px;
}}
h1 {{ margin: 0 0 8px; }}
h2 {{ color: var(--navy); margin-top: 0; }}
.metrics {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
  gap: 14px;
}}
.metric {{
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
}}
.metric span {{
  display: block;
  font-size: 0.86rem;
  color: #586875;
}}
.metric strong {{
  display: block;
  margin-top: 7px;
  font-size: 1.8rem;
  color: var(--navy);
}}
.notice {{
  background: var(--warning);
  border-left: 5px solid #d79b18;
  padding: 15px;
}}
.table-wrap {{ overflow-x: auto; }}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.88rem;
}}
th, td {{
  border-bottom: 1px solid var(--border);
  padding: 10px;
  vertical-align: top;
  text-align: left;
}}
th {{
  background: #edf3f6;
  color: var(--navy);
}}
.count-list {{
  list-style: none;
  padding: 0;
  max-width: 700px;
}}
.count-list li {{
  display: flex;
  justify-content: space-between;
  padding: 9px 4px;
  border-bottom: 1px solid var(--border);
}}
.muted {{ color: #697984; }}
footer {{
  text-align: center;
  padding: 20px;
  color: #687782;
}}
</style>
</head>
<body>
<header>
<h1>Prioritized Clinical Variant Report</h1>
<p>Sample: {html.escape(metadata['sample_id'])}</p>
<p>Module version: {html.escape(metadata['module_version'])}</p>
</header>

<main>
<section>
<h2>Executive summary</h2>
<div class="metrics">
{metric_card("Total variants", summary["total_variants"])}
{metric_card("Genes represented", summary["genes_with_variants"])}
{metric_card("High priority", priority_counts.get("HIGH_REVIEW_PRIORITY", 0))}
{metric_card("Moderate priority", priority_counts.get("MODERATE_REVIEW_PRIORITY", 0))}
{metric_card("Technical review", priority_counts.get("TECHNICAL_REVIEW_REQUIRED", 0))}
{metric_card("Low priority", priority_counts.get("LOW_REVIEW_PRIORITY", 0))}
</div>
</section>

<section>
<h2>Automated review narrative</h2>
<ul>{narrative}</ul>
<div class="notice">{html.escape(data["disclaimer"])}</div>
</section>

<section>
<h2>Highest-priority findings</h2>
{render_variant_table(data["highest_priority_findings"])}
</section>

<section>
<h2>Technical review required</h2>
<p>
These findings have potentially important predicted consequences,
but sequencing or genotype-quality concerns must be resolved before
clinical interpretation.
</p>
{render_variant_table(data["technical_review_findings"])}
</section>

<section>
<h2>Candidate loss-of-function findings</h2>
{render_variant_table(data["candidate_loss_of_function"])}
</section>

<section>
<h2>Low-priority review findings</h2>
{render_variant_table(data["low_priority_findings"])}
</section>

<section>
<h2>Gene-level summary</h2>
{render_gene_table(data["gene_summary"])}
</section>

<section>
<h2>Review-priority distribution</h2>
{render_count_list(priority_counts)}
</section>

<section>
<h2>Consequence distribution</h2>
{render_count_list(summary["consequence_counts"])}
</section>

<section>
<h2>ClinVar distribution</h2>
{render_count_list(summary["clinvar_counts"])}
</section>

<section>
<h2>Candidate evidence distribution</h2>
{render_count_list(data["evidence_counts"])}
</section>

<section>
<h2>Technical-status distribution</h2>
{render_count_list(data["technical_status_counts"])}
</section>

<section>
<h2>Technical review flags</h2>
{render_count_list(data["technical_flag_counts"])}
</section>

<section>
<h2>Limitations</h2>
<ul>{limitations}</ul>
</section>
</main>

<footer>
Generated by Germline Variant Pipeline v0.8 prioritized-report module.
</footer>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate prioritized clinical HTML and JSON reports."
        )
    )

    parser.add_argument("--sample-id", required=True)
    parser.add_argument(
        "--prioritized-tsv",
        required=True,
        type=Path,
    )
    parser.add_argument(
        "--prioritized-json",
        required=True,
        type=Path,
    )
    parser.add_argument(
        "--gene-summary",
        required=True,
        type=Path,
    )
    parser.add_argument(
        "--prioritization-summary",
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

    report = build_report(
        sample_id=args.sample_id,
        prioritized_rows=read_tsv(args.prioritized_tsv),
        prioritized_json=read_json(args.prioritized_json),
        gene_rows=read_tsv(args.gene_summary),
        summary=read_json(
            args.prioritization_summary
        ),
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
        render_html(report),
        encoding="utf-8",
    )

    with args.output_json.open(
        "w",
        encoding="utf-8",
    ) as handle:
        json.dump(
            report,
            handle,
            indent=2,
            ensure_ascii=False,
        )

    print(
        f"Prioritized clinical HTML report: "
        f"{args.output_html}"
    )
    print(
        f"Prioritized clinical JSON report: "
        f"{args.output_json}"
    )
    print(
        "Highest-priority findings: "
        f"{len(report['highest_priority_findings'])}"
    )
    print(
        "Technical-review findings: "
        f"{len(report['technical_review_findings'])}"
    )


if __name__ == "__main__":
    main()
