"""Read-only local snapshot -> private Supabase buyer dataset."""

import argparse
import hashlib
import io
import json
import re
import sqlite3
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from PIL import Image

from .marina_gallery import inspect_sources, synthetic_gallery
from .sync_env import resolve_env

ROOT = Path.home() / "Library/Application Support/PF Buyer Experience/Dubai/data"
TABLE = "/rest/v1/listings"
OBJECT = "/storage/v1/object/"
BUCKET = "buyer-photos/"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Cloud:
    def __init__(self, env, reader=False):
        self.url = env["SUPABASE_URL"].rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9]+\.supabase\.co", self.url):
            raise ValueError("Check SUPABASE_URL")
        key = env["SUPABASE_PUBLISHABLE_KEY" if reader else "SUPABASE_SECRET_KEY"]
        if not key.startswith("sb_publishable_" if reader else "sb_secret_"):
            raise ValueError("Check API key type")
        self.headers = {"apikey": key}
        if reader:
            self.login = {
                "email": env["SYNC_READER_EMAIL"],
                "password": env["SYNC_READER_PASSWORD"],
            }
            self.refresh()

    def refresh(self):
        token = self.call("/auth/v1/token?grant_type=password", self.login)
        self.user = token["user"]
        self.headers["Authorization"] = "Bearer " + token["access_token"]
        self.expiry = time.time() + token["expires_in"] - 60

    def ensure_reader(self, admin):
        user = self.user
        if user.get("app_metadata", {}).get("buyer") is True:
            return "buyer already enabled"
        if "buyer" in user.get("app_metadata", {}):
            raise ValueError("Reader buyer access explicitly disabled")
        if (
            user.get("email", "").casefold() != self.login["email"].casefold()
            or not user.get("email_confirmed_at")
            or not re.fullmatch(r"[0-9a-f-]{36}", user["id"])
        ):
            raise ValueError(
                "Reader account is unconfirmed or email does not match SYNC_READER_EMAIL"
            )
        admin.call(
            "/auth/v1/admin/users/" + user["id"],
            {"app_metadata": {"buyer": True}},
            method="PUT",
        )
        self.refresh()
        if self.user.get("app_metadata", {}).get("buyer") is not True:
            raise ValueError("Reader still lacks buyer app_metadata after sign-in")
        return "enabled missing buyer claim on confirmed sync reader"

    def call(self, path, body=None, binary=False, method=None):
        if not path.startswith("/auth/") and time.time() >= getattr(
            self, "expiry", float("inf")
        ):
            self.refresh()
        headers = self.headers.copy()
        if isinstance(body, bytes):
            headers["Content-Type"] = "image/webp"
        elif body is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(body, allow_nan=False).encode()
        try:
            response = urlopen(
                Request(self.url + path, body, headers, method=method), timeout=60
            )
        except HTTPError as exc:
            try:
                error = json.loads(exc.read(8192))
                if isinstance(error, dict):
                    details = " ".join(
                        str(error[k])
                        for k in ("code", "error_code", "message", "msg", "hint")
                        if error.get(k)
                    )
                    exc.reason = f"{path.split('?')[0]} {details or exc.reason}"[:500]
            except ValueError:
                pass
            raise
        with response:
            data = response.read()
            return data if binary else json.loads(data or b"null")

    def upload(self, path, data):
        try:
            self.call(OBJECT + BUCKET + path, data)
            return "uploaded"
        except HTTPError as exc:
            if exc.code not in (400, 409):
                raise
            if (
                self.call(OBJECT + "authenticated/" + BUCKET + path, binary=True)
                != data
            ):
                raise ValueError("Existing object mismatch") from exc
            return "reused"

    def verify(self, key, gallery):
        encoded = quote(key, safe="")
        rows = self.call(
            TABLE + "?select=id,listing_id,title,price_aed,community&id=eq." + encoded
        )
        if not rows:
            raise ValueError(
                f"Reader cannot see listing {key} through listings SELECT policy"
            )
        if len(rows) != 1 or rows[0]["id"] != key:
            raise ValueError("Reader returned unexpected listing ID")
        images = self.call(
            "/rest/v1/listing_images?select=object_path,optimized_sha256&listing_key=eq."
            + encoded
        )
        if sorted(images, key=lambda x: x["object_path"]) != gallery:
            raise ValueError(
                f"Reader gallery mismatch for {key}: expected {len(gallery)}, received {len(images)}"
            )
        for image in gallery:
            data = self.call(
                OBJECT + "authenticated/" + BUCKET + image["object_path"], binary=True
            )
            if digest(data) != image["optimized_sha256"]:
                raise ValueError("Reader checksum mismatch")


