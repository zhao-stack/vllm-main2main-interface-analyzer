# Copyright 2026 vLLM Main2main Interface Analyzer contributors
# Licensed under the Apache License, Version 2.0.

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).parents[4]
BUNDLE_ROOT = REPOSITORY_ROOT / "examples" / "pr-analysis-results"
REQUIRED_REPORTS = (
    "vllm-interface-pr-report.json",
    "vllm-interface-pr-summary.md",
    "vllm-interface-introduced-breaks.csv",
    "vllm-interface-analysis-metadata.json",
)


def test_pr_analysis_manifest_matches_raw_reports() -> None:
    manifest = json.loads((BUNDLE_ROOT / "manifest.json").read_text(encoding="utf-8"))

    assert manifest["schema_version"] == 1
    assert {item["classification"] for item in manifest["cases"]} == {
        "actionable_break",
        "no_actionable_break",
        "scope_limitation",
    }
    for item in manifest["cases"]:
        case_root = BUNDLE_ROOT / item["directory"]
        assert all((case_root / name).is_file() for name in REQUIRED_REPORTS)
        report = json.loads((case_root / "vllm-interface-pr-report.json").read_text(encoding="utf-8"))
        metadata = report["metadata"]
        summary = report["summary"]
        assert metadata["scenario"] == manifest["scenario"]
        assert metadata["vllm_old_sha"] == item["vllm_old_sha"]
        assert metadata["vllm_new_sha"] == item["vllm_new_sha"]
        assert metadata["vllm_ascend_sha"] == item["vllm_ascend_sha"]
        assert metadata["generator_version"] == item["generator_version"]
        assert metadata["range_analyzer_version"] == item["range_analyzer_version"]
        assert summary["introduced_breaks"] == item["introduced_break_locations"]
        assert summary["root_causes"] == item["root_causes"]
        assert summary["review_findings"] == item["review_findings"]


def test_pr_analysis_artifact_checksums() -> None:
    for line in (BUNDLE_ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, relative = line.split("  ", maxsplit=1)
        assert hashlib.sha256((BUNDLE_ROOT / relative).read_bytes()).hexdigest() == expected
