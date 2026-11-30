"""Fetch a lightweight Open Images V7 validation subset for Group 03046 (TV1)."""

from __future__ import annotations

import argparse
import hashlib
from datetime import date
from pathlib import Path

import httpx
import pandas as pd
from PIL import Image, ImageOps

OPENIMAGES_URLS = {
    "classes": "https://storage.googleapis.com/openimages/v5/class-descriptions-boxable.csv",
    "bboxes": "https://storage.googleapis.com/openimages/v5/validation-annotations-bbox.csv",
    "images": "https://storage.googleapis.com/openimages/2018_04/validation/validation-images-with-rotation.csv",
}

TARGET_SOURCE_CLASSES = [
    "Person",
    "Man",
    "Woman",
    "Boy",
    "Girl",
    "Car",
    "Taxi",
    "Van",
    "Truck",
    "Bus",
    "Bicycle",
    "Motorcycle",
]


def download_file(url: str, dest: Path, timeout: float = 60.0) -> Path:
    """Download a file via streaming HTTP GET if not already cached locally."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest

    with httpx.stream("GET", url, follow_redirects=True, timeout=timeout) as resp:
        resp.raise_for_status()
        with dest.open("wb") as handle:
            for chunk in resp.iter_bytes():
                handle.write(chunk)
    return dest


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest for a local file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def load_filtered_annotations(raw_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Download Open Images validation CSVs and filter to relevant traffic/person classes."""
    classes_path = download_file(
        OPENIMAGES_URLS["classes"], raw_dir / "class-descriptions-boxable.csv"
    )
    bboxes_path = download_file(
        OPENIMAGES_URLS["bboxes"], raw_dir / "validation-annotations-bbox.csv"
    )
    images_path = download_file(
        OPENIMAGES_URLS["images"], raw_dir / "validation-images-with-rotation.csv"
    )

    classes_df = pd.read_csv(classes_path, header=None, names=["LabelName", "ClassName"])
    class_map = dict(zip(classes_df["LabelName"], classes_df["ClassName"]))

    bboxes_df = pd.read_csv(bboxes_path)
    bboxes_df["ClassName"] = bboxes_df["LabelName"].map(class_map)
    bboxes_df = bboxes_df[bboxes_df["ClassName"].isin(TARGET_SOURCE_CLASSES)].copy()

    images_df = pd.read_csv(images_path)
    return bboxes_df, images_df


def select_dev_and_pool_images(
    bboxes_df: pd.DataFrame,
    images_df: pd.DataFrame,
    dev_count: int = 7,
    pool_count: int = 15,
    seed: int = 16,
) -> pd.DataFrame:
    """Select images covering edge-case flags and split strictly by Author into dev/pool."""
    flag_summary = (
        bboxes_df.groupby("ImageID")
        .agg(
            n_boxes=("LabelName", "count"),
            has_group=("IsGroupOf", "max"),
            has_depiction=("IsDepiction", "max"),
            has_inside=("IsInside", "max"),
            has_truncated=("IsTruncated", "max"),
            n_classes=("ClassName", "nunique"),
        )
        .reset_index()
    )

    candidates = images_df.merge(flag_summary, on="ImageID", how="inner")
    candidates = candidates[candidates["License"].str.contains("creativecommons.org/licenses/by/", na=False)]
    candidates["Author"] = candidates["Author"].fillna("unknown").astype(str)
    candidates = candidates[candidates["Author"] != "unknown"].copy()

    # Prioritize rich edge cases + multiple classes
    candidates["score"] = (
        candidates["has_group"] * 3
        + candidates["has_depiction"] * 3
        + candidates["has_inside"] * 3
        + candidates["has_truncated"] * 2
        + candidates["n_classes"]
    )
    candidates = candidates.sort_values(
        by=["score", "ImageID"], ascending=[False, True]
    ).drop_duplicates(subset=["Author"])

    sampled = candidates.head(dev_count + pool_count).sample(
        frac=1.0, random_state=seed
    ).reset_index(drop=True)
    sampled["role"] = ["dev" if i < dev_count else "pool" for i in range(len(sampled))]
    return sampled


