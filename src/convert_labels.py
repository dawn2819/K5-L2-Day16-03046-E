"""Label conversion, geometry validation, ablation study, and overlay rendering (TV2).

Converts external Open Images V7 bounding-box annotations into the Group 03046
target schema (`xyxy_pixel`), comparing naive class renaming (`baseline`) against
semantic + geometric validation (`proposed`) and ablation configurations.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont, ImageOps

from src.validate_submission import EXPECTED_ANNOTATION_COLS

ABLATION_SUMMARY_COLS = [
    "variant",
    "split",
    "tolerance_px",
    "total_boxes",
    "converted_count",
    "review_count",
    "blocked_count",
    "ignore_count",
    "out_of_bounds_count",
    "degenerate_count",
    "expected_matched",
    "expected_total",
    "expected_match_rate",
]

STATUS_COLORS = {
    "converted": (34, 197, 94),  # Green
    "review": (245, 158, 11),    # Amber / Orange
    "blocked": (239, 68, 68),    # Red
}


@dataclass(frozen=True)
class MappingRule:
    """Single class mapping rule loaded from evidence/mapping.csv."""

    source_class: str
    target_class: str
    action: str
    rule: str
    version: str


@dataclass(frozen=True)
class ConverterConfig:
    """Configuration toggling semantic, rotation, and geometry validation steps."""

    method_name: str
    enable_semantic: bool = True
    enable_geometry: bool = True
    apply_rotation: bool = True
    tolerance_px: int = 0
    min_box_px: int = 4
    min_area_keep_ratio: float = 0.5


def load_mapping_rules(mapping_csv: Path) -> dict[str, MappingRule]:
    """Load source->target class rules from UTF-8 evidence/mapping.csv."""
    rules: dict[str, MappingRule] = {}
    with mapping_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            src = row["source_class"].strip()
            if not src:
                continue
            rules[src] = MappingRule(
                source_class=src,
                target_class=row["target_class"].strip(),
                action=row["action"].strip(),
                rule=row["rule"].strip(),
                version=row["version"].strip(),
            )
    return rules


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    """Load rows from a UTF-8 CSV file."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _is_truthy(value: object) -> bool:
    """Return True if a CSV flag value represents 1/true/yes."""
    text = str(value or "").strip().lower()
    return text in {"1", "1.0", "true", "yes"}


def _parse_rotation_deg(raw_row: dict[str, str]) -> int:
    """Parse counterclockwise Rotation degrees (0, 90, 180, 270) from metadata."""
    raw_val = str(raw_row.get("Rotation", "0") or "0").strip().lower()
    if raw_val in {"", "nan", "none"}:
        return 0
    deg = int(float(raw_val)) % 360
    return deg if deg in {0, 90, 180, 270} else 0


def rotate_normalized_box(
    xmin: float,
    ymin: float,
    xmax: float,
    ymax: float,
    rotation_ccw_deg: int,
) -> tuple[float, float, float, float]:
    """Rotate normalized [0, 1] box coordinates counterclockwise by 0/90/180/270 deg."""
    deg = rotation_ccw_deg % 360
    if deg == 0:
        return xmin, ymin, xmax, ymax
    if deg == 90:
        return ymin, 1.0 - xmax, ymax, 1.0 - xmin
    if deg == 180:
        return 1.0 - xmax, 1.0 - ymax, 1.0 - xmin, 1.0 - ymin
    if deg == 270:
        return 1.0 - ymax, xmin, 1.0 - ymin, xmax
    raise ValueError(f"Unsupported rotation angle: {rotation_ccw_deg}")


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


