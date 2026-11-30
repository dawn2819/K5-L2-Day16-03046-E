"""Validate Day 16 Track E submission files and cross-table invariants."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

EXPECTED_MANIFEST_COLS = [
    "sample_id",
    "source_name",
    "source_url",
    "source_version",
    "source_item_id",
    "access_date",
    "license_ref",
    "rights_status",
    "approved_use",
    "rights_checked_on",
    "rights_checked_by",
    "share_allowed",
    "transformations",
    "checksum",
    "role",
    "group_id",
]

EXPECTED_MAPPING_COLS = [
    "source_class",
    "target_class",
    "action",
    "rule",
    "version",
]

EXPECTED_ANNOTATION_COLS = [
    "annotation_id",
    "sample_id",
    "method",
    "source_class",
    "status",
    "target_class",
    "ignore",
    "width",
    "height",
    "x1",
    "y1",
    "x2",
    "y2",
    "reason",
    "case_tag",
]

VALID_ACTIONS = {"converted", "blocked", "review"}
VALID_METHODS = {"baseline", "proposed", "expected"}
VALID_BOOLS = {"true", "false"}
VALID_RIGHTS = {"allowed", "review", "blocked"}
VALID_SHARE = {"yes", "no", "review"}
VALID_ROLES = {"train", "dev", "pool", "test", "excluded"}


@dataclass
class ValidationResult:
    """Structured result containing validation errors and warnings."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """Return True when no blocking validation errors exist."""
        return len(self.errors) == 0


def _read_csv_checked(
    path: Path, expected_cols: list[str], result: ValidationResult
) -> list[dict[str, str]]:
    """Read a UTF-8 CSV file and verify its exact column headers."""
    if not path.exists():
        result.errors.append(f"Missing required CSV file: {path}")
        return []

    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != expected_cols:
                result.errors.append(
                    f"Header mismatch in {path.name}: "
                    f"expected {expected_cols}, got {reader.fieldnames}"
                )
                return []
            return list(reader)
    except UnicodeDecodeError as exc:
        result.errors.append(f"{path.name} is not valid UTF-8: {exc}")
        return []


def _validate_submission_json(path: Path, result: ValidationResult) -> str:
    """Validate submission.json fields and return submission status."""
    if not path.exists():
        result.errors.append(f"Missing required file: {path}")
        return "draft"

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        result.errors.append(f"Invalid JSON in {path.name}: {exc}")
        return "draft"

    if data.get("schema") != "day16-codex-v1":
        result.errors.append("submission.json: 'schema' must be 'day16-codex-v1'")
    if data.get("track") != "E":
        result.errors.append("submission.json: 'track' must be 'E'")

    status = data.get("status", "")
    if status not in {"draft", "partial", "completed"}:
        result.errors.append(
            f"submission.json: invalid 'status' ({status!r})"
        )

    if not str(data.get("group_id", "")).strip():
        result.errors.append("submission.json: 'group_id' must not be empty")

    protocol = data.get("protocol", {})
    if protocol.get("evaluation_unit") != "annotation":
        result.errors.append(
            "submission.json: protocol.evaluation_unit must be 'annotation'"
        )
    if protocol.get("box_coordinates") != "xyxy_pixel":
        result.errors.append(
            "submission.json: protocol.box_coordinates must be 'xyxy_pixel'"
        )

    return status


def _validate_manifest_rows(
    rows: list[dict[str, str]], status: str, result: ValidationResult
) -> dict[str, dict[str, str]]:
    """Validate data_manifest.csv rows and dev/pool group isolation."""
    manifest_by_id: dict[str, dict[str, str]] = {}
    dev_groups: set[str] = set()
    eval_groups: set[str] = set()

    if status == "completed" and not rows:
        result.errors.append("data_manifest.csv must not be empty when completed")
        return manifest_by_id

    for idx, row in enumerate(rows, start=2):
        sid = row["sample_id"].strip()
        if not sid:
            result.errors.append(f"data_manifest.csv row {idx}: empty sample_id")
            continue
        if sid in manifest_by_id:
            result.errors.append(
                f"data_manifest.csv row {idx}: duplicate sample_id {sid!r}"
            )
        manifest_by_id[sid] = row

        if row["rights_status"] not in VALID_RIGHTS:
            result.errors.append(
                f"data_manifest.csv row {idx}: invalid rights_status"
            )
        if row["share_allowed"] not in VALID_SHARE:
            result.errors.append(
                f"data_manifest.csv row {idx}: invalid share_allowed"
            )
        role = row["role"]
        if role not in VALID_ROLES:
            result.errors.append(f"data_manifest.csv row {idx}: invalid role")

        gid = row["group_id"].strip()
        if gid and gid != "unknown":
            if role == "dev":
                dev_groups.add(gid)
            elif role in {"pool", "test"}:
                eval_groups.add(gid)

    overlap = dev_groups & eval_groups
    if overlap:
        result.errors.append(
            "Data leakage detected: group_id appears in both dev and pool/test: "
            + ", ".join(sorted(overlap))
        )

    return manifest_by_id


def _validate_mapping_rows(
    rows: list[dict[str, str]], status: str, result: ValidationResult
) -> None:
    """Validate evidence/mapping.csv action values and target class count."""
    target_classes: set[str] = set()
    for idx, row in enumerate(rows, start=2):
        action = row["action"].strip()
        if action not in VALID_ACTIONS:
            result.errors.append(
                f"mapping.csv row {idx}: invalid action {action!r}"
            )
        if action == "converted":
            tcls = row["target_class"].strip()
            if not tcls:
                result.errors.append(
                    f"mapping.csv row {idx}: converted rule missing target_class"
                )
            else:
                target_classes.add(tcls)

    if status == "completed" and len(target_classes) < 2:
        result.errors.append(
            "mapping.csv: completed submission must define at least 2 target classes"
        )


def _parse_float(value: str) -> float | None:
    """Parse float string or return None if empty/invalid."""
    text = value.strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _validate_annotation_row(
    idx: int,
    row: dict[str, str],
    manifest_by_id: dict[str, dict[str, str]],
    result: ValidationResult,
) -> None:
    """Validate a single row in evidence/annotations.csv."""
    sid = row["sample_id"].strip()
    if sid not in manifest_by_id:
        result.errors.append(
            f"annotations.csv row {idx}: sample_id {sid!r} missing from data_manifest.csv"
        )
    else:
        m_row = manifest_by_id[sid]
        if m_row["role"] == "excluded" or m_row["rights_status"] != "allowed":
            result.errors.append(
                f"annotations.csv row {idx}: sample_id {sid!r} is excluded or not allowed"
            )

    method = row["method"].strip()
    row_status = row["status"].strip()
    ignore = row["ignore"].strip()
    if method not in VALID_METHODS:
        result.errors.append(f"annotations.csv row {idx}: invalid method {method!r}")
    if row_status not in VALID_ACTIONS:
        result.errors.append(f"annotations.csv row {idx}: invalid status {row_status!r}")
    if ignore not in VALID_BOOLS:
        result.errors.append(f"annotations.csv row {idx}: invalid ignore {ignore!r}")

    w = _parse_float(row["width"])
    h = _parse_float(row["height"])
    if w is None or h is None or w <= 0 or h <= 0:
        result.errors.append(
            f"annotations.csv row {idx}: width/height must be positive numbers"
        )
        return

    coords = [_parse_float(row[k]) for k in ("x1", "y1", "x2", "y2")]
    if row_status == "converted" and ignore == "false":
        if any(c is None for c in coords):
            result.errors.append(
                f"annotations.csv row {idx}: converted non-ignore box must fill x1,y1,x2,y2"
            )
            return
        x1, y1, x2, y2 = coords  # type: ignore[misc]
        if method in {"proposed", "expected"}:
            if not (0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
                result.errors.append(
                    f"annotations.csv row {idx}: {method} box out of bounds [0,{w}]x[0,{h}]"
                )


def _validate_annotation_groups(
    rows: list[dict[str, str]],
    manifest_by_id: dict[str, dict[str, str]],
    status: str,
    result: ValidationResult,
) -> None:
    """Validate annotation rows and cross-method consistency per annotation_id."""
    if status == "completed" and not rows:
        result.errors.append(
            "annotations.csv must not be empty when submission status is completed"
        )
        return

    grouped: dict[str, list[dict[str, str]]] = {}
    for idx, row in enumerate(rows, start=2):
        _validate_annotation_row(idx, row, manifest_by_id, result)
        aid = row["annotation_id"].strip()
        grouped.setdefault(aid, []).append(row)

    for aid, group in grouped.items():
        if not aid:
            result.errors.append("annotations.csv contains a row with empty annotation_id")
            continue
        signatures = {
            (r["sample_id"].strip(), r["source_class"].strip(), r["width"].strip(), r["height"].strip())
            for r in group
        }
        if len(signatures) > 1:
            result.errors.append(
                f"annotations.csv annotation_id={aid!r}: sample_id, source_class, width, "
                "and height must stay identical across baseline/proposed/expected"
            )
        methods = {r["method"].strip() for r in group}
        if status == "completed" and not {"baseline", "proposed"}.issubset(methods):
            result.errors.append(
                f"annotations.csv annotation_id={aid!r}: missing baseline or proposed row"
            )


def validate_repo(root_dir: Path) -> ValidationResult:
    """Run all Track E schema and invariant checks on a repository root."""
    result = ValidationResult()

    sub_status = _validate_submission_json(root_dir / "submission.json", result)
    manifest_rows = _read_csv_checked(
        root_dir / "data_manifest.csv", EXPECTED_MANIFEST_COLS, result
    )
    mapping_rows = _read_csv_checked(
        root_dir / "evidence" / "mapping.csv", EXPECTED_MAPPING_COLS, result
    )
    ann_rows = _read_csv_checked(
        root_dir / "evidence" / "annotations.csv", EXPECTED_ANNOTATION_COLS, result
    )

    if result.errors:
        return result

    manifest_by_id = _validate_manifest_rows(manifest_rows, sub_status, result)
    _validate_mapping_rows(mapping_rows, sub_status, result)
    _validate_annotation_groups(ann_rows, manifest_by_id, sub_status, result)

    if sub_status == "draft" and not ann_rows:
        result.warnings.append(
            "Submission is in 'draft' state with empty evidence tables (expected at setup)."
        )

    return result


def main() -> int:
    """CLI entrypoint for submission validation."""
    parser = argparse.ArgumentParser(description="Validate Day 16 Track E repository.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to repository root directory.",
    )
    args = parser.parse_args()

    res = validate_repo(args.root)
    for warn in res.warnings:
        print(f"[WARN] {warn}")
    for err in res.errors:
        print(f"[ERROR] {err}", file=sys.stderr)

    if res.ok:
        print("[OK] Schema and invariant checks passed.")
        return 0
    print(f"[FAILED] Found {len(res.errors)} error(s).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
