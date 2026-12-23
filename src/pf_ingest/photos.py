"""Private photo pilot. Reads the existing gallery, never discovers listings."""

import argparse
import json
import re
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

from .assets import MAX
from .live import Pace
from .media import Library
from .safety import prepare
from .storage import Store

HOST = "static.shared.propertyfinder.ae"
PHOTO = re.compile(
    rf"https://{re.escape(HOST)}/media/images/listing/[A-Za-z0-9_-]+/"
    r"[A-Za-z0-9_-]+/668x452\.jpg(?:\?v=[a-fA-F0-9]{32})?"
)


def marina_ids(root: Path) -> list[str]:
    path = root / "marina-report.json"
    if not path.is_file():
        raise ValueError(
            "missing marina-report.json; complete Run-Marina.command first"
        )
    batch = json.loads(path.read_text(encoding="utf8"))
    ids = batch.get("listing_ids") if isinstance(batch, dict) else None
    if (
        not isinstance(ids, list)
        or len(ids) > 120
        or not all(isinstance(i, str) and i.isdecimal() for i in ids)
        or len(set(ids)) != len(ids)
        or batch.get("saved") != len(ids)
    ):
        raise ValueError("invalid Marina batch report")
    if not ids:
        raise ValueError("latest Marina batch is empty")
    return ids


def plan(
    db: sqlite3.Connection, batch: list[str] | None = None, *, invest=False
) -> list:
    query = (
        "SELECT id,listing_id FROM listings WHERE source='propertyfinder.ae' "
        "AND data_origin='live_authorized' "
    )
    if batch is None:
        listings = db.execute(query + "ORDER BY first_seen,id LIMIT 6").fetchall()
        if not 1 <= len(listings) <= 5:
            raise ValueError("use the original pilot catalog with 1–5 live PF listings")
        limit = 4
    else:
        listings = []
        for listing_id in batch:
            row = db.execute(
                query
                + "AND listing_id=? "
                + (
                    "AND community IN ('Jumeirah Village Circle','Arjan')"
                    if invest
                    else "AND community='Dubai Marina'"
                ),
                (listing_id,),
            ).fetchone()
            if not row:
                raise ValueError("Batch report and catalog do not match")
            listings.append(row)
        limit = 3
    rows = []
    for identity, listing in listings:
        if not re.fullmatch("[a-f0-9]{64}", identity):
            raise ValueError("invalid storage ID")
        remaining = limit
        for item in db.execute(
            "SELECT * FROM images WHERE listing_key=? AND kind='photo' "
            "AND source='propertyfinder.ae' AND placeholder=0 "
            "AND usage_status IN ('unknown','authorized') ORDER BY is_cover DESC, position LIMIT ?",
            (identity, -1 if invest else limit),
        ):
            if PHOTO.fullmatch(item["original_url"] or ""):
                rows.append(dict(item, listing_id=listing))
                remaining -= 1
                if not remaining:
                    break
    return sorted(rows, key=lambda r: (not r["is_cover"], r["position"]))


def fetch(row: dict, pace: Pace, root: Path) -> tuple[bytes, str] | None:
    url = row["original_url"]
    if not PHOTO.fullmatch(url):
        raise ValueError("unexpected photo URL")
    u = urlsplit(url)
    conn = HTTPSConnection(HOST, timeout=10)
    log = root / "logs/requests.jsonl"
    log.parent.mkdir(mode=0o700, exist_ok=True)
    pace.wait()
    event = {
        "timestamp": datetime.now(UTC).isoformat(),
        "stage": "private_photo",
        "listing_id": row["listing_id"],
        "position": row["position"],
        "url": url.partition("?")[0],
        "status": None,
    }
    try:
        conn.request(
            "GET",
            u.path + ("?" + u.query if u.query else ""),
            headers={"User-Agent": "PFBuyerPilot/0.3", "Accept": "image/jpeg"},
        )
        res = conn.getresponse()
        event["status"] = res.status
        if res.status in (404, 410):
            return None
        if res.status != 200:
            hint = res.getheader("Retry-After")
            raise ValueError(
                f"photo run stopped on HTTP {res.status}"
                + (f" Retry-After {hint}" if hint else "")
            )
        if res.headers.get_content_type() != "image/jpeg":
            raise ValueError("expected JPEG; stopping")
        data = res.read(MAX + 1)
        if len(data) > MAX:
            return None
        return data, "image/jpeg"
    finally:
        conn.close()
        with log.open("a", encoding="utf8") as f:
            f.write(json.dumps(event) + "\n")


