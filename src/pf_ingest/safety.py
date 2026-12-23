"""Preflight checks, private snapshots and structured pilot diagnostics."""

import json
import shutil
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from . import live


def prepare(root: Path, initialize: bool = False) -> None:
    path = root / "processed/listings.db"
    raw = root / "raw/listings.jsonl"
    print(f"Database: {path.resolve()}\nRaw log: {raw.resolve()}", flush=True)
    if not path.exists() and not initialize:
        raise ValueError("database missing; verify --root or explicitly use --init")
    if not path.exists() and not raw.exists():
        print("Initializing new catalog with 0 listings and 0 observations")
        return
    dest = root / "backups" / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    dest.mkdir(parents=True, mode=0o700)
    count = offset = 0
    if path.exists():
        with closing(
            sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            if (
                db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
                or db.execute("PRAGMA foreign_key_check").fetchone()
            ):
                raise ValueError("SQLite integrity check failed")
            with closing(sqlite3.connect(":memory:")) as expected:
                expected.executescript(
                    Path(__file__).with_name("schema.sql").read_text()
                )
                for table in ("listings", "images", "checkpoint"):
                    query = f"PRAGMA table_info({table})"
                    if (
                        db.execute(query).fetchall()
                        != expected.execute(query).fetchall()
                    ):
                        raise ValueError(f"incompatible SQLite schema: {table}")
            count = db.execute("SELECT count(*) FROM listings").fetchone()[0]
            offset = db.execute(
                "SELECT coalesce(max(offset),0) FROM checkpoint"
            ).fetchone()[0]
            with closing(sqlite3.connect(dest / "listings.db")) as backup:
                db.backup(backup)
    observations = 0
    if raw.exists():
        shutil.copy2(raw, dest / raw.name)
        with raw.open("rb") as f:
            for line in f:
                if not line.endswith(b"\n"):
                    raise ValueError("incomplete raw log")
                observations += 1
            if offset < 0 or offset > f.tell():
                raise ValueError("checkpoint outside raw log")
            if offset:
                f.seek(offset - 1)
                if f.read(1) != b"\n":
                    raise ValueError("checkpoint misaligned")
    if (count or offset) and not observations:
        raise ValueError(
            "existing catalog missing raw history; restore matching files before collecting"
        )
    print(
        f"Before run: {count} listings, {observations} raw observations. Backup: {dest}",
        flush=True,
    )


def request(
    root: Path, pace: live.Pace, stage: str, url: str, identity: str | None = None
) -> bytes:
    log = root / "logs/requests.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    target = urlsplit(url)._replace(query="", fragment="").geturl()
    entry = dict(stage=stage, url=target, listing_id=identity, status=None)
    pace.wait()
    entry["timestamp"] = datetime.now(UTC).isoformat()
    try:
        mime, body = live.fetch(url, None)
        entry["status"] = 200
        if mime != "text/html":
            raise ValueError("expected HTML")
        return body
    except (OSError, ValueError) as exc:
        entry["status"] = getattr(exc, "status", entry["status"])
        entry["error"] = type(exc).__name__
        if isinstance(exc, live.Gone):
            raise
        raise ValueError(f"{stage} {target}: {exc}") from exc
    finally:
        with log.open("a", encoding="utf8") as f:
            f.write(json.dumps(entry) + "\n")
        print(f"{stage} {target} HTTP {entry['status'] or 'unavailable'}", flush=True)
