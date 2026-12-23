import csv
import hashlib
import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from .normalize import FIELDS

COLUMNS = [
    "id",
    "first_seen",
    "last_seen",
    "data_license",
    *FIELDS,
    "thumbnail",
    "images",
]


def public_record(root: Path, out: Path, d: dict, images: list) -> dict:
    gallery = []
    for img in images:
        paths = []
        for k in ("optimized_path", "thumbnail_path"):
            src = root / img[k]
            if not src.is_file():
                break
            paths.append(src)
        if len(paths) != 2:
            continue
        item = {
            k: img[k]
            for k in (
                "source",
                "kind",
                "license",
                "redistribution_license",
                "attribution",
            )
        }
        item["placeholder"] = bool(img["placeholder"])
        for src, key in zip(paths, ("path", "thumbnail")):
            dst = Path("images") / f"{img['sha256']}-{key}.webp"
            if not (out / dst).exists():
                shutil.copyfile(src, out / dst)
            item[key] = dst.as_posix()
        gallery.append(item)
    photos = [i for i in gallery if i["kind"] == "photo"]
    paths = [i["path"] for i in photos]
    cover = photos[0] if photos else {}
    d.update(
        images=gallery,
        image_urls=paths,
        local_image_paths=paths,
        cover_image_url=cover.get("path"),
        thumbnail=cover.get("thumbnail"),
        image_source=cover.get("source"),
        image_count=len(paths),
        image_is_placeholder=cover.get("placeholder"),
        image_usage_status=("synthetic" if cover.get("placeholder") else "authorized")
        if photos
        else "unknown",
        floor_plan_urls=[i["path"] for i in gallery if i["kind"] == "floor_plan"],
    )
    return d


def build(out: Path, rows: list) -> dict:
    content = json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    (out / "listings.json").write_text(content, encoding="utf8")
    with (out / "listings.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for d in rows:
            w.writerow(
                {
                    k: json.dumps(v, sort_keys=True, ensure_ascii=False)
                    if isinstance(v, (dict, list))
                    else v
                    for k, v in d.items()
                }
            )
    digest = hashlib.sha256(content.encode())
    for p in sorted((out / "images").iterdir()):
        digest.update(p.read_bytes())
    meta = dict(
        dataset_version=digest.hexdigest(),
        schema_version="0.3",
        record_count=len(rows),
        collection_date=max((d["last_seen"] for d in rows), default=None),
        origins=Counter(d["data_origin"] for d in rows),
        sources=Counter(d["source"] for d in rows),
    )
    (out / "manifest.json").write_text(
        json.dumps(meta, sort_keys=True, indent=2) + "\n"
    )
    report = [
        "# Catalog quality",
        "",
        f"Eligible records exported · {len(rows)}",
        f"Real covers · {sum(d['image_is_placeholder'] is False for d in rows)}",
        f"Placeholder covers · {sum(d['image_is_placeholder'] is True for d in rows)}",
        f"Missing covers · {sum(not d['cover_image_url'] for d in rows)}",
        "",
        "## Origins",
        *[f"- {k} · {v}" for k, v in meta["origins"].items()],
        "",
        "## Completion status",
        *[
            f"- {k} · {v}"
            for k, v in Counter(d["completion_status"] for d in rows).items()
        ],
        "",
        "| Field | Missing |",
        "|---|---:|",
    ]
    report.extend(f"| {k} | {sum(d[k] in (None, []) for d in rows)} |" for k in COLUMNS)
    (out / "quality_report.md").write_text("\n".join(report) + "\n", encoding="utf8")
    return meta


def export(root: Path, store, **filters) -> dict:
    raw = root / "raw/listings.jsonl"
    if raw.exists() and raw.stat().st_size != store.offset():
        raise ValueError("normalize pending records before export")
    dest = root / "export"
    if dest.exists() and any(dest.iterdir()) and not (dest / "manifest.json").is_file():
        raise ValueError("unmanaged export folder")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staging = Path(tmp) / "next"
        (staging / "images").mkdir(parents=True)
        rows = [
            public_record(root, staging, d, imgs)
            for d, imgs in store.eligible(**filters)
        ]
        meta = build(staging, rows)
        backup = Path(tmp) / "previous"
        if dest.exists():
            dest.rename(backup)
        try:
            staging.rename(dest)
        except OSError:
            if backup.exists():
                backup.rename(dest)
            raise
    return meta
