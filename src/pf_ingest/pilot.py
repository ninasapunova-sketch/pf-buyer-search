"""Small, private PF enrichment pilot. No image network requests."""

import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from . import live
from .collection import append
from .normalize import FIELDS
from .pipeline import ingest
from .propertyfinder import detail, protect
from .safety import prepare, request
from .storage import Store

IMAGE_KEYS = {"cover_image_url", "image_urls", "floor_plan_urls", "image_count"}
ATTRIBUTES = """listing_id source_url community subcommunity building_or_project property_type price_aed bedrooms bathrooms area_sqft completion_status handover_date furnishing title description amenities latitude longitude cover_image_url image_urls floor_plan_urls""".split()


def report(
    root: Path,
    store: Store,
    ids: list[str],
    done: list[str],
    saved: int = 0,
    *,
    label_name="Pilot",
) -> str:
    lines = [
        "# Private Property Finder completeness",
        f"Search records saved: {saved}. Detail updates: {len(done)}. Targets: {len(ids)}.",
        f"Total SQLite listings across sources: {store.db.execute('SELECT count(*) FROM listings').fetchone()[0]}. Coverage includes stored values.",
        "",
        "Unknown status and empty fields count as missing. Studio counts as populated. URL presence does not establish photo rights.",
        "",
    ]
    records = []
    for row in store.db.execute(
        "SELECT id,record FROM listings WHERE source='propertyfinder.ae' AND data_origin='live_authorized'"
    ):
        d = json.loads(row["record"])
        for k in ("actual_photo", "placeholder", "illustrative"):
            d[k] = False
        for img in store.db.execute(
            "SELECT * FROM images WHERE listing_key=? AND kind IN ('photo','illustration')",
            (row["id"],),
        ):
            if (
                not img["optimized_path"]
                or not (root / img["optimized_path"]).is_file()
            ):
                continue
            if img["placeholder"]:
                d["placeholder"] = True
                d["illustrative"] |= img["source"].startswith("Illustrative")
            elif img["original_url"]:
                d["actual_photo"] = True
        d["actual_image_url"] = bool(d.get("image_urls"))
        records.append(d)
    by_id = {d["listing_id"]: d for d in records}
    for label, group in [
        (label_name, [by_id.get(i, {}) for i in ids]),
        ("Live Property Finder catalog", records),
    ]:
        n = len(group)
        lines.extend(
            [
                f"## {label} ({n})",
                "",
                "| Attribute | Populated | Coverage |",
                "|---|---:|---:|",
            ]
        )
        for k in ATTRIBUTES + [
            "actual_image_url",
            "actual_photo",
            "placeholder",
            "illustrative",
        ]:
            count = sum(
                d.get(k) not in (None, "", [], "unknown") and d.get(k) is not False
                for d in group
            )
            pct = f"{count / n:.1%}" if n else "n/a"
            lines.append(f"| {k} | {count}/{n} | {pct} |")
        lines.append("")
    text = "\n".join(lines)
    (root / "completeness.md").write_text(text, encoding="utf8")
    return text