def license_present(value):
    return bool(
        value
        and value.strip()
        and value.strip().lower()
        not in {
            "unknown",
            "restricted",
            "none",
            "private",
            "private only",
            "denied",
            "revoked",
        }
    )


def marina_listing(row):
    # The private collector records live_authorized without an export license.
    return (
        row["source"] == "propertyfinder.ae"
        and row["data_origin"] == "live_authorized"
        and row["data_license"] is None
    ) or license_present(row["data_license"])


def candidate(row, photos_only):
    if photos_only:
        return row["kind"] == "photo" and not row["placeholder"]
    return row["kind"] in ("photo", "illustration")


def prepare(
    root,
    item,
    images,
    approvals,
    report,
    *,
    photos_only=False,
    allow_synthetic=True,
    private_permission=None,
):
    item["record"] = json.loads(item["record"])
    item["image_inventory"] = images
    key = item["id"]
    missing = [k for k, v in item.items() if v is None or v == ""]
    if isinstance(item["record"], dict):
        missing += [
            "record." + k for k, v in item["record"].items() if v in (None, "", [])
        ]
    report["missing_fields"][key] = missing
    gallery, files = [], {}
    for row in images:
        if not candidate(row, photos_only):
            if approvals is None:
                report["counts"]["non_photo_or_placeholder"] += 1
            continue
        name = row["optimized_path"]
        ref = [key, row["kind"], row["position"]]
        path = (root / (name or "")).resolve()
        if not name or not path.is_file():
            report["missing_files"].append(ref)
            continue
        if (
            not path.is_relative_to(root.resolve() / "images/optimized")
            or path.suffix != ".webp"
        ):
            raise ValueError("Unsafe optimized path")
        data = path.read_bytes()
        sha = digest(data)
        if approvals is None:
            reasons = []
            status = row["usage_status"]
            approval = row.get("raw_image_rights") or row["redistribution_license"]
            if private_permission and status in ("unknown", "authorized", "licensed"):
                # A private upload mandate does not change the source license.
                if not approval or approval.strip().lower() in ("", "unknown", "none"):
                    approval = private_permission
            elif status not in ("authorized", "licensed") and not row.get(
                "raw_image_rights"
            ):
                reasons.append(f"usage_status={status or 'missing'}")
            if not license_present(approval):
                reasons.append("redistribution_license missing or restricted")
            if reasons:
                report["photo_exclusions"].append(
                    {
                        "listing_key": key,
                        "position": row["position"],
                        "reasons": reasons,
                        "category": "restricted"
                        if (
                            status
                            not in (None, "", "unknown", "authorized", "licensed")
                            or (
                                approval
                                and approval.strip().lower()
                                not in ("", "unknown", "none")
                                and not license_present(approval)
                            )
                        )
                        else "unconfirmed",
                    }
                )
                report["excluded"].append([*ref, sha])
                continue
        else:
            approval = approvals.get(sha)
            if (
                row["usage_status"]
                not in ("unknown", "authorized", "licensed", "synthetic")
                or not isinstance(approval, str)
                or not approval.strip()
            ):
                report["excluded"].append([*ref, sha])
                continue
        row["cloud_permission"] = approval
        obj = f"{key.encode().hex()}/{sha}.webp"
        if obj in files:
            report["counts"]["duplicates"] += 1
            continue
        with Image.open(io.BytesIO(data), formats=["WEBP"]) as pic:
            pic.load()
            width, height = pic.size
        files[obj] = data
        photo = {
            k: row[k]
            for k in (
                "listing_key",
                "kind",
                "position",
                "is_cover",
                "attribution",
                "license",
                "placeholder",
            )
        }
        photo.update(width=width, height=height, optimized_sha256=sha, object_path=obj)
        gallery.append(photo)
    if not any(i["kind"] == "photo" and not i["placeholder"] for i in gallery):
        report["without_real_photos"].append(key)
    if allow_synthetic and approvals is None and not gallery:
        gallery, files = synthetic_gallery(key)
        report["synthetic_listings"].append(key)
    item["fingerprint"] = digest(json.dumps([item, gallery], sort_keys=True).encode())
    return gallery, files


