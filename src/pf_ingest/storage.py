"""SQLite-specific persistence and search queries."""

import json
import sqlite3
from pathlib import Path


class Store:
    def __init__(self, root: Path):
        path = root / "processed/listings.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript(Path(__file__).with_name("schema.sql").read_text())

    def close(self) -> None:
        self.db.close()

    def offset(self) -> int:
        return self.db.execute(
            "SELECT coalesce(max(offset),0) FROM checkpoint"
        ).fetchone()[0]

    def save(self, offset: int, d: dict | None, images: list) -> None:
        with self.db:
            if d:
                if (
                    d["source"] == "propertyfinder.ae"
                    and d["data_origin"] == "live_authorized"
                ):
                    self.keep_private_photos(d, images)
                cols = "id source listing_id source_url data_origin emirate community subcommunity building_or_project property_type price_aed bedrooms bathrooms area_sqft completion_status title description".split()
                values = {k: d[k] for k in cols}
                values.update(
                    first_seen=d["collected_at"],
                    last_seen=d["collected_at"],
                    data_license=d["data_license"],
                    record=json.dumps(d, ensure_ascii=False),
                )
                updates = ",".join(
                    f"{k}=excluded.{k}" for k in values if k not in ("id", "first_seen")
                )
                self.db.execute(
                    f"INSERT INTO listings ({','.join(values)}) VALUES ({','.join(':' + k for k in values)}) ON CONFLICT(id) DO UPDATE SET {updates}",
                    values,
                )
                self.db.execute("DELETE FROM images WHERE listing_key=?", (d["id"],))
                for img in images:
                    self.db.execute(
                        f"INSERT INTO images ({','.join(img)}) VALUES ({','.join(':' + k for k in img)})",
                        img,
                    )
            self.db.execute("INSERT OR REPLACE INTO checkpoint VALUES(1,?)", (offset,))

    def keep_private_photos(self, d: dict, images: list) -> None:
        previous = {
            r["original_url"]: r
            for r in self.db.execute(
                "SELECT * FROM images WHERE listing_key=? AND kind='photo' AND usage_status IN ('unknown','authorized') AND optimized_path IS NOT NULL AND redistribution_license IS NULL",
                (d["id"],),
            )
        }
        paths = []
        for item in images:
            if item["kind"] != "photo" or item["original_url"] not in previous:
                continue
            photo = previous[item["original_url"]]
            for key in (
                "original_path",
                "optimized_path",
                "thumbnail_path",
                "sha256",
                "width",
                "height",
                "license",
                "usage_status",
            ):
                item[key] = photo[key]
            paths.append(photo["optimized_path"])
        if paths:
            d.update(
                local_image_paths=list(dict.fromkeys(paths)),
                image_is_placeholder=False,
                image_source=d["source"],
                image_usage_status="authorized"
                if all(
                    item["usage_status"] == "authorized"
                    for item in images
                    if item["kind"] == "photo"
                )
                else "unknown",
            )

    def reject(self, offset: int, row: dict) -> None:
        # A malformed replacement must not leave an earlier publication grant active.
        with self.db:
            if isinstance(row.get("source"), str):
                self.db.execute(
                    "UPDATE listings SET data_license=NULL WHERE source=? AND (listing_id=? OR (listing_id IS NULL AND source_url=?))",
                    (
                        row["source"],
                        str(row.get("listing_id")),
                        str(row.get("source_url")),
                    ),
                )
            self.db.execute("INSERT OR REPLACE INTO checkpoint VALUES(1,?)", (offset,))

    def eligible(
        self,
        *,
        location=None,
        property_type=None,
        min_price=None,
        max_price=None,
        bedrooms=None,
        status=None,
        limit=None,
    ):
        where = ["length(trim(data_license))>0"]
        params = []
        if location:
            fields = ["emirate", "community", "subcommunity", "building_or_project"]
            where.append(
                "(" + " OR ".join(f"{k}=? COLLATE NOCASE" for k in fields) + ")"
            )
            params.extend([location] * len(fields))
        for clause, value in [
            ("property_type=? COLLATE NOCASE", property_type),
            ("price_aed>=?", min_price),
            ("price_aed<=?", max_price),
            ("bedrooms=?", bedrooms),
            ("completion_status=?", status),
        ]:
            if value is not None:
                where.append(clause)
                params.append(value)
        if limit is not None and limit < 0:
            raise ValueError("negative limit")
        sql = (
            "SELECT * FROM listings WHERE "
            + " AND ".join(where)
            + " ORDER BY id LIMIT ?"
        )
        for row in self.db.execute(sql, [*params, -1 if limit is None else limit]):
            d = json.loads(row["record"])
            d.update(first_seen=row["first_seen"], last_seen=row["last_seen"])
            images = self.db.execute(
                "SELECT * FROM images WHERE listing_key=? AND length(trim(redistribution_license))>0 ORDER BY kind,position",
                (row["id"],),
            )
            yield d, [dict(i) for i in images]
