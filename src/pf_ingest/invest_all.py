"""Run the private Invest workflow with one shared request clock."""

import argparse
import json
import sqlite3
from pathlib import Path

from . import invest, invest_sync, photos
from .live import Pace


def run(root):
    root.mkdir(parents=True, exist_ok=True)
    result = {"status": "interrupted", "stage": "preflight"}
    report = invest_sync.new_report()
    result["sync"] = report
    path = root / "invest-all-report.json"

    def save():
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=2))
        tmp.replace(path)

    try:
        print("Checking Supabase access")
        admin, reader = invest_sync.connect(root, report)
        baseline = invest_sync.snapshot(admin)
        result["stage"] = "collection"
        manifest = root / "invest-report.json"
        pace = Pace(10)
        if not manifest.exists():
            cache = root / "invest-progress"
            cache.mkdir(exist_ok=True)
            invest.run(root, checkpoint=cache, pace=pace)
            for page in cache.glob("*.json"):
                page.unlink()
        data = json.loads(manifest.read_text())
        result.update(collection=data, stage="photos")
        save()
        if not data["saved"]:
            result["status"] = "empty"
            return result
        rows, _ = invest_sync.local(root)
        print(f"Using {len(rows)} Invest listings from {data['completed_at']}")
        print("Uploading eligible photos to private Invest storage automatically.")

        def upload(keys):
            result["stage"] = "sync"
            invest_sync.run(root, clients=(admin, reader), report=report, keys=keys)
            result["stage"] = "photos"
            save()

        photos.run(root, invest=True, on_batch=upload, pace=pace)
        result["stage"] = "verification"
        after = invest_sync.snapshot(admin)
        result["existing_intact"] = all(after.get(k) == v for k, v in baseline.items())
        if not result["existing_intact"]:
            raise ValueError("Existing inventory changed during the run")
        existing = set(report["existing"])
        rechecked = {}
        for row in rows:
            if row["listing_id"] in existing:
                remote = after.get(row["id"])
                if (
                    not remote
                    or remote["listing_id"] != row["listing_id"]
                    or remote["source"] != row["source"]
                ):
                    raise ValueError("Existing inventory ID conflict")
                reader.verify(row["id"], remote["listing_images"])
                rechecked[row["listing_id"]] = len(remote["listing_images"])
        result["existing_verified"] = rechecked
        result["verified_listings"] = len(rechecked) + len(report["verified"])
        result["verified_images"] = sum(rechecked.values()) + sum(
            report["verified"].values()
        )
        result["listing_shortfall"] = 180 - result["verified_listings"]
        result["gallery_shortfall"] = 540 - result["verified_images"]
        result["status"] = "completed"
        print(
            f"Verified {result['verified_listings']}/180 listings and {result['verified_images']}/540 gallery images including existing records."
        )
        return result
    except Exception as exc:
        result.update(status="failed", error=str(exc))
        raise
    finally:
        photo_path = root / "invest-photo-report.json"
        if (
            result["stage"] in ("photos", "sync", "verification")
            and photo_path.exists()
        ):
            photo = json.loads(photo_path.read_text())
            result["photos"] = {k: v for k, v in photo.items() if k != "photos"}
        save()
        print(f"Invest {result['status']}. See {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    try:
        run(parser.parse_args().root)
    except (TypeError, ValueError, KeyError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