def _apply_semantic_rules(
    raw_row: dict[str, str],
    src_cls: str,
    rules: dict[str, MappingRule],
) -> tuple[str, str, str, str]:
    """Evaluate semantic flags and mapping rules -> (status, target_class, ignore, reason)."""
    if _is_truthy(raw_row.get("IsInside")):
        return ("blocked", "", "true", "IsInside=1: inside-object viewpoint blocked")
    if _is_truthy(raw_row.get("IsDepiction")):
        return ("blocked", "", "true", "IsDepiction=1: non-physical depiction blocked")
    if _is_truthy(raw_row.get("IsGroupOf")):
        return ("review", "", "true", "IsGroupOf=1: crowd/group region marked ignore")

    rule = rules.get(src_cls)
    if rule is None:
        return ("review", "", "false", f"Unmapped source_class {src_cls!r} requires review")
    if rule.action == "blocked":
        return ("blocked", "", "false", rule.rule or f"Blocked class: {src_cls}")
    if rule.action == "review":
        return ("review", "", "false", rule.rule or f"Review class: {src_cls}")
    return ("converted", rule.target_class, "false", rule.rule or f"Mapped {src_cls}->{rule.target_class}")


def _apply_geometry_rules(
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    width: int,
    height: int,
    status: str,
    target_class: str,
    ignore: str,
    reason: str,
    cfg: ConverterConfig,
) -> tuple[str, str, str, tuple[str, str, str, str], str]:
    """Validate box geometry, handle boundary overflow, and check min box dimensions."""
    if x2 <= x1 or y2 <= y1:
        return (
            "blocked",
            "",
            "false",
            ("", "", "", ""),
            f"Degenerate box (x2<=x1 or y2<=y1): raw=({x1},{y1},{x2},{y2})",
        )

    overflow = max(0 - x1, 0 - y1, x2 - width, y2 - height)
    cx1 = max(0, min(width, x1))
    cy1 = max(0, min(height, y1))
    cx2 = max(0, min(width, x2))
    cy2 = max(0, min(height, y2))

    if cx2 <= cx1 or cy2 <= cy1:
        return (
            "blocked",
            "",
            "false",
            ("", "", "", ""),
            f"Box completely outside [0,{width}]x[0,{height}]",
        )

    clipped_w = cx2 - cx1
    clipped_h = cy2 - cy1
    if clipped_w < cfg.min_box_px or clipped_h < cfg.min_box_px:
        return (
            "blocked",
            "",
            "false",
            ("", "", "", ""),
            f"Box smaller than min_box_px={cfg.min_box_px} ({clipped_w}x{clipped_h})",
        )

    orig_area = (x2 - x1) * (y2 - y1)
    clipped_area = clipped_w * clipped_h
    area_ratio = clipped_area / orig_area if orig_area > 0 else 0.0

    if overflow > 0 and area_ratio < cfg.min_area_keep_ratio:
        return (
            "blocked",
            "",
            "false",
            ("", "", "", ""),
            f"Severe boundary truncation: kept area {area_ratio:.2f} < {cfg.min_area_keep_ratio:.2f}",
        )

    coords = (str(cx1), str(cy1), str(cx2), str(cy2))
    if overflow > cfg.tolerance_px:
        new_status = "review" if status == "converted" else status
        new_target = "" if new_status != "converted" else target_class
        return (
            new_status,
            new_target,
            ignore,
            coords,
            f"{reason}; boundary overflow {overflow}px > tolerance_px={cfg.tolerance_px}",
        )

    if overflow > 0:
        return (
            status,
            target_class,
            ignore,
            coords,
            f"{reason}; clamped {overflow}px within tolerance_px={cfg.tolerance_px}",
        )

    return (status, target_class, ignore, coords, reason)


