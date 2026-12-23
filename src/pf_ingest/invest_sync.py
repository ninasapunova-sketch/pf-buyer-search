"""Append the latest Invest batch to the existing private buyer inventory."""

import argparse
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

from . import invest, sync
from .photos import PHOTO

PROJECT_FILE = Path(__file__).resolve().parents[2] / ".invest-project"


def snapshot(admin):
    result = {}
    while True:
        rows = admin.call(
            sync.TABLE
            + "?select=id,source,listing_id,fingerprint,listing_images(object_path,optimized_sha256)&order=id&limit=100&offset="
            + str(len(result))
        )
        if not rows:
            return result
        for row in rows:
            if row["id"] in result:
                raise ValueError("Inventory changed during pagination")
            row["listing_images"].sort(key=lambda x: x["object_path"])
            result[row["id"]] = row


def local(root):
    with closing(
        sqlite3.connect(
            (root / "processed/listings.db").resolve().as_uri() + "?mode=ro", uri=True
        )
    ) as db:
        db.row_factory = sqlite3.Row
        rows, images = [], {}
        for key in invest.batch(root, db):
            item = dict(
                db.execute(
                    "select * from listings where listing_id=? and source='propertyfinder.ae'",
                    (key,),
                ).fetchone()
            )
            if not sync.marina_listing(item):
                raise ValueError("Restricted listing")
            rows.append(item)
            images[item["id"]] = [
                dict(i)
                for i in db.execute(
                    """select * from images where listing_key=? and kind='photo' and placeholder=0
                and source='propertyfinder.ae' and optimized_path is not null
                order by is_cover desc,position""",
                    (item["id"],),
                )
                if PHOTO.fullmatch(i["original_url"] or "")
            ][:3]
        return rows, images


def publish(root, admin, reader, report, rows, images):
    if admin.call("/storage/v1/bucket/buyer-photos").get("public") is not False:
        raise ValueError("Expected private buyer-photos")
    if reader.user.get("app_metadata", {}).get("buyer") is not True:
        raise ValueError("Existing buyer reader required")
    before = snapshot(admin)
    report.setdefault("before", len(before))
    known = {(r["source"], r["listing_id"]) for r in before.values()}
    counts = report["counts"]
    try:
        for i, item in enumerate(rows, 1):
            key = item["id"]
            if key in before or (item["source"], item["listing_id"]) in known:
                report["existing"].append(item["listing_id"])
                continue
            print(f"Sync {i}/{len(rows)} listing {item['listing_id']}", flush=True)
            gallery, files = sync.prepare(
                root,
                item,
                images[key],
                None,
                report,
                photos_only=True,
                allow_synthetic=False,
                private_permission="User-authorized private Invest prototype storage",
            )
            sync.sync_one(admin, reader, item, gallery, files, counts, insert_only=True)
            report["verified"][item["listing_id"]] = len(gallery)
    finally:
        after = snapshot(admin)
        report["after"] = len(after)
        report["existing_intact"] = all(after.get(k) == v for k, v in before.items())
        if not report["existing_intact"]:
            raise ValueError("Existing inventory changed during sync")


def new_report():
    return {
        "counts": Counter(),
        "verified": {},
        "existing": [],
        "missing_fields": {},
        "missing_files": [],
        "photo_exclusions": [],
        "excluded": [],
        "without_real_photos": [],
    }


def connect(root, report):
    env = sync.resolve_env(root, True, report)
    if not PROJECT_FILE.is_file() or env["SUPABASE_URL"].rstrip("/") != PROJECT_FILE.read_text().strip().rstrip("/"):
        raise ValueError("Confirm the authorised buyer project URL in .invest-project")
    admin, reader = sync.Cloud(env), sync.Cloud(env, reader=True)
    if (
        admin.call("/storage/v1/bucket/buyer-photos").get("public") is not False
        or reader.user.get("app_metadata", {}).get("buyer") is not True
    ):
        raise ValueError("Private buyer bucket and buyer reader required")
    return admin, reader


def run(root, *, clients=None, report=None, keys=None):
    if report is None:
        report = new_report()
    try:
        rows, images = local(root)
        if keys is not None:
            rows = [r for r in rows if r["listing_id"] in keys]
            images = {r["id"]: images[r["id"]] for r in rows}
        sync.inspect_sources(root, rows, images, report)
        admin, reader = clients or connect(root, report)
        publish(root, admin, reader, report, rows, images)
        return report
    except Exception as exc:
        report["failure"] = str(exc)
        raise
    finally:
        report["photo_shortfall"] = 540 - report["counts"]["verified_photos"]
        (root / "invest-sync-report.json").write_text(json.dumps(report, indent=2))
        print(
            dict(report["counts"]),
            "Existing skipped:",
            len(report["existing"]),
            "Excluded photos:",
            len(report["excluded"]),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, required=True)
    try:
        run(p.parse_args().root)
    except (TypeError, ValueError, KeyError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))