def run(
    root: Path,
    store: Store,
    allowed: set,
    pace: live.Pace,
    discover: bool = False,
    *,
    details: bool = False,
) -> str:
    if (root / "raw/listings.jsonl").exists():
        ingest(root, store)
    existing = (
        []
        if discover or not details
        else store.db.execute("""SELECT record FROM listings
      WHERE source='propertyfinder.ae' AND data_origin='live_authorized'
      ORDER BY last_seen,id LIMIT 5""").fetchall()
    )
    saved = 0
    if existing:
        rows = []
        for entry in existing:
            old = json.loads(entry["record"])
            row = {
                k: old[k]
                for k in FIELDS
                if k in old
                and k
                not in (
                    "field_provenance",
                    "local_image_paths",
                    "image_is_placeholder",
                    "image_source",
                    "image_usage_status",
                )
            }
            row["category"] = "residential"
            rows.append(protect(row, allowed))
    else:
        body = request(root, pace, "search", live.DUBAI)
        rows = []
        seen = set()
        for card in live.cards(body)[0]:
            identity = card["listing_id"]
            if identity in seen:
                continue
            seen.add(identity)
            old = store.db.execute(
                "SELECT record FROM listings WHERE source=? AND listing_id=? AND data_origin='live_authorized'",
                (card["source"], identity),
            ).fetchone()
            prior = json.loads(old[0]) if old else {}
            merged = {
                k: prior[k]
                for k in ATTRIBUTES + ["listed_at", "updated_at", "image_count"]
                if k in prior
            }
            merged.update(
                {k: v for k, v in card.items() if v not in (None, "", [], "unknown")}
            )
            if len(prior.get("image_urls") or []) > len(card.get("image_urls") or []):
                merged.update(
                    image_urls=prior["image_urls"],
                    cover_image_url=prior["cover_image_url"],
                )
            merged["detail_fields"] = []
            merged["image_usage_status"] = "unknown"
            rows.append(protect(merged, allowed))
            if len(rows) == 5:
                break
        append(root, rows, "live_authorized", extra=allowed - IMAGE_KEYS)
        result = ingest(root, store)
        saved = result["upserts"]
        print(f"Search saved: {saved}. Rejected: {result['rejected']}", flush=True)
    done = []
    targeted = [r["listing_id"] for r in rows]
    summary = report(root, store, targeted, done, saved)
    if not existing and saved != len(rows):
        raise ValueError("search rows rejected; inspect completeness.md")
    if not details:
        return summary
    for row in rows:
        identity = row["listing_id"]
        if not re.fullmatch(
            r"https://www\.propertyfinder\.ae/en/plp/buy/[\w-]+-for-sale-dubai-[\w-]+-"
            + re.escape(identity)
            + r"\.html",
            row["source_url"],
        ):
            raise ValueError("unexpected listing URL")
        try:
            body = request(root, pace, "detail", row["source_url"], identity)
        except live.Gone as exc:
            print(f"Unavailable listing {identity}, skipped ({exc})")
            continue
        extra = protect(detail(body, identity), allowed)
        if not extra:
            print(f"Unavailable listing {identity}, skipped")
            continue
        row.update({k: v for k, v in extra.items() if v not in (None, "", [])})
        row["detail_fields"] = sorted(
            k for k, v in extra.items() if v not in (None, "", [])
        )
        row["image_usage_status"] = "unknown"
        append(root, [row], "live_authorized", extra=allowed - IMAGE_KEYS)
        result = ingest(root, store)
        if result["rejected"]:
            raise ValueError(f"rejected listing {identity}")
        done.append(identity)
        print(f"Updated {identity} ({len(done)}/{len(rows)})", flush=True)
        report(root, store, targeted, done, saved)
    if not done:
        raise ValueError("no listings enriched")
    return report(root, store, targeted, done, saved)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path("data"))
    p.add_argument(
        "--discover", action="store_true", help="search first even with --details"
    )
    p.add_argument(
        "--details", action="store_true", help="opt in to permitted detail requests"
    )
    p.add_argument(
        "--init", action="store_true", help="allow creation of a missing database"
    )
    p.add_argument(
        "--recover-only",
        action="store_true",
        help="apply pending JSONL without network access",
    )
    p.add_argument("--interval", type=int, default=10)
    p.add_argument("--image-metadata", action="store_true")
    p.add_argument("--description", action="store_true")
    p.add_argument("--coordinates", action="store_true")
    a = p.parse_args()
    allowed = set()
    if a.image_metadata:
        allowed.update(IMAGE_KEYS)
    if a.description:
        allowed.add("description")
    if a.coordinates:
        allowed.update(["latitude", "longitude"])
    try:
        prepare(a.root, a.init)
        with closing(Store(a.root)) as store:
            if a.recover_only:
                print(ingest(a.root, store))
                return
            print(
                run(
                    a.root,
                    store,
                    allowed,
                    live.Pace(max(10, a.interval)),
                    a.discover,
                    details=a.details,
                )
            )
    except (OSError, ValueError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