def save(store: Store, row: dict, info: dict) -> None:
    db = store.db
    with db:
        cur = db.execute(
            """UPDATE images SET original_path=:original_path, optimized_path=:local_path,
        thumbnail_path=:thumbnail_path,sha256=:sha256,width=:width,height=:height
        WHERE listing_key=:listing_key AND kind='photo' AND position=:position AND original_url=:original_url""",
            dict(row, **info),
        )
        if cur.rowcount != 1:
            raise ValueError("gallery changed; stop and inspect database")
        key = row["listing_key"]
        d = json.loads(
            db.execute("SELECT record FROM listings WHERE id=?", (key,)).fetchone()[0]
        )
        paths = [
            r[0]
            for r in db.execute(
                "SELECT optimized_path FROM images WHERE listing_key=? AND kind='photo' AND optimized_path IS NOT NULL ORDER BY position",
                (key,),
            )
        ]
        d.update(
            local_image_paths=list(dict.fromkeys(paths)),
            image_is_placeholder=False,
            image_source="propertyfinder.ae",
        )
        db.execute(
            "UPDATE listings SET record=? WHERE id=?",
            (json.dumps(d, ensure_ascii=False), key),
        )


def grouped(rows, batch, callback):
    if callback is None:
        yield from rows
        return
    by_id = {key: [] for key in batch}
    for row in rows:
        by_id[row["listing_id"]].append(row)
    for start in range(0, len(batch), 10):
        keys = batch[start : start + 10]
        for key in keys:
            yield from by_id[key]
        callback(keys)


def run(
    root: Path,
    interval: int = 10,
    *,
    marina: bool = False,
    invest: bool = False,
    on_batch=None,
    pace=None,
) -> None:
    if invest and marina:
        raise ValueError("Choose one batch")
    batch = marina_ids(root) if marina else None
    report = root / ("marina-photo-report.json" if marina else "photo-report.json")
    prepare(root)
    pace = pace or Pace(max(interval, 10))
    initial_requests = pace.requests
    library = Library(root, None)
    with closing(Store(root)) as store:
        if invest:
            from .invest import batch as invest_batch

            batch = invest_batch(root, store.db)
            report = root / "invest-photo-report.json"
        rows = plan(store.db, batch, invest=invest)
        if not rows and on_batch is None:
            raise ValueError(
                "no eligible stored photo URLs; check image metadata collection"
            )
        print(f"Processing {len(rows)} saved photo URLs", flush=True)
        # Retain paths rather than hundreds of JPEG payloads in memory.
        cache: dict[str, Path | None] = {}
        results = []
        processed = []
        try:
            for progress, row in enumerate(grouped(rows, batch, on_batch), 1):
                processed.append(row)
                print(
                    f"[{progress}/{len(rows)}] Listing {row['listing_id']} photo {row['position'] + 1}",
                    flush=True,
                )
                url = row["original_url"]
                entry = {
                    "listing_id": row["listing_id"],
                    "position": row["position"],
                    "result": "stopped",
                }
                results.append(entry)
                if all(
                    row[k] and (root / row[k]).is_file()
                    for k in ("original_path", "optimized_path", "thumbnail_path")
                ):
                    cache[url] = root / row["original_path"]
                    entry["result"] = "cached"
                    continue
                if url in cache:
                    cached = cache[url]
                    pair = (cached.read_bytes(), "image/jpeg") if cached else None
                else:
                    pair = fetch(row, pace, root)
                    cache[url] = None
                if not pair:
                    entry["result"] = "unavailable"
                    continue
                try:
                    info = library.render(*pair, Path(row["listing_key"]))[0]
                except (
                    ValueError,
                    Image.UnidentifiedImageError,
                    Image.DecompressionBombError,
                    SyntaxError,
                ):
                    entry["result"] = "invalid"
                    continue
                cache[url] = root / info["original_path"]
                save(store, row, info)
                entry["result"] = "saved"
        finally:
            available = [i for i in results if i["result"] in ("saved", "cached")]
            summary = {
                "planned": len(rows),
                "requests": pace.requests - initial_requests,
                "available": len(available),
                "listings_with_photos": len({i["listing_id"] for i in available}),
                "photos": results,
            }
            if batch is not None:
                summary.update(
                    batch_size=len(batch),
                    max_photos_per_listing=3,
                    listings_without_urls=sorted(
                        set(batch) - {r["listing_id"] for r in rows}
                    ),
                )
            if invest:
                from .pilot import report as coverage
                from hashlib import sha256

                coverage(root, store, batch, [], len(batch), label_name="Invest")
                summary["shortfall"] = 3 * len(batch) - len(available)
                for row, entry in zip(processed, results):
                    if entry["result"] in ("cached", "saved"):
                        path = store.db.execute(
                            "select optimized_path from images where listing_key=? and kind='photo' and position=?",
                            (row["listing_key"], row["position"]),
                        ).fetchone()[0]
                        entry["optimized_sha256"] = sha256(
                            (root / path).read_bytes()
                        ).hexdigest()
            report.write_text(json.dumps(summary, indent=2))
            print(f"{len(available)}/{len(rows)} processed and available. See {report}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path("data"))
    p.add_argument(
        "--marina",
        action="store_true",
        help="Latest Marina batch, up to three photos per listing",
    )
    p.add_argument("--invest", action="store_true")
    p.add_argument("--interval", type=int, default=10)
    a = p.parse_args()
    try:
        run(a.root, a.interval, marina=a.marina, invest=a.invest)
    except (OSError, ValueError, sqlite3.Error, HTTPException) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
