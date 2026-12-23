import csv
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path

from .assets import FIX
from .live import Pace, collect
from .normalize import FIELDS


def read(path: Path, limit: int) -> list:
    with path.open(encoding="utf-8-sig", newline="") as f:
        if path.suffix.lower() == ".csv":
            from itertools import islice

            return list(islice(csv.DictReader(f), limit))
        rows = json.load(f)
        if not isinstance(rows, list):
            raise ValueError("expected JSON array")
        return rows[:limit]


def permitted(row: dict, origin: str, extra: list[str]) -> dict:
    # Only retain pre-screened property fields. Never archive a whole API envelope.
    keys = set(FIELDS[: FIELDS.index("latitude")]) | {
        "listed_at",
        "updated_at",
        "area_sqm",
        "category",
        "image_usage_status",
        "currency",
        "service_charges_aed",
        "payment_plan",
        "developer",
        "tenure",
        "parking_spaces",
        "balconies",
        "floor",
        "year_built",
        "verified",
        "has_pool",
    }
    if (
        origin == "live_authorized"
        and row.get("source") == "propertyfinder.ae"
        and "detail_fields" in row
    ):
        keys.update(
            (
                "image_urls",
                "cover_image_url",
                "floor_plan_urls",
                "image_count",
                "detail_fields",
            )
        )
    if origin == "synthetic":
        keys.add("gallery")
    if (
        row.get("image_usage_status") == "authorized"
        and isinstance(row.get("license"), str)
        and row["license"].strip()
    ):
        keys.update(
            "license attribution image_urls cover_image_url floor_plan_urls image_count".split()
        )
    for key in extra:
        if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", key) or re.search(
            "agent|phone|contact|email|address|image|photo|url|password|token|secret|owner|portrait",
            key,
            re.I,
        ):
            raise ValueError("unsafe extra field")
        keys.add(key)
    return {
        k: v
        for k, v in row.items()
        if k in keys and k not in ("data_origin", "collected_at")
    }


def append(
    root: Path,
    rows: list,
    origin: str,
    *,
    rights: str | None = None,
    image_rights: str | None = None,
    extra=(),
) -> int:
    path = root / "raw/listings.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    batch = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("expected listing object")
        payload = permitted(row, origin, extra)
        event = dict(
            source=row.get("source"),
            listing_id=row.get("listing_id"),
            source_url=row.get("source_url"),
            collected_at=datetime.now(UTC).isoformat(timespec="microseconds"),
            data_origin=origin,
            rights="CC0-1.0" if origin == "synthetic" else rights,
            image_rights=image_rights,
            attributes=payload,
        )
        batch.append(json.dumps(event, ensure_ascii=False, allow_nan=False) + "\n")
    if path.exists() and path.stat().st_size:
        with path.open("rb") as previous:
            previous.seek(-1, 2)
            if previous.read(1) != b"\n":
                raise ValueError("repair incomplete raw log before collecting")
    with path.open("a", encoding="utf8") as f:
        f.writelines(batch)
        f.flush()
        os.fsync(f.fileno())
    return len(batch)


def capture(a) -> dict:
    if not 1 <= a.limit <= 50:
        raise ValueError("limit must be 1–50")
    if (a.mode == "import") != bool(a.input) or (a.mode == "live") != bool(
        a.authorized_url
    ):
        raise ValueError("select --input for import or --authorized-url for live")
    if a.mode == "live":
        token = os.getenv(a.bearer_env) if a.bearer_env else None
        if a.bearer_env and not token:
            raise ValueError("missing token")
        rows = collect(
            a.authorized_url, a.limit, Pace(a.interval), token, allowed=a.allow_field
        )
        origin = "live_authorized"
    else:
        rows = read(a.input or FIX / "listings.json", a.limit)
        origin = "imported_authorized" if a.input else "synthetic"
    return {
        "appended": append(
            a.root,
            rows,
            origin,
            rights=a.data_license,
            image_rights=a.image_license,
            extra=a.allow_field,
        )
    }
