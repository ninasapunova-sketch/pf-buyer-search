"""Private Marina evidence inspection and synthetic prototype galleries."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image


def inspect_sources(root, rows, groups, report):
    evidence = report["source_audit"] = {}
    evidence["sqlite_usage"] = Counter(
        str(i["usage_status"])
        for group in groups.values()
        for i in group
        if i["kind"] == "photo"
    )
    for name in ("marina-photo-report.json", "photo-report.json"):
        path = root / name
        if path.exists():
            try:
                manifest = json.loads(path.read_text())
                evidence[name] = Counter(
                    p.get("result", "unknown") for p in manifest["photos"]
                )
            except (ValueError, KeyError, TypeError, AttributeError):
                evidence[name] = "Unreadable manifest"
    raw = root / "raw/listings.jsonl"
    latest = {}
    evidence["raw_records"] = 0
    if raw.exists():
        with raw.open() as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                    latest[event["source"], str(event["listing_id"])] = event
                    evidence["raw_records"] += 1
                except (ValueError, KeyError, TypeError):
                    evidence["invalid_raw_record"] = True
    # Do not infer permission from a download status, listing license, or old URL.
    if evidence.get("invalid_raw_record"):
        return
    for row in rows:
        event = latest.get((row["source"], row["listing_id"]))
        if not event or event.get("collected_at") != row["last_seen"]:
            continue
        rights = event.get("image_rights")
        attrs = event.get("attributes") or {}
        if (
            not isinstance(rights, str)
            or not rights.strip()
            or not isinstance(attrs, dict)
        ):
            continue
        if attrs.get("image_usage_status") not in (
            None,
            "unknown",
            "authorized",
            "licensed",
        ):
            continue
        urls = attrs.get("image_urls")
        if not isinstance(urls, list):
            continue
        for image in groups.get(row["id"], []):
            pos = image["position"]
            if (
                image["kind"] == "photo"
                and image["usage_status"] in ("unknown", "authorized", "licensed")
                and not image["redistribution_license"]
                and image["original_url"]
                and 0 <= pos < len(urls)
                and urls[pos] == image["original_url"]
            ):
                image["raw_image_rights"] = rights


def synthetic_gallery(key):
    variant = int(hashlib.sha256(key.encode()).hexdigest(), 16) % 3
    gallery, files = [], {}
    for position in range(3):
        asset = Path(__file__).with_name("interiors") / f"{variant + 3 * position}.webp"
        data = asset.read_bytes()
        with Image.open(asset, formats=["WEBP"]) as image:
            image.load()
            width, height = image.size
        sha = hashlib.sha256(data).hexdigest()
        path = f"{key.encode().hex()}/synthetic/{sha}.webp"
        files[path] = data
        gallery.append(
            {
                "listing_key": key,
                "kind": "illustration",
                "placeholder": 1,
                "position": position,
                "is_cover": int(position == 0),
                "width": width,
                "height": height,
                "object_path": path,
                "optimized_sha256": sha,
                "license": None,
                "attribution": "AI-generated illustration, not the actual property",
            }
        )
    return gallery, files
