"""Unit and end-to-end tests for Track E label conversion, ablation, and overlays."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from PIL import Image

from src.convert_labels import (
    ABLATION_SUMMARY_COLS,
    MappingRule,
    convert_baseline,
    convert_proposed,
    rotate_normalized_box,
    run_ablation,
    run_pipeline,
)
from src.validate_submission import (
    EXPECTED_MANIFEST_COLS,
    EXPECTED_MAPPING_COLS,
    validate_repo,
)


def _sample_rules() -> dict[str, MappingRule]:
    """Return representative source->target mapping rules for unit tests."""
    return {
        "Person": MappingRule("Person", "person", "converted", "Human instance", "v1"),
        "Taxi": MappingRule("Taxi", "car", "converted", "Passenger taxi as car", "v1"),
        "Car": MappingRule("Car", "car", "converted", "Passenger car", "v1"),
        "Van": MappingRule("Van", "", "review", "Van boundary vs car needs review", "v1"),
        "Bicycle": MappingRule("Bicycle", "", "blocked", "Out of target scope", "v1"),
    }


def _make_raw_row(**overrides: str) -> dict[str, str]:
    """Build a raw Open Images style annotation row with clean defaults."""
    base = {
        "annotation_id": "ann-01",
        "sample_id": "img-01",
        "ClassName": "Person",
        "XMin": "0.10",
        "YMin": "0.20",
        "XMax": "0.50",
        "YMax": "0.80",
        "IsGroupOf": "0",
        "IsDepiction": "0",
        "IsInside": "0",
        "Rotation": "0",
        "coords_need_rotation": "false",
        "width": "1000",
        "height": "500",
        "case_tag": "",
    }
    base.update(overrides)
    return base


def test_baseline_is_naive_rename_only() -> None:
    """Baseline blindly renames classes and ignores OOB coordinates and special flags."""
    rules = _sample_rules()
    raw = _make_raw_row(
        ClassName="Person",
        XMin="-0.05",
        XMax="1.05",
        IsGroupOf="1",
    )
    out = convert_baseline(raw, rules)
    assert out["method"] == "baseline"
    assert out["status"] == "converted"
    assert out["target_class"] == "person"
    assert out["ignore"] == "false"
    assert out["x1"] == "-50"
    assert out["x2"] == "1050"


def test_proposed_normal_mapping() -> None:
    """Proposed cleanly converts valid boxes into xyxy_pixel coordinates."""
    rules = _sample_rules()
    out = convert_proposed(_make_raw_row(ClassName="Taxi"), rules)
    assert out["method"] == "proposed"
    assert out["status"] == "converted"
    assert out["target_class"] == "car"
    assert out["ignore"] == "false"
    assert (out["x1"], out["y1"], out["x2"], out["y2"]) == ("100", "100", "500", "400")


def test_rotation_counterclockwise_transforms() -> None:
    """Verify 90/180/270 deg CCW rotation transforms normalized coordinates accurately."""
    assert rotate_normalized_box(0.0, 0.0, 0.5, 0.2, 0) == (0.0, 0.0, 0.5, 0.2)

    x1, y1, x2, y2 = rotate_normalized_box(0.2, 0.1, 0.8, 0.3, 90)
    assert round(x1, 4) == 0.1
    assert round(y1, 4) == 0.2
    assert round(x2, 4) == 0.3
    assert round(y2, 4) == 0.8

    rx1, ry1, rx2, ry2 = rotate_normalized_box(0.1, 0.2, 0.4, 0.6, 180)
    assert (round(rx1, 4), round(ry1, 4), round(rx2, 4), round(ry2, 4)) == (0.6, 0.4, 0.9, 0.8)

    raw = _make_raw_row(
        XMin="0.2",
        YMin="0.1",
        XMax="0.8",
        YMax="0.3",
        Rotation="90",
        coords_need_rotation="true",
        width="500",
        height="1000",
    )
    out = convert_proposed(raw, _sample_rules())
    assert (out["x1"], out["y1"], out["x2"], out["y2"]) == ("50", "200", "150", "800")


def test_boundary_overflow_tolerance_sensitivity() -> None:
    """Small 2px boundary overflow triggers review at tol=0 but passes clamped at tol=2."""
    rules = _sample_rules()
    raw = _make_raw_row(XMin="-0.002", XMax="0.500")  # -2 px on 1000px width

    strict = convert_proposed(raw, rules, tolerance_px=0)
    assert strict["status"] == "review"
    assert strict["x1"] == "0"

    tolerant = convert_proposed(raw, rules, tolerance_px=2)
    assert tolerant["status"] == "converted"
    assert tolerant["target_class"] == "person"
    assert tolerant["x1"] == "0"


def test_degenerate_and_severe_truncation_blocked() -> None:
    """Degenerate, sub-4px, and >50% truncated boxes are blocked with empty coords."""
    rules = _sample_rules()

    zero_area = convert_proposed(_make_raw_row(XMin="0.5", XMax="0.5"), rules)
    assert zero_area["status"] == "blocked"
    assert (zero_area["x1"], zero_area["x2"]) == ("", "")

    tiny = convert_proposed(_make_raw_row(XMin="0.100", XMax="0.102"), rules, min_box_px=4)
    assert tiny["status"] == "blocked"
    assert (tiny["x1"], tiny["x2"]) == ("", "")

    mostly_outside = convert_proposed(_make_raw_row(XMin="-0.8", XMax="0.2"), rules)
    assert mostly_outside["status"] == "blocked"
    assert (mostly_outside["x1"], mostly_outside["x2"]) == ("", "")


def test_semantic_edge_flags_and_class_actions() -> None:
    """Verify IsGroupOf, IsDepiction, IsInside, review, blocked, and unmapped classes."""
    rules = _sample_rules()

    grp = convert_proposed(_make_raw_row(IsGroupOf="1"), rules)
    assert (grp["status"], grp["ignore"], grp["target_class"]) == ("review", "true", "")
    assert grp["x1"] == "100"

    dep = convert_proposed(_make_raw_row(IsDepiction="1"), rules)
    assert (dep["status"], dep["ignore"], dep["target_class"]) == ("blocked", "true", "")

    ins = convert_proposed(_make_raw_row(IsInside="1"), rules)
    assert (ins["status"], ins["ignore"], ins["target_class"]) == ("blocked", "true", "")

    van = convert_proposed(_make_raw_row(ClassName="Van"), rules)
    assert (van["status"], van["ignore"]) == ("review", "false")

    bike = convert_proposed(_make_raw_row(ClassName="Bicycle"), rules)
    assert (bike["status"], bike["ignore"]) == ("blocked", "false")

    unknown = convert_proposed(_make_raw_row(ClassName="Train"), rules)
    assert (unknown["status"], unknown["ignore"]) == ("review", "false")


def test_ablation_and_end_to_end_pipeline_with_overlays(tmp_path: Path) -> None:
    """Run full pipeline on synthetic dev+pool data and verify validation + overlays."""
    selected_dir = tmp_path / "data" / "selected"
    overlays_dir = tmp_path / "outputs" / "overlays"
    evidence_dir = tmp_path / "evidence"
    selected_dir.mkdir(parents=True)
    evidence_dir.mkdir(parents=True)

    # Create two real synthetic PNGs (one share_allowed=yes, one share_allowed=no)
    Image.new("RGB", (400, 300), (120, 140, 160)).save(selected_dir / "img-01_pool.png")
    Image.new("RGB", (400, 300), (80, 90, 100)).save(selected_dir / "img-02_noshare.png")

    (tmp_path / "submission.json").write_text(
        json.dumps(
            {
                "schema": "day16-codex-v1",
                "group_id": "03046",
                "track": "E",
                "status": "completed",
                "protocol": {
                    "evaluation_unit": "annotation",
                    "box_coordinates": "xyxy_pixel",
                },
            }
        ),
        encoding="utf-8",
    )

    manifest_path = tmp_path / "data_manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(EXPECTED_MANIFEST_COLS)
        base = ["OpenImagesV7", "https://example.org", "v7", "src", "2026-11-30", "CC-BY-2.0", "allowed", "lab", "2026-11-30", "TV1", "yes", "none", "hash"]
        w.writerow(["img-00", *base, "dev", "author-dev"])
        w.writerow(["img-01", *base, "pool", "author-pool1"])
        noshare = [*base]
        noshare[10] = "no"  # share_allowed = no
        w.writerow(["img-02", *noshare, "pool", "author-pool2"])

    mapping_path = evidence_dir / "mapping.csv"
    with mapping_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(EXPECTED_MAPPING_COLS)
        w.writerow(["Person", "person", "converted", "Human instance", "v1"])
        w.writerow(["Car", "car", "converted", "Passenger car", "v1"])

    raw_anns_path = tmp_path / "raw_anns.csv"
    with raw_anns_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        cols = ["annotation_id", "sample_id", "ClassName", "XMin", "YMin", "XMax", "YMax", "IsGroupOf", "IsDepiction", "IsInside", "Rotation", "width", "height"]
        w.writerow(cols)
        # dev image boxes
        w.writerow(["dev-01", "img-00", "Person", "0.1", "0.1", "0.4", "0.5", "0", "0", "0", "0", "400", "300"])
        w.writerow(["dev-02", "img-00", "Person", "-0.005", "0.1", "0.4", "0.5", "1", "0", "0", "0", "400", "300"])
        # pool image boxes
        w.writerow(["ann-01", "img-01", "Person", "0.1", "0.2", "0.5", "0.8", "0", "0", "0", "0", "400", "300"])
        w.writerow(["ann-02", "img-01", "Car", "0.2", "0.3", "0.7", "0.7", "1", "0", "0", "0", "400", "300"])
        w.writerow(["ann-03", "img-02", "Person", "0.0", "0.0", "0.5", "0.5", "0", "1", "0", "0", "400", "300"])

    expected_path = tmp_path / "expected.csv"
    with expected_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["annotation_id", "sample_id", "method", "source_class", "status", "target_class", "ignore", "width", "height", "x1", "y1", "x2", "y2", "reason", "case_tag"])
        w.writerow(["ann-02", "img-01", "expected", "Car", "review", "", "true", "400", "300", "80", "90", "280", "210", "Crowd ignore region", "vung-bo-qua"])

    out_anns, abl_rows, overlays = run_pipeline(
        manifest_path=manifest_path,
        mapping_path=mapping_path,
        raw_annotations_path=raw_anns_path,
        out_annotations_path=evidence_dir / "annotations.csv",
        out_ablation_path=evidence_dir / "ablation_summary.csv",
        selected_dir=selected_dir,
        overlays_dir=overlays_dir,
        expected_path=expected_path,
    )

    assert len(out_anns) == 7  # 3 pool annotations * 2 methods + 1 expected row
    assert len(abl_rows) == 5
    assert list(abl_rows[0].keys()) == ABLATION_SUMMARY_COLS

    # Only img-01 has share_allowed=yes; img-02 (share_allowed=no) MUST be excluded
    assert len(overlays) == 1
    assert overlays[0].name == "img-01_compare.png"
    assert overlays[0].exists()

    # Validate full repository schema with validator
    val = validate_repo(tmp_path)
    assert val.ok, f"Validation failed: {val.errors}"


def test_run_ablation_metrics_match_expected() -> None:
    """Verify ablation captures progressive improvement from baseline to proposed."""
    rules = _sample_rules()
    raw_rows = [
        _make_raw_row(annotation_id="a1", IsGroupOf="1"),
        _make_raw_row(annotation_id="a2", XMin="-0.05", XMax="0.5"),
    ]
    expected = {
        "a1": {
            "status": "review",
            "target_class": "",
            "ignore": "true",
            "x1": "100",
            "y1": "100",
            "x2": "500",
            "y2": "400",
        },
        "a2": {
            "status": "review",
            "target_class": "",
            "ignore": "false",
            "x1": "0",
            "y1": "100",
            "x2": "500",
            "y2": "400",
        },
    }
    rows = run_ablation(raw_rows, rules, split_name="dev", expected_by_id=expected)
    by_name = {r["variant"]: r for r in rows}
    assert by_name["baseline"]["expected_matched"] == "0"
    assert by_name["only_semantic"]["expected_matched"] == "1"
    assert by_name["only_geometry"]["expected_matched"] == "1"
    assert by_name["proposed_tol0"]["expected_matched"] == "2"


def test_pipeline_autogenerates_missing_annotation_ids(tmp_path: Path) -> None:
    """Verify run_pipeline handles Open Images raw CSVs without pre-filled annotation_id."""
    selected_dir = tmp_path / "data" / "selected"
    overlays_dir = tmp_path / "outputs" / "overlays"
    evidence_dir = tmp_path / "evidence"
    selected_dir.mkdir(parents=True)
    evidence_dir.mkdir(parents=True)

    with (tmp_path / "data_manifest.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(EXPECTED_MANIFEST_COLS)
        w.writerow(["img-01", "OI", "https://example.org", "v7", "id1", "2026-11-30", "CC-BY-2.0", "allowed", "lab", "2026-11-30", "TV1", "yes", "none", "h", "pool", "a1"])

    with (evidence_dir / "mapping.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(EXPECTED_MAPPING_COLS)
        w.writerow(["Person", "person", "converted", "Human", "v1"])

    raw_path = tmp_path / "raw.csv"
    with raw_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "ClassName", "XMin", "YMin", "XMax", "YMax", "IsGroupOf", "IsDepiction", "IsInside", "width", "height"])
        w.writerow(["img-01", "Person", "0.1", "0.1", "0.5", "0.5", "0", "0", "0", "100", "100"])

    out_anns, _, _ = run_pipeline(
        manifest_path=tmp_path / "data_manifest.csv",
        mapping_path=evidence_dir / "mapping.csv",
        raw_annotations_path=raw_path,
        out_annotations_path=evidence_dir / "annotations.csv",
        out_ablation_path=evidence_dir / "ablation_summary.csv",
        selected_dir=selected_dir,
        overlays_dir=overlays_dir,
    )
    assert [r["annotation_id"] for r in out_anns] == ["ann-001", "ann-001"]

