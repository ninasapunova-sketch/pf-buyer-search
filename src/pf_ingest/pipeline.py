import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .collection import capture
from .export import export
from .live import Pace
from .media import Library
from .normalize import normalize, number
from .storage import Store


def ingest(root: Path, store, host=None, interval=10) -> dict:
    library = Library(root, host, Pace(interval))
    result = {"upserts": 0, "rejected": 0}
    with (root / "raw/listings.jsonl").open("rb") as f:
        start = store.offset()
        if start > f.seek(0, 2):
            raise ValueError("raw log was truncated")
        f.seek(start)
        while line := f.readline():
            if not line.endswith(b"\n"):
                raise ValueError("incomplete raw log")
            event = json.loads(line)
            r = event["attributes"]
            try:
                d = normalize(r, event["data_origin"], event["collected_at"])
                identity = [
                    d["source"],
                    "id" if d["listing_id"] else "url",
                    d["listing_id"] or d["source_url"],
                ]
                d.update(
                    id=hashlib.sha256(json.dumps(identity).encode()).hexdigest(),
                    schema_version="0.3",
                    data_license=event["rights"],
                )
                if isinstance(r.get("description"), str):
                    d["description"] = r["description"]
                    d["field_provenance"]["source_fields"].append("description")
                for key, bound in (("latitude", 90), ("longitude", 180)):
                    if r.get(key) not in (None, ""):
                        value = number(r[key], key)
                        if not -bound <= value <= bound:
                            raise ValueError(key)
                        d[key] = value
                        d["field_provenance"]["source_fields"].append(key)
                images = library.gallery(d, event)
            except ValueError:
                result["rejected"] += 1
                store.reject(f.tell(), r)
                continue
            store.save(f.tell(), d, images)
            result["upserts"] += 1
    return result


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    c, n, e = [commands.add_parser(k) for k in ("collect", "normalize", "export")]
    for sub in (c, n, e):
        sub.add_argument("--root", type=Path, default=Path("data"))
    c.add_argument("--mode", choices=["fixture", "import", "live"], default="fixture")
    c.add_argument("--input", type=Path)
    c.add_argument("--limit", type=int, default=50)
    c.add_argument("--authorized-url")
    c.add_argument("--bearer-env")
    c.add_argument("--allow-field", action="append", default=[])
    c.add_argument("--data-license")
    c.add_argument("--image-license")
    for sub in (c, n):
        sub.add_argument("--interval", type=int, default=10)
    n.add_argument("--authorized-image-host")
    e.add_argument("--location")
    e.add_argument("--property-type")
    e.add_argument("--status", choices=["ready", "off_plan", "unknown"])
    for key in ("min-price", "max-price", "bedrooms", "limit"):
        e.add_argument("--" + key, type=int)
    a = parser.parse_args(argv)
    try:
        if a.action == "collect":
            result = capture(a)
        else:
            if a.action == "export" and not (a.root / "processed/listings.db").exists():
                raise ValueError("normalize first")
            with closing(Store(a.root)) as store:
                if a.action == "normalize":
                    result = ingest(a.root, store, a.authorized_image_host, a.interval)
                else:
                    result = export(
                        a.root,
                        store,
                        **{
                            k: v
                            for k, v in vars(a).items()
                            if k not in ("root", "action")
                        },
                    )
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