def sync_one(admin, reader, item, gallery, files, counts, *, insert_only=False):
    query = "?select=fingerprint,listing_images(object_path)&id=eq." + quote(
        item["id"], safe=""
    )
    old = admin.call(TABLE + query)
    if old and insert_only:
        raise ValueError("Listing already exists")
    previous = {i["object_path"] for i in old[0]["listing_images"]} if old else set()
    unchanged = (
        old and old[0]["fingerprint"] == item["fingerprint"] and previous == set(files)
    )
    for path, data in files.items():
        counts["reused" if path in previous else admin.upload(path, data)] += 1
    if unchanged:
        counts["skipped"] += 1
    else:
        admin.call("/rest/v1/rpc/publish_listing", {"item": item, "gallery": gallery})
        counts["updated" if old else "inserted"] += 1
    expected = sorted(
        [{"object_path": p, "optimized_sha256": digest(d)} for p, d in files.items()],
        key=lambda i: i["object_path"],
    )
    try:
        reader.verify(item["id"], expected)
    except HTTPError as exc:
        if exc.code not in (400, 404) or not previous:
            raise
        for path in previous.intersection(files):
            counts[admin.upload(path, files[path])] += 1
        reader.verify(item["id"], expected)
    counts["verified_listings"] += 1
    counts["verified_images"] += len(expected)
    photos = sum(i["kind"] == "photo" and not i["placeholder"] for i in gallery)
    counts["verified_synthetic"] += sum(
        i["object_path"].split("/")[1] == "synthetic" for i in gallery
    )
    counts["verified_photos"] += photos
    counts["listings_with_verified_photos"] += int(photos > 0)
    return expected


def read_json(path):
    return json.loads(path.read_text()) if path.exists() else {}