def convert_annotation(
    raw_row: dict[str, str],
    rules: dict[str, MappingRule],
    cfg: ConverterConfig,
) -> dict[str, str]:
    """Convert one raw annotation row according to the provided ConverterConfig."""
    src_cls = raw_row["ClassName"].strip()
    width = int(float(raw_row["width"]))
    height = int(float(raw_row["height"]))

    xmin = float(raw_row["XMin"])
    ymin = float(raw_row["YMin"])
    xmax = float(raw_row["XMax"])
    ymax = float(raw_row["YMax"])

    rotation_deg = _parse_rotation_deg(raw_row) if cfg.apply_rotation else 0
    if rotation_deg != 0 and _is_truthy(raw_row.get("coords_need_rotation", "false")):
        xmin, ymin, xmax, ymax = rotate_normalized_box(
            xmin, ymin, xmax, ymax, rotation_deg
        )

    x1, y1, x2, y2 = normalized_to_xyxy_pixel(xmin, ymin, xmax, ymax, width, height)

    if cfg.enable_semantic:
        status, target_cls, ignore, reason = _apply_semantic_rules(
            raw_row, src_cls, rules
        )
    else:
        rule = rules.get(src_cls)
        target_cls = rule.target_class if (rule and rule.target_class) else src_cls
        status, ignore, reason = "converted", "false", "Naive class rename only"

    if cfg.enable_geometry:
        status, target_cls, ignore, coords, reason = _apply_geometry_rules(
            x1, y1, x2, y2, width, height, status, target_cls, ignore, reason, cfg
        )
    else:
        coords = (str(x1), str(y1), str(x2), str(y2))

    return {
        "annotation_id": str(raw_row.get("annotation_id", "") or "").strip(),
        "sample_id": raw_row["sample_id"].strip(),
        "method": cfg.method_name,
        "source_class": src_cls,
        "status": status,
        "target_class": target_cls,
        "ignore": ignore,
        "width": str(width),
        "height": str(height),
        "x1": coords[0],
        "y1": coords[1],
        "x2": coords[2],
        "y2": coords[3],
        "reason": reason,
        "case_tag": str(raw_row.get("case_tag", "") or "").strip(),
    }


def convert_baseline(
    raw_row: dict[str, str], rules: dict[str, MappingRule]
) -> dict[str, str]:
    """Baseline conversion: naive class rename without geometry or semantic checks."""
    return convert_annotation(
        raw_row,
        rules,
        ConverterConfig(
            method_name="baseline",
            enable_semantic=False,
            enable_geometry=False,
            apply_rotation=False,
        ),
    )


def convert_proposed(
    raw_row: dict[str, str],
    rules: dict[str, MappingRule],
    tolerance_px: int = 0,
    min_box_px: int = 4,
) -> dict[str, str]:
    """Proposed conversion: semantic rules, ignore flags, and geometry validation."""
    return convert_annotation(
        raw_row,
        rules,
        ConverterConfig(
            method_name="proposed",
            enable_semantic=True,
            enable_geometry=True,
            apply_rotation=True,
            tolerance_px=tolerance_px,
            min_box_px=min_box_px,
        ),
    )


def _row_matches_expected(pred: dict[str, str], exp: dict[str, str], tolerance_px: int) -> bool:
    """Check whether a converted row matches an expected edge-case row."""
    if (
        pred["status"] != exp["status"]
        or pred["target_class"] != exp["target_class"]
        or pred["ignore"] != exp["ignore"]
    ):
        return False

    pred_coords = [pred[k] for k in ("x1", "y1", "x2", "y2")]
    exp_coords = [exp[k] for k in ("x1", "y1", "x2", "y2")]
    if all(v == "" for v in exp_coords):
        return all(v == "" for v in pred_coords)
    if any(v == "" for v in pred_coords) or any(v == "" for v in exp_coords):
        return False
    return all(abs(float(p) - float(e)) <= tolerance_px for p, e in zip(pred_coords, exp_coords))


