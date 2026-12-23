"""Private, search-only Dubai Marina quota run."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from .collection import append
from .live import Pace
from .normalize import normalize
from .pilot import IMAGE_KEYS, report
from .pipeline import ingest
from .propertyfinder import counts, fields, props, protect
from .safety import prepare, request
from .storage import Store

QUERIES = (
    (3, 2000000, 2300000, 20),
    (2, 2000000, 2300000, 50),
    (3, 2300001, 2530000, 15),
    (2, 2300001, 2530000, 10),
    (3, 1800000, 1999999, 10),
    (2, 1800000, 1999999, 15),
)
BASE = "https://www.propertyfinder.ae/en/buy/dubai/{}-bedroom-apartments-for-sale-dubai-marina.html"


def rank(row: dict) -> tuple:
    try:
        stamp = datetime.fromisoformat(row.get("listed_at") or "")
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=UTC)
        return (stamp.astimezone(UTC), row["listing_id"])
    except (TypeError, ValueError):
        return (datetime.min.replace(tzinfo=UTC), row["listing_id"])


def candidate(
    a: dict, beds: int, allowed: set, *, community="Dubai Marina", queries=QUERIES
) -> dict | None:
    price = a.get("price") or {}
    if (
        a.get("property_type") != "Apartment"
        or a.get("offering_type") != "Residential for Sale"
        or price.get("period") != "sell"
        or price.get("currency") != "AED"
        or a.get("is_available") is False
        or counts(a.get("bedrooms")) != beds
    ):
        return None
    identity = str(a.get("id", ""))
    link = urlsplit(
        urljoin(BASE.format(beds), a.get("share_url") or a.get("details_path") or "")
    )
    if (
        not identity.isdecimal()
        or link.scheme != "https"
        or link.netloc != "www.propertyfinder.ae"
        or not link.path.startswith("/en/plp/buy/apartment-for-sale-dubai-")
        or not link.path.endswith("-" + identity + ".html")
    ):
        return None
    try:
        data = fields(a)
    except ValueError:
        return None
    value = data.get("price_aed")
    if (
        data.get("community") != community
        or data.get("completion_status") != "ready"
        or not isinstance(value, (int, float))
        or not any(b == beds and lo <= value <= hi for b, lo, hi, _ in queries)
    ):
        return None
    data.update(
        source="propertyfinder.ae",
        listing_id=identity,
        source_url=link._replace(query="", fragment="").geturl(),
        transaction_type="sale",
        category="residential",
        emirate="Dubai",
        currency="AED",
        image_usage_status="unknown",
        detail_fields=[],
    )
    return protect(data, allowed)


def page(
    body: bytes,
    beds: int,
    index: int,
    allowed: set,
    *,
    base=None,
    community="Dubai Marina",
    queries=QUERIES,
) -> tuple:
    doc = BeautifulSoup(body, "html.parser")
    result = props(doc).get("searchResult") or {}
    meta = result.get("meta") or {}
    items = result.get("listings")
    if (
        not isinstance(items, list)
        or meta.get("page") != index
        or not isinstance(meta.get("page_count"), int)
    ):
        raise ValueError(f"unexpected search response for {beds} bedrooms page {index}")
    rows = []
    for item in items:
        a = item.get("property")
        if a and (
            row := candidate(a, beds, allowed, community=community, queries=queries)
        ):
            rows.append(row)
    base = base or BASE.format(beds)
    target = f"{base}?page={index + 1}"
    linked = any(
        urljoin(base, tag["href"]) == target
        for tag in doc.select('a[href],link[rel~="next"][href]')
    )
    if index < meta["page_count"] and not linked:
        raise ValueError(
            f"missing next link on {beds} bedrooms page {index}; incomplete search"
        )
    return rows, target if linked else None, meta["page_count"]


def select(rows: list, queries=QUERIES) -> tuple:
    unique = {}
    for row in sorted(rows, key=rank, reverse=True):
        unique.setdefault(row["listing_id"], row)
    selected = []
    groups = []
    for beds, lo, hi, quota in queries:
        matches = [
            r
            for r in unique.values()
            if r["bedrooms"] == beds and lo <= r["price_aed"] <= hi
        ]
        chosen = matches[:quota]
        selected.extend(chosen)
        groups.append(
            dict(
                bedrooms=beds,
                min_aed=lo,
                max_aed=hi,
                target=quota,
                available=len(matches),
                saved=len(chosen),
                shortfall=quota - len(chosen),
                listing_ids=[r["listing_id"] for r in chosen],
            )
        )
    return sorted(selected, key=rank, reverse=True), groups


def run(root: Path, allowed: set, interval: int = 10) -> dict:
    prepare(root, initialize=True)
    pace = Pace(max(10, interval))
    with closing(Store(root)) as store:
        if (root / "raw/listings.jsonl").exists():
            ingest(root, store)
        rows = []
        for beds in (3, 2):
            url = BASE.format(beds)
            index = 1
            while url:
                if index > 200:
                    raise ValueError(
                        "pagination safety limit reached; incomplete search"
                    )
                body = request(root, pace, f"marina-{beds}br-page-{index}", url)
                batch, url, total = page(body, beds, index, allowed)
                rows.extend(batch)
                print(
                    f"{beds} BR · page {index}/{total} · {len(batch)} matches before deduplication",
                    flush=True,
                )
                index += 1
        chosen, groups = select(rows)
        for row in chosen:
            normalize(row, "live_authorized", datetime.now(UTC).isoformat())
        append(root, chosen, "live_authorized", extra=allowed - IMAGE_KEYS)
        saved = ingest(root, store)
        if saved["upserts"] != len(chosen):
            raise ValueError("some selected rows failed validation")
        ids = [r["listing_id"] for r in chosen]
        report(root, store, ids, [], len(ids))
        summary = dict(
            completed_at=datetime.now(UTC).isoformat(),
            requests=pace.requests,
            target=120,
            saved=len(ids),
            queries=groups,
            listing_ids=ids,
        )
        temp = root / "marina-report.tmp"
        temp.write_text(json.dumps(summary, indent=2) + "\n")
        temp.replace(root / "marina-report.json")
        return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path("data/marina"))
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
        result = run(a.root, allowed, a.interval)
    except (OSError, ValueError, sqlite3.Error) as exc:
        p.error(str(exc))
    for q in result["queries"]:
        print(
            "{bedrooms} BR · AED {min_aed:,}–{max_aed:,} · {saved}/{target} saved".format(
                **q
            )
        )
    print(f"Saved {result['saved']}/120. See {a.root / 'marina-report.json'}")


if __name__ == "__main__":
    main()