def fetch_image_with_orientation(image_id: str, fallback_url: str, dest: Path) -> tuple[int, int]:
    """Download an image from Open Images S3 (or OriginalURL fallback) and return (width, height)."""
    s3_url = f"https://s3.amazonaws.com/open-images-dataset/validation/{image_id}.jpg"
    try:
        download_file(s3_url, dest, timeout=30.0)
    except httpx.HTTPError:
        download_file(fallback_url, dest, timeout=30.0)

    with Image.open(dest) as img:
        oriented = ImageOps.exif_transpose(img)
        return oriented.size


def main() -> int:
    """Download sample metadata, select dev/pool images, and save draft manifest/annotations."""
    parser = argparse.ArgumentParser(description="Fetch Open Images V7 sample for Track E.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--dev-images", type=int, default=7)
    parser.add_argument("--pool-images", type=int, default=15)
    parser.add_argument("--checked-by", type=str, default="2A202603046-VuVanDang")
    args = parser.parse_args()

    raw_dir = args.root / "data" / "raw"
    selected_dir = args.root / "data" / "selected"
    selected_dir.mkdir(parents=True, exist_ok=True)

    print("Downloading/loading Open Images V7 validation metadata...")
    bboxes_df, images_df = load_filtered_annotations(raw_dir)
    selected_imgs = select_dev_and_pool_images(
        bboxes_df, images_df, dev_count=args.dev_images, pool_count=args.pool_images
    )

    today = date.today().isoformat()
    manifest_rows = []
    img_dims: dict[str, tuple[int, int]] = {}

    for idx, row in selected_imgs.iterrows():
        sample_id = f"img-{idx + 1:02d}"
        image_id = str(row["ImageID"])
        img_path = selected_dir / f"{sample_id}_{image_id}.jpg"
        try:
            width, height = fetch_image_with_orientation(
                image_id, str(row["OriginalURL"]), img_path
            )
        except Exception as exc:  # noqa: BLE001
            print(f"[SKIP] Could not download {image_id}: {exc}")
            continue

        img_dims[image_id] = (width, height)
        manifest_rows.append(
            {
                "sample_id": sample_id,
                "source_name": "OpenImagesV7-Validation",
                "source_url": str(row["OriginalLandingURL"]),
                "source_version": "v7-validation",
                "source_item_id": image_id,
                "access_date": today,
                "license_ref": str(row["License"]),
                "rights_status": "allowed",
                "approved_use": "lab",
                "rights_checked_on": today,
                "rights_checked_by": args.checked_by,
                "share_allowed": "yes",
                "transformations": f"exif_transpose;rotation={row.get('Rotation', 0)}",
                "checksum": sha256_file(img_path),
                "role": str(row["role"]),
                "group_id": (
                    "author-"
                    + hashlib.sha256(str(row["Author"]).encode("utf-8")).hexdigest()[:8]
                ),
            }
        )

    manifest_out = raw_dir / "draft_data_manifest.csv"
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(manifest_rows).to_csv(manifest_out, index=False, encoding="utf-8")

    kept_ids = set(img_dims.keys())
    raw_anns = bboxes_df[bboxes_df["ImageID"].isin(kept_ids)].copy()
    id_to_sample = {r["source_item_id"]: (r["sample_id"], r["role"]) for r in manifest_rows}
    raw_anns["sample_id"] = raw_anns["ImageID"].map(lambda x: id_to_sample[x][0])
    raw_anns["role"] = raw_anns["ImageID"].map(lambda x: id_to_sample[x][1])
    raw_anns["width"] = raw_anns["ImageID"].map(lambda x: img_dims[x][0])
    raw_anns["height"] = raw_anns["ImageID"].map(lambda x: img_dims[x][1])

    raw_anns_out = raw_dir / "selected_annotations_raw.csv"
    raw_anns.to_csv(raw_anns_out, index=False, encoding="utf-8")
    print(f"Saved {len(manifest_rows)} images -> {manifest_out} and {len(raw_anns)} boxes -> {raw_anns_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