def run_ablation(
    raw_rows: list[dict[str, str]],
    rules: dict[str, MappingRule],
    split_name: str,
    expected_by_id: dict[str, dict[str, str]] | None = None,
) -> list[dict[str, str]]:
    """Run baseline, semantic-only, geometry-only, and proposed ablation variants."""
    configs = [
        ("baseline", ConverterConfig("baseline", enable_semantic=False, enable_geometry=False, apply_rotation=False, tolerance_px=0)),
        ("only_semantic", ConverterConfig("only_semantic", enable_semantic=True, enable_geometry=False, apply_rotation=False, tolerance_px=0)),
        ("only_geometry", ConverterConfig("only_geometry", enable_semantic=False, enable_geometry=True, apply_rotation=True, tolerance_px=0)),
        ("proposed_tol0", ConverterConfig("proposed_tol0", enable_semantic=True, enable_geometry=True, apply_rotation=True, tolerance_px=0)),
        ("proposed_tol2", ConverterConfig("proposed_tol2", enable_semantic=True, enable_geometry=True, apply_rotation=True, tolerance_px=2)),
    ]

    summary_rows: list[dict[str, str]] = []
    expected_map = expected_by_id or {}

    for variant_name, cfg in configs:
        preds = [convert_annotation(row, rules, cfg) for row in raw_rows]
        oob_count = 0
        deg_count = 0
        for row in preds:
            w = float(row["width"])
            h = float(row["height"])
            if all(row[k] != "" for k in ("x1", "y1", "x2", "y2")):
                x1, y1, x2, y2 = (float(row[k]) for k in ("x1", "y1", "x2", "y2"))
                if x2 <= x1 or y2 <= y1:
                    deg_count += 1
                if x1 < 0 or y1 < 0 or x2 > w or y2 > h:
                    oob_count += 1

        exp_total = 0
        exp_matched = 0
        for row in preds:
            aid = row["annotation_id"]
            if aid in expected_map:
                exp_total += 1
                if _row_matches_expected(row, expected_map[aid], cfg.tolerance_px):
                    exp_matched += 1

        match_rate = f"{exp_matched}/{exp_total} ({100.0 * exp_matched / exp_total:.1f}%)" if exp_total else "N/A"
        summary_rows.append(
            {
                "variant": variant_name,
                "split": split_name,
                "tolerance_px": str(cfg.tolerance_px),
                "total_boxes": str(len(preds)),
                "converted_count": str(sum(1 for r in preds if r["status"] == "converted")),
                "review_count": str(sum(1 for r in preds if r["status"] == "review")),
                "blocked_count": str(sum(1 for r in preds if r["status"] == "blocked")),
                "ignore_count": str(sum(1 for r in preds if r["ignore"] == "true")),
                "out_of_bounds_count": str(oob_count),
                "degenerate_count": str(deg_count),
                "expected_matched": str(exp_matched),
                "expected_total": str(exp_total),
                "expected_match_rate": match_rate,
            }
        )

    return summary_rows


