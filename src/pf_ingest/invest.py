"""Private Invest inventory. Reuse Marina's sale validation and newest-first quotas."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from . import marina
from .collection import append
from .live import Gone, Pace
from .normalize import normalize
from .pilot import IMAGE_KEYS, report
from .pipeline import ingest
from .safety import prepare, request
from .storage import Store

JVC = "Jumeirah Village Circle"
GROUPS = (
    (JVC, 0, 400000, 900000, 60),
    (JVC, 1, 650000, 1400000, 60),
    ("Arjan", 0, 400000, 900000, 30),
    ("Arjan", 1, 650000, 1400000, 30),
)
ALLOWED = (IMAGE_KEYS - {"floor_plan_urls"}) | {"description", "latitude", "longitude"}


def route(area, beds):
    slug = area.lower().replace(" ", "-")
    prefix = "1-bedroom" if beds else "studio"
    return f"https://www.propertyfinder.ae/en/buy/dubai/{prefix}-apartments-for-sale-{slug}.html"


def batch(root, db):
    data = json.loads((root / "invest-report.json").read_text())
    ids = []
    if len(data["queries"]) != len(GROUPS):
        raise ValueError("Incomplete Invest report")
    for group, (area, b, lo, hi, n) in zip(data["queries"], GROUPS):
        keys = group["listing_ids"]
        if len(keys) > n or group["saved"] != len(keys):
            raise ValueError("Invalid Invest quota")
        for key in keys:
            if (
                not isinstance(key, str)
                or not key.isdecimal()
                or not db.execute(
                    """SELECT 1 FROM listings WHERE source='propertyfinder.ae'
                AND data_origin='live_authorized' AND listing_id=? AND community=?
                AND bedrooms=? AND price_aed BETWEEN ? AND ? AND emirate='Dubai'
                AND lower(property_type)='apartment' AND completion_status='ready'
                AND source_url LIKE 'https://www.propertyfinder.ae/en/plp/buy/%'""",
                    (key, area, b, lo, hi),
                ).fetchone()
            ):
                raise ValueError("Invest catalog mismatch")
        ids.extend(keys)
    if (
        not ids
        or len(set(ids)) != len(ids)
        or data["saved"] != len(ids)
        or ids != data["listing_ids"]
    ):
        raise ValueError("Empty or inconsistent Invest batch")
    return ids


def run(root, *, checkpoint=None, pace=None):
    prepare(root, initialize=True)
    pace = pace or Pace(10)
    chosen, groups, seen = [], [], set()
    with closing(Store(root)) as store:
        if (root / "raw/listings.jsonl").exists():
            ingest(root, store)
        for area, b, lo, hi, n in GROUPS:
            base = url = route(area, b)
            rows = []
            missing = None
            queries = ((b, lo, hi, n),)
            for index in range(1, 201):
                cache = checkpoint / f"{area}-{b}-{index}.json" if checkpoint else None
                if cache and cache.exists():
                    matches, more, total = json.loads(cache.read_text())
                    url = f"{base}?page={index + 1}" if more else None
                else:
                    try:
                        body = request(
                            root, pace, f"invest-{area}-{b}br-page-{index}", url
                        )
                    except Gone as exc:
                        if index == 1:
                            raise
                        missing = {"page": index, "status": exc.status, "url": url}
                        print(
                            f"HTTP {exc.status} at {url}. Keeping pages 1–{index - 1} and ending this search.",
                            flush=True,
                        )
                        break
                    matches, url, total = marina.page(
                        body,
                        b,
                        index,
                        ALLOWED,
                        base=base,
                        community=area,
                        queries=queries,
                    )
                    if cache:
                        tmp = cache.with_suffix(".tmp")
                        tmp.write_text(json.dumps([matches, bool(url), total]))
                        tmp.replace(cache)
                rows.extend(r for r in matches if r["listing_id"] not in seen)
                print(f"{area} {b} BR page {index}/{total}", flush=True)
                if not url:
                    break
            selected, (summary,) = marina.select(rows, queries)
            summary.update(
                community=area,
                pages=index - 1 if missing else index,
                truncated=bool(url),
                advertised_pages=total,
            )
            if missing:
                summary["missing_page"] = missing
            elif url:
                print(
                    "200-page safety limit reached. Newest ranking covers scanned pages only."
                )
            groups.append(summary)
            chosen.extend(selected)
            seen.update(summary["listing_ids"])
            print(f"{area} {b} BR {len(selected)}/{n}", flush=True)
        for row in chosen:
            normalize(row, "live_authorized", datetime.now(UTC).isoformat())
        append(root, chosen, "live_authorized", extra=ALLOWED - IMAGE_KEYS)
        if ingest(root, store)["upserts"] != len(chosen):
            raise ValueError("Some Invest rows failed validation")
        ids = [r["listing_id"] for r in chosen]
        report(root, store, ids, [], len(ids), label_name="Invest")
        result = {
            "completed_at": datetime.now(UTC).isoformat(),
            "requests": pace.requests,
            "target": 180,
            "saved": len(ids),
            "queries": groups,
            "listing_ids": ids,
        }
        tmp = root / "invest-report.tmp"
        tmp.write_text(json.dumps(result, indent=2))
        tmp.replace(root / "invest-report.json")
        print(f"Saved {len(ids)}/180 unique listings")
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, required=True)
    try:
        run(p.parse_args().root)
    except (OSError, ValueError, sqlite3.Error) as exc:
        p.error(str(exc))
