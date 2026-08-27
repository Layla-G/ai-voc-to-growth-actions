#!/usr/bin/env python3
"""Validate an AI VOC evidence CSV with deterministic quality rules."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Iterable
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


REQUIRED_FIELDS = [
    "evidence_id",
    "subject",
    "ai_product_type",
    "platform",
    "source_type",
    "canonical_url",
    "parent_url",
    "author",
    "author_role",
    "published_at",
    "captured_at",
    "language",
    "user_segment",
    "original_excerpt",
    "normalized_signal",
    "usage_context",
    "claim_type",
    "ai_experience_dimension",
    "theme",
    "sentiment",
    "suggestion_mode",
    "relevance_pass",
    "specificity_pass",
    "actionability_pass",
    "evidence_strength",
    "growth_stage",
    "decision_area",
    "capture_status",
    "engagement_json",
    "exclusion_reason",
]

ENUMS = {
    "ai_product_type": {
        "consumer-app",
        "creator-tool",
        "developer-api",
        "agent",
        "model-platform",
        "enterprise-ai",
    },
    "source_type": {
        "video",
        "transcript",
        "comment",
        "post",
        "thread",
        "issue",
        "discussion",
        "review",
        "benchmark",
        "interview",
        "survey",
        "support-record",
        "document",
        "other",
    },
    "author_role": {
        "end-user",
        "developer",
        "creator",
        "buyer",
        "independent-evaluator",
        "official",
        "platform",
        "unknown",
    },
    "claim_type": {
        "lived-experience",
        "comparative-test",
        "benchmark",
        "request",
        "complaint",
        "recommendation",
        "official-claim",
        "event",
    },
    "ai_experience_dimension": {
        "output-quality",
        "reliability",
        "latency",
        "cost",
        "usage-limits",
        "context-memory",
        "tool-integration",
        "privacy-security",
        "safety-control",
        "onboarding",
        "collaboration",
        "deployment",
        "support",
    },
    "sentiment": {"positive", "mixed", "negative", "neutral"},
    "suggestion_mode": {"explicit", "implicit", "attitude-only", "event-baseline"},
    "evidence_strength": {"T1", "T2", "T3"},
    "growth_stage": {
        "acquisition",
        "activation",
        "retention",
        "revenue",
        "referral",
        "cross-funnel",
    },
    "capture_status": {"captured", "inaccessible", "private", "missing"},
}

BOOLEAN_FIELDS = ("relevance_pass", "specificity_pass", "actionability_pass")
TRACEABLE_SCHEMES = {"http", "https", "file", "internal"}
TRACKING_QUERY_KEYS = {
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "ref",
    "source",
    "utm_campaign",
    "utm_content",
    "utm_medium",
    "utm_source",
    "utm_term",
}


def parse_bool(value: str) -> bool | None:
    if value == "true":
        return True
    if value == "false":
        return False
    return None


def is_iso8601(value: str) -> bool:
    if not value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def normalize_url(value: str) -> str:
    if not value:
        return ""
    parts = urlsplit(value.strip())
    path = parts.path.rstrip("/") or parts.path
    query = urlencode(
        sorted(
            (key, item)
            for key, item in parse_qsl(parts.query, keep_blank_values=True)
            if key.lower() not in TRACKING_QUERY_KEYS
        ),
        doseq=True,
    )
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, query, ""))


def normalize_excerpt(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def is_traceable_locator(value: str) -> bool:
    if not value:
        return False
    parts = urlsplit(value)
    if parts.scheme not in TRACEABLE_SCHEMES:
        return False
    if parts.scheme in {"http", "https"}:
        return bool(parts.netloc)
    return bool(parts.path or parts.netloc)


def is_qualified(row: dict[str, str]) -> bool:
    return all(
        [
            parse_bool(row.get("relevance_pass", "")) is True,
            parse_bool(row.get("specificity_pass", "")) is True,
            parse_bool(row.get("actionability_pass", "")) is True,
            row.get("evidence_strength") in {"T1", "T2"},
            row.get("suggestion_mode") in {"explicit", "implicit"},
            row.get("claim_type") not in {"official-claim", "event"},
            row.get("author_role") not in {"official", "platform"},
            row.get("capture_status") == "captured",
            is_traceable_locator(row.get("canonical_url", "")),
            not row.get("exclusion_reason", "").strip(),
        ]
    )


def load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), [dict(row) for row in reader]


def validate_rows(
    fieldnames: Iterable[str], rows: list[dict[str, str]]
) -> tuple[list[str], list[str], dict[str, int]]:
    fields = list(fieldnames)
    errors: list[str] = []
    warnings: list[str] = []
    missing = [field for field in REQUIRED_FIELDS if field not in fields]
    if missing:
        errors.append("missing required columns: " + ", ".join(missing))
        return errors, warnings, {"candidate_count": len(rows), "qualified_count": 0, "excluded_count": len(rows)}

    seen_ids: set[str] = set()
    seen_urls: dict[str, tuple[int, bool]] = {}
    seen_excerpts: dict[str, tuple[int, bool]] = {}

    for index, row in enumerate(rows, start=2):
        row_id = row.get("evidence_id", "").strip()
        prefix = f"row {index}" + (f" ({row_id})" if row_id else "")

        if not row_id:
            errors.append(f"{prefix}: evidence_id is required")
        elif row_id in seen_ids:
            errors.append(f"{prefix}: duplicate evidence_id")
        else:
            seen_ids.add(row_id)

        for field in ("subject", "platform", "language", "original_excerpt", "normalized_signal"):
            if not row.get(field, "").strip():
                errors.append(f"{prefix}: {field} is required")

        for field, choices in ENUMS.items():
            if row.get(field, "") not in choices:
                errors.append(f"{prefix}: invalid {field}={row.get(field, '')!r}")

        for field in BOOLEAN_FIELDS:
            if parse_bool(row.get(field, "")) is None:
                errors.append(f"{prefix}: {field} must be lowercase true or false")

        published_at = row.get("published_at", "").strip()
        if published_at and not is_iso8601(published_at):
            errors.append(f"{prefix}: published_at is not ISO 8601")
        if not is_iso8601(row.get("captured_at", "").strip()):
            errors.append(f"{prefix}: captured_at is required and must be ISO 8601")

        locator = row.get("canonical_url", "").strip()
        if locator and not is_traceable_locator(locator):
            errors.append(f"{prefix}: canonical_url is not a supported traceable locator")
        if row.get("capture_status") == "captured" and not is_traceable_locator(locator):
            errors.append(f"{prefix}: captured evidence requires a traceable canonical_url")
        parent = row.get("parent_url", "").strip()
        if parent and not is_traceable_locator(parent):
            errors.append(f"{prefix}: parent_url is not a supported traceable locator")

        try:
            engagement = json.loads(row.get("engagement_json", ""))
            if not isinstance(engagement, dict):
                raise ValueError("must be an object")
            for key, value in engagement.items():
                if not isinstance(key, str) or isinstance(value, bool) or (
                    value is not None and (not isinstance(value, (int, float)) or value < 0)
                ):
                    raise ValueError("values must be non-negative numbers or null")
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{prefix}: invalid engagement_json ({exc})")

        if parse_bool(row.get("specificity_pass", "")) is True and not row.get("usage_context", "").strip():
            errors.append(f"{prefix}: usage_context is required when specificity_pass=true")
        if parse_bool(row.get("actionability_pass", "")) is True and not row.get("decision_area", "").strip():
            errors.append(f"{prefix}: decision_area is required when actionability_pass=true")
        if is_qualified(row) and not row.get("theme", "").strip():
            errors.append(f"{prefix}: qualified evidence requires a theme")
        if not is_qualified(row) and not row.get("exclusion_reason", "").strip():
            errors.append(f"{prefix}: excluded candidate requires exclusion_reason")

        qualified = is_qualified(row)
        normalized_url = normalize_url(locator)
        if normalized_url:
            if normalized_url in seen_urls:
                first_row, first_qualified = seen_urls[normalized_url]
                if qualified and first_qualified:
                    errors.append(f"{prefix}: qualified duplicate canonical_url first seen at row {first_row}")
                elif "duplicate" not in row.get("exclusion_reason", "").lower():
                    warnings.append(f"{prefix}: repeated canonical_url should be marked duplicate")
            else:
                seen_urls[normalized_url] = (index, qualified)

        excerpt = normalize_excerpt(row.get("original_excerpt", ""))
        if excerpt:
            if excerpt in seen_excerpts:
                first_row, first_qualified = seen_excerpts[excerpt]
                if qualified and first_qualified:
                    errors.append(f"{prefix}: qualified duplicate excerpt first seen at row {first_row}")
                elif "duplicate" not in row.get("exclusion_reason", "").lower():
                    warnings.append(f"{prefix}: repeated excerpt should be marked duplicate")
            else:
                seen_excerpts[excerpt] = (index, qualified)

    qualified_count = sum(is_qualified(row) for row in rows)
    stats = {
        "candidate_count": len(rows),
        "qualified_count": qualified_count,
        "excluded_count": len(rows) - qualified_count,
    }
    return errors, warnings, stats


def fictional_rows() -> list[dict[str, str]]:
    base = {field: "" for field in REQUIRED_FIELDS}
    base.update(
        {
            "subject": "Fictional AI Product",
            "captured_at": "2026-01-15T10:00:00+00:00",
            "published_at": "2026-01-14",
            "language": "en",
            "sentiment": "mixed",
            "relevance_pass": "true",
            "specificity_pass": "true",
            "actionability_pass": "true",
            "evidence_strength": "T2",
            "capture_status": "captured",
            "engagement_json": "{}",
        }
    )

    def row(**changes: str) -> dict[str, str]:
        item = dict(base)
        item.update(changes)
        return item

    return [
        row(
            evidence_id="YT-001",
            ai_product_type="creator-tool",
            platform="Fictional Video Platform",
            source_type="video",
            canonical_url="https://video.example.test/watch/creator-demo",
            author="Creator A",
            author_role="creator",
            user_segment="video creators",
            original_excerpt="The storyboard export saved me two editing passes, but scene continuity drifted.",
            normalized_signal="Creator saved editing time but saw continuity drift.",
            usage_context="Exporting a six-scene storyboard",
            claim_type="comparative-test",
            ai_experience_dimension="output-quality",
            theme="multi-scene continuity",
            suggestion_mode="implicit",
            growth_stage="retention",
            decision_area="multi-scene consistency",
        ),
        row(
            evidence_id="YT-002",
            ai_product_type="creator-tool",
            platform="Fictional Video Platform",
            source_type="comment",
            canonical_url="https://video.example.test/watch/creator-demo?comment=audience-7",
            parent_url="https://video.example.test/watch/creator-demo",
            author="Viewer B",
            author_role="end-user",
            user_segment="video creators",
            original_excerpt="Please let me lock a character reference across every generated scene.",
            normalized_signal="User requests a persistent character reference across scenes.",
            usage_context="Generating recurring characters across scenes",
            claim_type="request",
            ai_experience_dimension="context-memory",
            theme="multi-scene continuity",
            sentiment="negative",
            suggestion_mode="explicit",
            growth_stage="retention",
            decision_area="reference locking",
        ),
        row(
            evidence_id="GH-001",
            ai_product_type="developer-api",
            platform="Fictional Code Forge",
            source_type="issue",
            canonical_url="https://code.example.test/org/sdk/issues/17",
            author="Developer C",
            author_role="developer",
            user_segment="API developers",
            original_excerpt="Retries duplicate tool calls when the stream reconnects; the attached trace reproduces it.",
            normalized_signal="Stream reconnection can duplicate tool calls.",
            usage_context="Reconnecting a streamed agent response with an attached trace",
            claim_type="lived-experience",
            ai_experience_dimension="reliability",
            theme="safe streaming recovery",
            sentiment="negative",
            suggestion_mode="implicit",
            evidence_strength="T1",
            growth_stage="retention",
            decision_area="idempotent streaming recovery",
        ),
        row(
            evidence_id="GH-002",
            ai_product_type="developer-api",
            platform="Fictional Code Forge",
            source_type="comment",
            canonical_url="https://code.example.test/org/sdk/issues/17?comment=official-2",
            parent_url="https://code.example.test/org/sdk/issues/17",
            author="SDK Team",
            author_role="official",
            user_segment="",
            original_excerpt="Version 1.4 is now available.",
            normalized_signal="Official release reply provides event context.",
            usage_context="Release response in an issue",
            claim_type="official-claim",
            ai_experience_dimension="reliability",
            theme="safe streaming recovery",
            sentiment="neutral",
            suggestion_mode="event-baseline",
            growth_stage="retention",
            decision_area="release communication",
            exclusion_reason="official context, not user VOC",
        ),
        row(
            evidence_id="AS-001",
            ai_product_type="consumer-app",
            platform="Fictional App Store",
            source_type="review",
            canonical_url="https://store.example.test/apps/assistant/reviews/31",
            author="Reviewer D",
            author_role="end-user",
            user_segment="mobile users",
            original_excerpt="Voice setup took four tries because the microphone permission appeared after the tutorial.",
            normalized_signal="Permission timing caused repeated voice-setup attempts.",
            usage_context="First-session voice setup on mobile",
            claim_type="complaint",
            ai_experience_dimension="onboarding",
            theme="voice onboarding",
            sentiment="negative",
            suggestion_mode="implicit",
            growth_stage="activation",
            decision_area="permission sequencing",
        ),
        row(
            evidence_id="AS-002",
            ai_product_type="consumer-app",
            platform="Fictional App Store",
            source_type="document",
            canonical_url="https://store.example.test/apps/assistant/releases/9",
            author="Product Team",
            author_role="official",
            user_segment="",
            original_excerpt="Voice mode is available in this release.",
            normalized_signal="Release note establishes availability context.",
            usage_context="Product release note",
            claim_type="event",
            ai_experience_dimension="onboarding",
            theme="voice onboarding",
            sentiment="neutral",
            suggestion_mode="event-baseline",
            growth_stage="acquisition",
            decision_area="release communication",
            exclusion_reason="official event baseline, not user VOC",
        ),
    ]


def run_self_test() -> int:
    rows = fictional_rows()
    errors, warnings, stats = validate_rows(REQUIRED_FIELDS, rows)
    assert not errors, errors
    assert not warnings, warnings
    assert stats == {"candidate_count": 6, "qualified_count": 4, "excluded_count": 2}, stats
    assert is_qualified(rows[0]) and is_qualified(rows[1])
    assert rows[0]["source_type"] == "video" and rows[1]["source_type"] == "comment"
    assert not is_qualified(rows[3]) and not is_qualified(rows[5])

    malformed = dict(rows[0])
    malformed["evidence_id"] = "BAD-001"
    malformed["engagement_json"] = "not-json"
    malformed["canonical_url"] = "author-profile-only"
    bad_errors, _, _ = validate_rows(REQUIRED_FIELDS, [malformed])
    assert any("engagement_json" in error for error in bad_errors)
    assert any("canonical_url" in error for error in bad_errors)

    with tempfile.TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "evidence.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=REQUIRED_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        fields, loaded = load_csv(path)
        roundtrip_errors, _, _ = validate_rows(fields, loaded)
        assert not roundtrip_errors, roundtrip_errors

    print("validate_evidence self-test: PASS")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, help="Path to evidence.csv")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON")
    parser.add_argument("--self-test", action="store_true", help="Run fictional-data self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if args.csv_path is None:
        parser.error("csv_path is required unless --self-test is used")
    if not args.csv_path.is_file():
        print(f"error: file not found: {args.csv_path}", file=sys.stderr)
        return 2

    fieldnames, rows = load_csv(args.csv_path)
    errors, warnings, stats = validate_rows(fieldnames, rows)
    result = {**stats, "valid": not errors, "errors": errors, "warnings": warnings}

    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(
            f"candidates={stats['candidate_count']} qualified={stats['qualified_count']} "
            f"excluded={stats['excluded_count']} errors={len(errors)} warnings={len(warnings)}"
        )
        for error in errors:
            print(f"ERROR: {error}")
        for warning in warnings:
            print(f"WARNING: {warning}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