def run(args, report):
    if not args.inventory:
        env = resolve_env(args.root.resolve(), args.marina, report)
    if args.verify:
        reader = Cloud(env, reader=True)
        manifest = read_json(args.verify)
        if manifest.get("project") != reader.url or not manifest.get("verified"):
            raise ValueError("Missing or wrong project report")
        if (
            not any(manifest["verified"].values())
            or manifest.get("photo_coverage_percent") == 0
        ):
            raise ValueError("Report contains no verified property photos")
        for key, images in manifest["verified"].items():
            reader.verify(key, images)
        print(
            "Reader verified",
            len(manifest["verified"]),
            "listings and associated files",
        )
        return True

    root = args.root.resolve()
    approvals = None if args.marina else read_json(root / "sync-approvals.json")
    if (
        not args.marina
        and not args.inventory
        and not (root / "sync-approvals.json").is_file()
    ):
        raise ValueError("Run --inventory and create sync-approvals.json first")
    db = sqlite3.connect(
        (root / "processed/listings.db").as_uri() + "?mode=ro", uri=True
    )
    db.row_factory = sqlite3.Row
    db.execute("begin")
    rows = db.execute("select * from listings order by id").fetchall()
    images = {}
    for row in db.execute(
        "select * from images order by is_cover desc, kind, position"
    ):
        images.setdefault(row["listing_key"], []).append(dict(row))
    db.close()
    if args.marina:
        inspect_sources(root, rows, images, report)
    available = sum(
        bool(i["optimized_path"] and (root / i["optimized_path"]).is_file())
        for group in images.values()
        for i in group
        if candidate(i, args.photos_only)
    )
    print(len(rows), "listings,", available, "local optimized image references")
    report.update(local_listings=len(rows), local_image_references=available)
    if not args.inventory:
        admin = Cloud(env)
        reader = Cloud(env, reader=True)
        report["project"] = reader.url
        if args.marina:
            report["reader_access"] = reader.ensure_reader(admin)
            print(report["reader_access"])
        existing = admin.call(TABLE + "?select=id&limit=1")
        if existing:
            known = quote(existing[0]["id"], safe="")
            if not reader.call(TABLE + "?select=id&id=eq." + known):
                raise ValueError(
                    "Reader SELECT hid existing listing "
                    + known
                    + " despite authenticated sign-in. Check listings buyer RLS policy."
                )
        else:
            reader.call(TABLE + "?select=id&limit=1")
        bucket = admin.call("/storage/v1/bucket/buyer-photos")
        if bucket.get("public") is not False:
            raise ValueError("Expected a private buyer-photos bucket")
        pilot = root / "sync-report-pilot.json"
        if args.full and not args.marina:
            prior = read_json(pilot)
            if not prior.get("passed") or prior.get("project") != admin.url:
                raise ValueError("Run a successful five-listing pilot first")
        elif not args.full:
            if args.ids:
                rows = [r for r in rows if r["id"] in args.ids]
            else:
                rows = rows[:5]
            if len(rows) != 5:
                raise ValueError("Pilot requires five distinct local listings")
    report["selected"] = len(rows)
    counts = report["counts"]
    pilot_size = min(5, len(rows)) if args.marina and args.full else 0
    if pilot_size:
        report["pilot"] = {"size": pilot_size, "passed": False}
        print(f"Verifying first {pilot_size} listings and private images")
    for index, row in enumerate(rows, 1):
        if pilot_size and index == pilot_size + 1:
            if not report["pilot"]["passed"]:
                report["errors"]["run"] = "Pilot failed. Remaining listings untouched."
                break
            print("Pilot verified. Continuing remaining listings.")
        key = row["id"]
        print(f"[{index}/{len(rows)}] {key}", flush=True)
        if args.marina and not marina_listing(row):
            report["skipped_listings"].append(key)
            continue
        try:
            item = dict(row)
            gallery, files = prepare(
                root,
                item,
                images.get(key, []),
                approvals,
                report,
                photos_only=args.photos_only,
            )
            if args.inventory and files and key not in report["synthetic_listings"]:
                report["eligible_listings"].append(key)
            counts["eligible"] += (
                len(files) if key not in report["synthetic_listings"] else 0
            )
            if not args.inventory:
                report["verified"][key] = sync_one(
                    admin, reader, item, gallery, files, counts
                )
        except (OSError, ValueError, KeyError) as exc:
            report["errors"][key] = str(exc)
            print("Failed", exc)
        if index == pilot_size:
            report["pilot"]["passed"] = len(report["verified"]) == pilot_size and all(
                report["verified"].values()
            )
    report["passed"] = (
        not args.inventory
        and not report["errors"]
        and len(report["verified"]) + len(report["skipped_listings"]) == len(rows)
        and (
            bool(rows)
            and all(report["verified"].values())
            and not report["skipped_listings"]
            if args.marina
            else counts["verified_photos"] > 0
        )
        and (args.full or all(report["verified"].values()))
    )
    return report["passed"] or (args.inventory and not report["errors"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--photos-only",
        action="store_true",
        help="Exclude illustrations and placeholders",
    )
    parser.add_argument(
        "--reveal", action="store_true", help="Reveal the written report in Finder"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true")
    mode.add_argument("--verify", type=Path)
    mode.add_argument("--ids", nargs=5)
    mode.add_argument("--inventory", action="store_true")
    parser.add_argument(
        "--marina",
        action="store_true",
        help="Use stored Marina rights and default to full sync",
    )
    args = parser.parse_args()
    if args.marina:
        args.photos_only = True
        args.full = not (args.inventory or args.ids or args.verify)
    report = {
        "counts": Counter(),
        "errors": {},
        "missing_fields": {},
        "missing_files": [],
        "without_real_photos": [],
        "excluded": [],
        "photo_exclusions": [],
        "eligible_listings": [],
        "skipped_listings": [],
        "verified": {},
        "synthetic_listings": [],
        "passed": False,
    }
    if args.marina and args.full:
        previous = args.root / "sync-report-full.json"
        if previous.exists():
            try:
                prior = read_json(previous)
                report["previous_error_counts"] = Counter(
                    prior.get("errors", {}).values()
                )
                if report["previous_error_counts"]:
                    print("Previous errors:", dict(report["previous_error_counts"]))
            except (ValueError, TypeError, AttributeError):
                report["previous_report_error"] = "Unreadable prior report"
    try:
        ok = run(args, report)
    except (OSError, ValueError, sqlite3.Error, KeyError) as exc:
        print("Sync failed:", exc, file=sys.stderr)
        report["errors"]["run"] = str(exc)
        ok = False
    if not args.verify and args.root.is_dir():
        name = "inventory" if args.inventory else "full" if args.full else "pilot"
        path = args.root / f"sync-report-{name}.json"
        counts = report["counts"]
        if not args.inventory:
            total = report.get("selected", report.get("local_listings", 0))
            covered = (
                sum(bool(images) for images in report["verified"].values())
                if args.marina
                else counts["listings_with_verified_photos"]
            )
            report["listings_with_verified_galleries"] = covered
            report["actual_photo_coverage_percent"] = (
                round(100 * counts["listings_with_verified_photos"] / total, 2)
                if total
                else 0
            )
            percent = round(100 * covered / total, 2) if total else 0
            report["photo_coverage_percent"] = percent
            print(
                f"Verified photo coverage: {covered}/{total} selected listings ({percent}%, including synthetic galleries)"
            )
            if not covered and not report["errors"]:
                report["validation_error"] = (
                    "Zero property photos verified. Check exclusions, missing files and errors. "
                    "Prototype fallback: /photo-unavailable.svg"
                )
                print(report["validation_error"])
        if args.marina:
            reasons = Counter(
                reason
                for entry in report["photo_exclusions"]
                for reason in entry["reasons"]
            )
            report["photo_exclusion_counts"] = reasons
            for reason, count in reasons.items():
                print(f"Excluded photos: {reason} ({count})")
            report["summary"] = {
                "Listings inserted": counts["inserted"],
                "Updated": counts["updated"],
                "Unchanged": counts["skipped"],
                "Skipped by rights": len(report["skipped_listings"]),
                "Run errors": int("run" in report["errors"]),
                "Failed records": len(report["errors"])
                - int("run" in report["errors"]),
                "Photos uploaded": counts["uploaded"],
                "Reused": counts["reused"],
                "Duplicates": counts["duplicates"],
                "Originals without hosting evidence": sum(
                    e["category"] == "unconfirmed" for e in report["photo_exclusions"]
                ),
                "Originals with restrictions": sum(
                    e["category"] == "restricted" for e in report["photo_exclusions"]
                ),
                "Synthetic galleries verified": sum(
                    k in report["verified"] for k in report["synthetic_listings"]
                ),
                "Missing": len(report["missing_files"]),
                "Non-photo or placeholder": counts["non_photo_or_placeholder"],
                "Verified listings": counts["verified_listings"],
                "Listings with verified images": report.get(
                    "listings_with_verified_galleries", 0
                ),
                "Verified images": counts["verified_images"],
                "Verified source photos": counts["verified_photos"],
                "Verified synthetic": counts["verified_synthetic"],
            }
            print(
                " | ".join(
                    f"{key}: {value}" for key, value in report["summary"].items()
                )
            )
        report["error_counts"] = Counter(report["errors"].values())
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(report, indent=2))
        if args.marina and args.full and path.exists():
            path.replace(path.with_suffix(".previous.json"))
        tmp.replace(path)
        print("Errors:", len(report["errors"]), "Report:", path)
        if args.reveal:
            try:
                subprocess.run(["open", "-R", str(path)], check=True)
            except (OSError, subprocess.CalledProcessError) as exc:
                print("Could not reveal report in Finder:", exc, file=sys.stderr)
        if not args.inventory:
            print("Synchronization passed" if ok else "Synchronization incomplete")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
