import argparse
import csv
import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from .assets import FIX, Downloader, assets
from .collection import read
from .live import Pace, collect
from .normalize import FIELDS, normalize


def run(
    out: Path,
    path: Path | None = None,
    limit: int = 50,
    host: str | None = None,
    *,
    live: str | None = None,
    interval: int = 10,
    token: str | None = None,
) -> dict:
    if not 1 <= limit <= 50:
        raise ValueError("limit")
    if out.exists() and any(out.iterdir()):
        raise ValueError("choose an empty output directory")
    pace = Pace(interval)
    rows = (
        collect(live, limit, pace, token)
        if live
        else read(path or FIX / "listings.json", limit)
    )
    origin = (
        "live_authorized" if live else "imported_authorized" if path else "synthetic"
    )
    (out / "assets").mkdir(parents=True)
    client = Downloader(host, pace if live else None)
    now = datetime.now(UTC).isoformat() if path or live else "2026-01-01T00:00:00Z"
    seen = set()
    good = []
    manifest = []
    errors = []
    dup = 0
    for i, row in enumerate(rows, 1):
        try:
            d = normalize(row, origin, now)
            key = (
                (d["source"], "id", d["listing_id"])
                if d["listing_id"]
                else (d["source"], "url", d["source_url"])
            )
            if key in seen:
                dup += 1
                continue
            manifest.extend(assets(d, row, out, client))
            seen.add(key)
            good.append(d)
        except ValueError as e:
            reason = str(e)
            errors.append(
                dict(
                    row=i,
                    reason=reason
                    if reason
                    in FIELDS + ["category", "scope", "identity", "array", "url", "row"]
                    else "invalid format",
                )
            )
    with (out / "listings.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for d in good:
            writer.writerow(
                {
                    k: json.dumps(v, ensure_ascii=False)
                    if isinstance(v, (list, dict))
                    else v
                    for k, v in d.items()
                }
            )

    def write(name: str, data: object) -> None:
        (out / name).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )

    (out / "listings.jsonl").write_text(
        "".join(json.dumps(d, ensure_ascii=False) + "\n" for d in good), encoding="utf8"
    )
    write("manifest.json", manifest)
    n = len(good)
    placeholders = sum(d["image_is_placeholder"] for d in good)
    report = dict(
        input=len(rows),
        output=n,
        rejected=len(errors),
        errors=errors,
        duplicates=dup,
        missing={k: sum(d[k] in (None, []) for d in good) for k in FIELDS},
        origins=Counter(d["data_origin"] for d in good),
        statuses=Counter(d["completion_status"] for d in good),
        validation={
            k: dict(
                invalid=sum(e["reason"] == k for e in errors),
                valid=sum(d[k] is not None for d in good),
            )
            for k in ["price_aed", "area_sqft"]
        },
        image_coverage=(n - placeholders) / n if n else None,
        placeholder_share=placeholders / n if n else None,
    )
    if live:
        report.update(requests=pace.requests, interval_seconds=interval)
    write("quality.json", report)
    return report


def main() -> None:
    import sys

    if sys.argv[1:2] and sys.argv[1] in ("collect", "normalize", "export"):
        from .pipeline import main as pipeline

        return pipeline(sys.argv[1:])
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["fixture", "import", "live"], default="fixture")
    p.add_argument("--input", type=Path)
    p.add_argument("--out", type=Path, default=Path("data"))
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--authorized-image-host")
    p.add_argument(
        "--public", action="store_true", help="allow synthetic fixtures only"
    )
    p.add_argument("--authorized-url")
    p.add_argument("--interval", type=int, default=10)
    p.add_argument(
        "--bearer-env", help="name of environment variable containing feed token"
    )
    a = p.parse_args()
    if (a.mode == "live") != bool(a.authorized_url) or (
        a.bearer_env and a.mode != "live"
    ):
        p.error("live mode requires --authorized-url")
    token = os.getenv(a.bearer_env) if a.bearer_env else None
    if a.bearer_env and not token:
        p.error("missing bearer token")
    if a.public and a.mode != "fixture":
        p.error("public exports require synthetic fixtures")
    if (a.mode == "import") != bool(a.input) or (
        a.authorized_image_host and a.mode == "fixture"
    ):
        p.error("import requires --input and fixture mode takes no source options")
    try:
        print(
            json.dumps(
                run(
                    a.out,
                    a.input,
                    a.limit,
                    a.authorized_image_host,
                    live=a.authorized_url,
                    interval=a.interval,
                    token=token,
                ),
                indent=2,
            )
        )
    except (ValueError, OSError, csv.Error) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
