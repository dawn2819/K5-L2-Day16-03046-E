"""Unit tests for Track E submission validation and coordinate helpers."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from src.convert_labels import normalized_to_xyxy_pixel
from src.validate_submission import (
    EXPECTED_ANNOTATION_COLS,
    EXPECTED_MANIFEST_COLS,
    EXPECTED_MAPPING_COLS,
    validate_repo,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_repo_starter_passes_validation() -> None:
    """Ensure starter repository files satisfy schema and header checks."""
    result = validate_repo(REPO_ROOT)
    assert result.ok, f"Unexpected validation errors: {result.errors}"


def test_normalized_to_xyxy_pixel() -> None:
    """Verify normalized coordinates map accurately to pixel boundaries."""
    assert normalized_to_xyxy_pixel(0.0, 0.25, 1.0, 0.75, 800, 400) == (0, 100, 800, 300)


def test_leakage_detection_catches_shared_group_id(tmp_path: Path) -> None:
    """Verify validator blocks dev/pool overlap sharing the same group_id."""
    (tmp_path / "evidence").mkdir()
    (tmp_path / "submission.json").write_text(
        json.dumps(
            {
                "schema": "day16-codex-v1",
                "group_id": "03046",
                "track": "E",
                "status": "draft",
                "protocol": {
                    "evaluation_unit": "annotation",
                    "box_coordinates": "xyxy_pixel",
                },
            }
        ),
        encoding="utf-8",
    )

    with (tmp_path / "data_manifest.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(EXPECTED_MANIFEST_COLS)
        base = [
            "OpenImagesV7",
            "https://example.org",
            "v7",
            "id1",
            "2026-11-30",
            "CC-BY-2.0",
            "allowed",
            "lab",
            "2026-11-30",
            "tester",
            "yes",
            "none",
            "abc",
        ]
        writer.writerow(["img-01", *base, "dev", "author-01"])
        writer.writerow(["img-02", *base, "pool", "author-01"])

    with (tmp_path / "evidence" / "mapping.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(EXPECTED_MAPPING_COLS)
    with (tmp_path / "evidence" / "annotations.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(EXPECTED_ANNOTATION_COLS)

    result = validate_repo(tmp_path)
    assert not result.ok
    assert any("leakage" in err.lower() for err in result.errors)