def _load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    """Load Pillow default font scaled to requested pixel size when supported."""
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _draw_panel(img: Image.Image, rows: Iterable[dict[str, str]], title: str) -> Image.Image:
    """Draw labeled bounding boxes onto a copy of an image with a top banner."""
    banner_h = 40
    header_font = _load_font(18)
    tag_font = _load_font(14)

    canvas = Image.new("RGB", (img.width, img.height + banner_h), (24, 24, 27))
    canvas.paste(img.convert("RGB"), (0, banner_h))
    draw = ImageDraw.Draw(canvas)
    draw.text((10, 10), title, fill=(255, 255, 255), font=header_font)

    for row in rows:
        if any(row[k] == "" for k in ("x1", "y1", "x2", "y2")):
            continue
        x1 = int(float(row["x1"]))
        y1 = int(float(row["y1"])) + banner_h
        x2 = int(float(row["x2"]))
        y2 = int(float(row["y2"])) + banner_h
        color = STATUS_COLORS.get(row["status"], (59, 130, 246))
        draw.rectangle([x1, y1, x2, y2], outline=color, width=3)

        cls_label = row["target_class"] or row["source_class"]
        tag = f"{cls_label} [{row['status']}]"
        if row["ignore"] == "true":
            tag += " (ignore)"

        bbox = draw.textbbox((0, 0), tag, font=tag_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        text_y = max(banner_h + 2, y1 - th - 6)
        draw.rectangle([x1, text_y, x1 + tw + 8, text_y + th + 6], fill=color)
        draw.text((x1 + 4, text_y + 2), tag, fill=(0, 0, 0), font=tag_font)

    return canvas


def _find_sample_image(selected_dir: Path, sample_id: str) -> Path | None:
    """Locate the image file matching sample_id inside data/selected/."""
    matches = sorted(selected_dir.glob(f"{sample_id}_*")) + sorted(selected_dir.glob(f"{sample_id}.*"))
    for candidate in matches:
        if candidate.is_file() and candidate.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            return candidate
    return None


def render_overlays(
    manifest_rows: list[dict[str, str]],
    annotation_rows: list[dict[str, str]],
    selected_dir: Path,
    overlays_dir: Path,
    max_images: int = 5,
) -> list[Path]:
    """Render side-by-side baseline vs proposed overlay PNGs for share_allowed=yes samples."""
    overlays_dir.mkdir(parents=True, exist_ok=True)
    shareable_ids = {
        r["sample_id"].strip()
        for r in manifest_rows
        if r["rights_status"].strip() == "allowed" and r["share_allowed"].strip() == "yes"
    }

    by_sample: dict[str, dict[str, list[dict[str, str]]]] = {}
    for row in annotation_rows:
        sid = row["sample_id"].strip()
        method = row["method"].strip()
        if sid in shareable_ids and method in {"baseline", "proposed"}:
            by_sample.setdefault(sid, {"baseline": [], "proposed": []})[method].append(row)

    # Prioritize samples that differ between baseline and proposed (edge cases)
    def _diff_score(sid: str) -> int:
        props = by_sample[sid]["proposed"]
        return sum(1 for r in props if r["status"] != "converted" or r["ignore"] == "true")

    ordered_ids = sorted(by_sample.keys(), key=lambda s: (-_diff_score(s), s))[:max_images]
    rendered: list[Path] = []

    for sid in ordered_ids:
        img_path = _find_sample_image(selected_dir, sid)
        if img_path is None:
            continue
        with Image.open(img_path) as raw_img:
            src_img = ImageOps.exif_transpose(raw_img)
            left = _draw_panel(src_img, by_sample[sid]["baseline"], f"{sid} | Baseline (rename only)")
            right = _draw_panel(src_img, by_sample[sid]["proposed"], f"{sid} | Proposed (semantic + geometry)")

        gap = 8
        footer_h = 34
        footer_font = _load_font(16)
        combined = Image.new(
            "RGB",
            (left.width + right.width + gap, max(left.height, right.height) + footer_h),
            (15, 23, 42),
        )
        combined.paste(left, (0, 0))
        combined.paste(right, (left.width + gap, 0))
        footer_draw = ImageDraw.Draw(combined)
        footer_draw.text(
            (10, left.height + 8),
            "Legend: GREEN=converted | ORANGE=review/ignore | RED=blocked",
            fill=(226, 232, 240),
            font=footer_font,
        )

        out_path = overlays_dir / f"{sid}_compare.png"
        combined.save(out_path)
        rendered.append(out_path)

    return rendered


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    """Write rows to a UTF-8 CSV file with exact fieldnames."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline(
    manifest_path: Path,
    mapping_path: Path,
    raw_annotations_path: Path,
    out_annotations_path: Path,
    out_ablation_path: Path,
    selected_dir: Path,
    overlays_dir: Path,
    expected_path: Path | None = None,
    eval_split: str = "pool",
    ablation_split: str = "dev",
    tolerance_px: int = 0,
    min_box_px: int = 4,
    max_overlays: int = 5,
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[Path]]:
    """Run end-to-end conversion on eval_split, ablation on ablation_split, and render overlays."""
    manifest_rows = load_csv_rows(manifest_path)
    role_by_sample = {r["sample_id"].strip(): r["role"].strip() for r in manifest_rows}
    rules = load_mapping_rules(mapping_path)
    raw_rows = load_csv_rows(raw_annotations_path)
    for idx, row in enumerate(raw_rows, start=1):
        if not str(row.get("annotation_id", "") or "").strip():
            row["annotation_id"] = f"ann-{idx:03d}"

    expected_rows: list[dict[str, str]] = []
    if expected_path and expected_path.exists():
        expected_rows = [
            r for r in load_csv_rows(expected_path) if r.get("method", "").strip() == "expected"
        ]
    expected_by_id = {r["annotation_id"].strip(): r for r in expected_rows}

    eval_raw = [
        r for r in raw_rows if role_by_sample.get(r["sample_id"].strip()) == eval_split
    ]
    ablation_raw = [
        r for r in raw_rows if role_by_sample.get(r["sample_id"].strip()) == ablation_split
    ]
    if not ablation_raw:
        ablation_raw = eval_raw
        ablation_split = eval_split

    output_annotations: list[dict[str, str]] = []
    for raw_row in eval_raw:
        base_row = convert_baseline(raw_row, rules)
        prop_row = convert_proposed(
            raw_row, rules, tolerance_px=tolerance_px, min_box_px=min_box_px
        )
        aid = base_row["annotation_id"]
        if aid in expected_by_id and expected_by_id[aid].get("case_tag"):
            tag = expected_by_id[aid]["case_tag"].strip()
            base_row["case_tag"] = tag
            prop_row["case_tag"] = tag

        output_annotations.append(base_row)
        output_annotations.append(prop_row)
        if aid in expected_by_id:
            output_annotations.append(expected_by_id[aid])

    write_csv(out_annotations_path, EXPECTED_ANNOTATION_COLS, output_annotations)

    ablation_rows = run_ablation(
        ablation_raw, rules, split_name=ablation_split, expected_by_id=expected_by_id
    )
    write_csv(out_ablation_path, ABLATION_SUMMARY_COLS, ablation_rows)

    overlay_paths = render_overlays(
        manifest_rows, output_annotations, selected_dir, overlays_dir, max_images=max_overlays
    )
    return output_annotations, ablation_rows, overlay_paths


def main() -> int:
    """CLI entrypoint for Track E label conversion, ablation, and overlays."""
    parser = argparse.ArgumentParser(description="Run Track E label conversion pipeline.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--mapping", type=Path, default=None)
    parser.add_argument("--raw-annotations", type=Path, default=None)
    parser.add_argument("--expected", type=Path, default=None)
    parser.add_argument("--eval-split", type=str, default="pool")
    parser.add_argument("--ablation-split", type=str, default="dev")
    parser.add_argument("--tolerance-px", type=int, default=0)
    parser.add_argument("--min-box-px", type=int, default=4)
    parser.add_argument("--max-overlays", type=int, default=5)
    args = parser.parse_args()

    manifest = args.manifest or (args.root / "data_manifest.csv")
    mapping = args.mapping or (args.root / "evidence" / "mapping.csv")
    default_raw = args.root / "data" / "selected_annotations.csv"
    if not default_raw.exists():
        default_raw = args.root / "data" / "raw" / "selected_annotations_raw.csv"
    raw_anns = args.raw_annotations or default_raw
    expected = args.expected or (args.root / "data" / "expected_edge_cases.csv")

    rules = load_mapping_rules(mapping)
    if not raw_anns.exists():
        print(
            f"Loaded {len(rules)} mapping rule(s) from {mapping}. "
            f"Raw annotations not found at {raw_anns}; skipping conversion."
        )
        return 0

    anns, abl, overlays = run_pipeline(
        manifest_path=manifest,
        mapping_path=mapping,
        raw_annotations_path=raw_anns,
        out_annotations_path=args.root / "evidence" / "annotations.csv",
        out_ablation_path=args.root / "evidence" / "ablation_summary.csv",
        selected_dir=args.root / "data" / "selected",
        overlays_dir=args.root / "outputs" / "overlays",
        expected_path=expected if expected.exists() else None,
        eval_split=args.eval_split,
        ablation_split=args.ablation_split,
        tolerance_px=args.tolerance_px,
        min_box_px=args.min_box_px,
        max_overlays=args.max_overlays,
    )
    print(
        f"Wrote {len(anns)} annotation row(s), {len(abl)} ablation row(s), "
        f"and {len(overlays)} overlay image(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
