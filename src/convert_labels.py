"""Starter label conversion pipeline for Track E (TV2).

Implements baseline class renaming and provides structured hooks for the
proposed semantic + geometry validator, ablation variants, and box overlays.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MappingRule:
    """Single class mapping rule loaded from evidence/mapping.csv."""

    source_class: str
    target_class: str
    action: str
    rule: str
    version: str


def load_mapping_rules(mapping_csv: Path) -> dict[str, MappingRule]:
    """Load source->target class rules from UTF-8 evidence/mapping.csv."""
    rules: dict[str, MappingRule] = {}
    with mapping_csv.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            src = row["source_class"].strip()
            rules[src] = MappingRule(
                source_class=src,
                target_class=row["target_class"].strip(),
                action=row["action"].strip(),
                rule=row["rule"].strip(),
                version=row["version"].strip(),
            )
    return rules


def normalized_to_xyxy_pixel(
    xmin: float,
    ymin: float,
    xmax: float,
    ymax: float,
    width: int,
    height: int,
) -> tuple[int, int, int, int]:
    """Convert normalized [0, 1] coordinates into integer pixel [x1, y1, x2, y2]."""
    return (
        round(xmin * width),
        round(ymin * height),
        round(xmax * width),
        round(ymax * height),
    )


def convert_baseline(raw_row: dict[str, str], rules: dict[str, MappingRule]) -> dict[str, str]:
    """Baseline conversion: naive class rename only without geometry or ignore checks."""
    src_cls = raw_row["ClassName"].strip()
    width = int(float(raw_row["width"]))
    height = int(float(raw_row["height"]))
    x1, y1, x2, y2 = normalized_to_xyxy_pixel(
        float(raw_row["XMin"]),
        float(raw_row["YMin"]),
        float(raw_row["XMax"]),
        float(raw_row["YMax"]),
        width,
        height,
    )

    rule = rules.get(src_cls)
    target_cls = rule.target_class if (rule and rule.target_class) else src_cls
    return {
        "annotation_id": raw_row["annotation_id"],
        "sample_id": raw_row["sample_id"],
        "method": "baseline",
        "source_class": src_cls,
        "status": "converted",
        "target_class": target_cls,
        "ignore": "false",
        "width": str(width),
        "height": str(height),
        "x1": str(x1),
        "y1": str(y1),
        "x2": str(x2),
        "y2": str(y2),
        "reason": "Naive class rename only",
        "case_tag": raw_row.get("case_tag", ""),
    }


def convert_proposed(
    raw_row: dict[str, str],
    rules: dict[str, MappingRule],
    tolerance_px: int = 0,
    min_box_px: int = 4,
) -> dict[str, str]:
    """Proposed conversion: apply mapping rules, ignore flags, and geometry clamping/blocking.

    TODO(TV2): Complete semantic flag checks (`IsGroupOf`, `IsDepiction`, `IsInside`)
    and pixel geometry checks (`tolerance_px`, clipping to `[0, W]x[0, H]`, `min_box_px`).
    """
    raise NotImplementedError("TV2: Implement proposed semantic + geometry converter.")


def main() -> int:
    """CLI entrypoint for Track E conversion pipeline."""
    parser = argparse.ArgumentParser(description="Run Track E label conversion pipeline.")
    parser.add_argument(
        "--mapping",
        type=Path,
        default=Path("evidence/mapping.csv"),
        help="Path to mapping.csv",
    )
    args = parser.parse_args()
    rules = load_mapping_rules(args.mapping)
    print(f"Loaded {len(rules)} mapping rule(s) from {args.mapping}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
