#!/usr/bin/env python3
"""Summarize AI VOC coverage, saturation, conflicts, and HITL signals."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from validate_evidence import REQUIRED_FIELDS, fictional_rows, is_qualified, load_csv, validate_rows


BRIEF_MARKER = re.compile(r"<!--\s*ai-voc-counts\s+(\{.*?\})\s*-->", re.DOTALL)
COUNT_KEYS = ("candidate_count", "qualified_count", "excluded_count", "theme_count")


def count_values(rows: list[dict[str, str]], field: str) -> dict[str, int]:
    counts = Counter((row.get(field, "").strip() or "unknown") for row in rows)
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def dominant_share(counts: dict[str, int], total: int) -> dict[str, Any] | None:
    if not counts or total == 0:
        return None
    label, count = max(counts.items(), key=lambda item: (item[1], item[0]))
    return {"label": label, "count": count, "share": round(count / total, 4)}


def saturation_stats(rows: list[dict[str, str]], window: int) -> dict[str, Any]:
    seen: set[str] = set()
    trailing_without_new_theme = 0
    novelty: list[dict[str, Any]] = []
    for position, row in enumerate(rows, start=1):
        theme = row.get("theme", "").strip()
        is_new = bool(theme and theme not in seen)
        if is_new:
            seen.add(theme)
            trailing_without_new_theme = 0
        else:
            trailing_without_new_theme += 1
        novelty.append({"qualified_position": position, "theme": theme, "is_new_theme": is_new})
    return {
        "configured_window": window or None,
        "trailing_qualified_without_new_theme": trailing_without_new_theme,
        "saturated": bool(window and trailing_without_new_theme >= window),
        "theme_first_seen_trace": novelty,
    }


def conflicting_themes(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row.get("theme", "").strip()].append(row)

    conflicts: list[dict[str, Any]] = []
    for theme, theme_rows in grouped.items():
        sentiments = {row.get("sentiment", "") for row in theme_rows}
        roles = {row.get("author_role", "") for row in theme_rows}
        if "positive" in sentiments and "negative" in sentiments:
            conflicts.append(
                {
                    "theme": theme,
                    "sentiments": sorted(sentiments),
                    "author_roles": sorted(role for role in roles if role),
                    "evidence_ids": [row.get("evidence_id", "") for row in theme_rows],
                }
            )
    return sorted(conflicts, key=lambda item: item["theme"])


def build_coverage(
    rows: list[dict[str, str]],
    *,
    target: int | None = None,
    search_rounds: int = 0,
    saturation_window: int = 0,
    concentration_threshold: float = 0.70,
) -> dict[str, Any]:
    qualified = [row for row in rows if is_qualified(row)]
    excluded = len(rows) - len(qualified)
    themes = sorted({row.get("theme", "").strip() for row in qualified if row.get("theme", "").strip()})

    distributions = {
        "platform": count_values(qualified, "platform"),
        "source_type": count_values(qualified, "source_type"),
        "author": count_values(qualified, "author"),
        "author_role": count_values(qualified, "author_role"),
        "user_segment": count_values(qualified, "user_segment"),
        "ai_experience_dimension": count_values(qualified, "ai_experience_dimension"),
        "growth_stage": count_values(qualified, "growth_stage"),
        "theme": count_values(qualified, "theme"),
    }
    saturation = saturation_stats(qualified, saturation_window)
    conflicts = conflicting_themes(qualified)
    dominant = {
        field: dominant_share(distributions[field], len(qualified))
        for field in ("platform", "author", "author_role")
    }

    triggers: list[dict[str, Any]] = []
    if target and search_rounds >= 2 and len(qualified) < target * 0.5:
        triggers.append(
            {
                "code": "below-half-target-after-two-rounds",
                "detail": f"{len(qualified)} qualified after {search_rounds} rounds; target is {target}",
            }
        )
    for field, summary in dominant.items():
        if summary and summary["share"] >= concentration_threshold and len(qualified) > 1:
            triggers.append(
                {
                    "code": f"dominant-{field}",
                    "detail": f"{summary['label']} accounts for {summary['share']:.0%} of qualified evidence",
                }
            )
    if conflicts:
        triggers.append(
            {
                "code": "conflicting-themes",
                "detail": f"{len(conflicts)} theme(s) contain both positive and negative qualified evidence",
            }
        )
    if target and len(qualified) < target and saturation["saturated"]:
        triggers.append(
            {
                "code": "saturation-before-target",
                "detail": (
                    f"{saturation['trailing_qualified_without_new_theme']} trailing qualified rows "
                    f"added no new theme; target is {target}"
                ),
            }
        )

    return {
        "candidate_count": len(rows),
        "qualified_count": len(qualified),
        "excluded_count": excluded,
        "theme_count": len(themes),
        "qualified_target": target,
        "target_reached": None if target is None else len(qualified) >= target,
        "search_rounds": search_rounds,
        "distributions": distributions,
        "dominant_coverage": dominant,
        "conflicts": conflicts,
        "saturation": saturation,
        "hitl_triggers": triggers,
    }


def parse_brief_counts(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8")
    match = BRIEF_MARKER.search(text)
    if not match:
        raise ValueError("brief is missing the ai-voc-counts marker")
    try:
        counts = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise ValueError(f"brief count marker contains invalid JSON: {exc}") from exc
    if not isinstance(counts, dict):
        raise ValueError("brief count marker must be a JSON object")
    for key in COUNT_KEYS:
        if not isinstance(counts.get(key), int) or isinstance(counts.get(key), bool) or counts[key] < 0:
            raise ValueError(f"brief count marker requires a non-negative integer {key}")
    return {key: counts[key] for key in COUNT_KEYS}


def check_brief_counts(path: Path, coverage: dict[str, Any]) -> list[str]:
    try:
        actual = parse_brief_counts(path)
    except (OSError, ValueError) as exc:
        return [str(exc)]
    expected = {key: coverage[key] for key in COUNT_KEYS}
    return [
        f"brief {key}={actual[key]} but evidence summary has {expected[key]}"
        for key in COUNT_KEYS
        if actual[key] != expected[key]
    ]


def render_markdown(coverage: dict[str, Any]) -> str:
    lines = [
        "# AI VOC Coverage Summary",
        "",
        f"- Raw candidates: {coverage['candidate_count']}",
        f"- Qualified evidence: {coverage['qualified_count']}",
        f"- Excluded candidates: {coverage['excluded_count']}",
        f"- Qualified themes: {coverage['theme_count']}",
    ]
    if coverage["qualified_target"] is not None:
        lines.append(f"- Target: {coverage['qualified_target']} (reached: {str(coverage['target_reached']).lower()})")
    lines.extend(["", "## Human-in-the-loop signals", ""])
    if coverage["hitl_triggers"]:
        lines.extend(f"- `{item['code']}` — {item['detail']}" for item in coverage["hitl_triggers"])
    else:
        lines.append("- None detected by the configured deterministic rules.")
    lines.extend(["", "## Qualified coverage", ""])
    for field, counts in coverage["distributions"].items():
        rendered = ", ".join(f"{label}: {count}" for label, count in counts.items()) or "none"
        lines.append(f"- {field}: {rendered}")
    return "\n".join(lines)


def run_self_test() -> int:
    rows = fictional_rows()
    base = dict(rows[0])
    for number, sentiment in enumerate(("positive", "negative", "negative"), start=1):
        item = dict(base)
        item.update(
            {
                "evidence_id": f"CF-{number:03d}",
                "platform": "Fictional Research Forum",
                "source_type": "thread",
                "canonical_url": f"https://forum.example.test/thread/conflict-{number}",
                "author": f"Evaluator {number}",
                "author_role": "independent-evaluator",
                "original_excerpt": f"Fictional evaluator observation {number} about structured output stability.",
                "normalized_signal": "Evaluators disagree about structured output stability.",
                "usage_context": "Repeated structured-output task",
                "claim_type": "comparative-test",
                "ai_experience_dimension": "reliability",
                "theme": "structured output stability",
                "sentiment": sentiment,
                "suggestion_mode": "implicit",
                "growth_stage": "retention",
                "decision_area": "schema adherence",
                "exclusion_reason": "",
            }
        )
        rows.append(item)

    errors, warnings, _ = validate_rows(REQUIRED_FIELDS, rows)
    assert not errors, errors
    assert not warnings, warnings
    coverage = build_coverage(rows, target=20, search_rounds=2, saturation_window=2)
    codes = {item["code"] for item in coverage["hitl_triggers"]}
    assert coverage["qualified_count"] == 7, coverage
    assert "below-half-target-after-two-rounds" in codes, codes
    assert "conflicting-themes" in codes, codes
    assert "saturation-before-target" in codes, codes

    marker_counts = {key: coverage[key] for key in COUNT_KEYS}
    with tempfile.TemporaryDirectory() as temp_dir:
        brief = Path(temp_dir) / "brief.md"
        brief.write_text(
            "# Draft\n\n<!-- ai-voc-counts " + json.dumps(marker_counts) + " -->\n",
            encoding="utf-8",
        )
        assert not check_brief_counts(brief, coverage)
        bad_counts = dict(marker_counts)
        bad_counts["qualified_count"] += 1
        brief.write_text(
            "# Draft\n\n<!-- ai-voc-counts " + json.dumps(bad_counts) + " -->\n",
            encoding="utf-8",
        )
        mismatches = check_brief_counts(brief, coverage)
        assert any("qualified_count" in mismatch for mismatch in mismatches), mismatches

    print("summarize_coverage self-test: PASS")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, help="Path to evidence.csv")
    parser.add_argument("--brief", type=Path, help="Optional brief.md with ai-voc-counts marker")
    parser.add_argument("--target", type=int, help="Confirmed qualified-evidence target")
    parser.add_argument("--search-rounds", type=int, default=0, help="Completed materially distinct search rounds")
    parser.add_argument("--saturation-window", type=int, default=0, help="Trailing qualified rows without a new theme required for saturation; 0 disables the trigger")
    parser.add_argument("--concentration-threshold", type=float, default=0.70, help="Share that triggers a concentration warning (default: 0.70)")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--self-test", action="store_true", help="Run fictional-data self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if args.csv_path is None:
        parser.error("csv_path is required unless --self-test is used")
    if not args.csv_path.is_file():
        print(f"error: file not found: {args.csv_path}", file=sys.stderr)
        return 2
    if args.target is not None and args.target <= 0:
        parser.error("--target must be positive")
    if args.search_rounds < 0 or args.saturation_window < 0:
        parser.error("--search-rounds and --saturation-window cannot be negative")
    if not 0 < args.concentration_threshold <= 1:
        parser.error("--concentration-threshold must be greater than 0 and at most 1")

    fieldnames, rows = load_csv(args.csv_path)
    errors, warnings, _ = validate_rows(fieldnames, rows)
    if errors:
        print(json.dumps({"valid": False, "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
        return 1

    coverage = build_coverage(
        rows,
        target=args.target,
        search_rounds=args.search_rounds,
        saturation_window=args.saturation_window,
        concentration_threshold=args.concentration_threshold,
    )
    brief_errors = check_brief_counts(args.brief, coverage) if args.brief else []
    result = {**coverage, "validation_warnings": warnings, "brief_count_errors": brief_errors}

    if args.format == "markdown":
        print(render_markdown(result))
        if warnings:
            print("\n## Validation warnings\n")
            for warning in warnings:
                print(f"- {warning}")
        if brief_errors:
            print("\n## Brief count errors\n")
            for error in brief_errors:
                print(f"- {error}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 3 if brief_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
