import csv
import json
from pathlib import Path

import pytest
from PIL import Image

from pf_ingest.assets import FIX, Downloader
from pf_ingest.collection import append, read
from pf_ingest.export import COLUMNS, export
from pf_ingest.pipeline import ingest
from pf_ingest.storage import Store

rows = read(FIX / "listings.json", 50)


@pytest.fixture
def store(tmp_path):
    db = Store(tmp_path)
    yield db
    db.close()


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_incremental(tmp_path, store):
    append(tmp_path, rows, "synthetic")
    assert ingest(tmp_path, store) == {"upserts": 3, "rejected": 0}
    assert ingest(tmp_path, store)["upserts"] == 0
    first = store.db.execute("select * from listings where listing_id='1'").fetchone()
    append(
        tmp_path,
        [rows[0] | dict(price_aed=800000, bathrooms=0, verified=False)],
        "synthetic",
    )
    with pytest.raises(ValueError):
        export(tmp_path, store)
    assert ingest(tmp_path, store)["upserts"] == 1
    log = [
        json.loads(line)
        for line in (tmp_path / "raw/listings.jsonl").read_text().splitlines()
    ]
    assert len(log) == 4 and log[-1]["attributes"]["verified"] is False
    assert log[0]["attributes"]["bedrooms"] == "studio"
    assert store.db.execute("select count(*) from listings").fetchone()[0] == 3
    latest = store.db.execute(
        "select * from listings where id=?", (first["id"],)
    ).fetchone()
    assert latest["price_aed"] == 800000 and latest["bathrooms"] == 0
    assert (
        latest["first_seen"] == first["first_seen"]
        and latest["last_seen"] == log[-1]["collected_at"]
    )
    assert not store.db.execute("pragma foreign_key_check").fetchall()
    assert store.db.execute("select count(*) from images").fetchone()[0] == 4


def test_static(tmp_path, store):
    append(tmp_path, rows, "synthetic")
    ingest(tmp_path, store)
    out = tmp_path / "export"
    meta = export(tmp_path, store)
    before = snapshot(out)
    assert export(tmp_path, store) == meta and snapshot(out) == before
    data = json.loads((out / "listings.json").read_text())
    assert len(data) == meta["record_count"] == 3
    assert all(
        set(d) == set(COLUMNS) and d["schema_version"] == meta["schema_version"]
        for d in data
    )
    assert len(list(csv.DictReader((out / "listings.csv").open()))) == 3
    assert next(d for d in data if d["listing_id"] == "3")["area_sqft"] is None
    for d in data:
        assert d["cover_image_url"] == d["image_urls"][0]
        for img in d["images"]:
            assert img["placeholder"] and img["redistribution_license"] == "CC0-1.0"
            for key in ("path", "thumbnail"):
                assert not Path(img[key]).is_absolute()
                with Image.open(out / img[key]) as im:
                    assert im.format == "WEBP" and im.width * 2 == im.height * 3
                    if key == "thumbnail":
                        assert im.width <= 360
    assert (
        export(
            tmp_path,
            store,
            location="dubai",
            property_type="apartment",
            min_price=650000,
            max_price=650000,
            bedrooms=0,
            status="ready",
            limit=1,
        )["record_count"]
        == 1
    )
    assert export(tmp_path, store, limit=0)["record_count"] == 0
    assert not list((out / "images").iterdir())


def test_rights_and_cache(tmp_path, store, monkeypatch):
    calls = []

    def fake(self, url):
        calls.append(url)
        return (FIX / "night.png").read_bytes(), "image/png"

    monkeypatch.setattr(Downloader, "get", fake)
    url = "https://example.org/p.png"
    row = rows[0] | dict(
        source="licensed",
        listing_id="../unsafe",
        image_usage_status="authorized",
        image_urls=[url, url],
        license="private",
        agent_email="excluded",
        data_license="untrusted",
    )

    def update(**kw):
        append(tmp_path, [row], "imported_authorized", **kw)
        ingest(tmp_path, store, "example.org")
        return export(tmp_path, store)

    assert update()["record_count"] == 0
    assert "agent_email" not in (tmp_path / "raw/listings.jsonl").read_text()
    assert update(rights="data grant")["record_count"] == 1
    out = tmp_path / "export"
    assert (
        not list((out / "images").iterdir())
        and url not in (out / "listings.json").read_text()
    )
    update(rights="data grant", image_rights="media grant")
    assert calls == [url]
    img = store.db.execute("select * from images").fetchone()
    assert img["original_url"] == url and img["is_cover"] and not img["placeholder"]
    assert (tmp_path / img["original_path"]).read_bytes() == (
        FIX / "night.png"
    ).read_bytes()
    assert len(list((out / "images").iterdir())) == 2
    (tmp_path / img["thumbnail_path"]).unlink()
    export(tmp_path, store)
    assert not list((out / "images").iterdir())
    assert update()["record_count"] == 0


def test_rejected_replacement(tmp_path, store):
    append(tmp_path, rows[:1], "synthetic")
    ingest(tmp_path, store)
    append(tmp_path, [rows[0] | dict(price_aed=-1)], "synthetic")
    assert ingest(tmp_path, store)["rejected"] == 1
    assert export(tmp_path, store)["record_count"] == 0


def test_url_fallback(tmp_path, store):
    item = rows[0] | dict(listing_id=None, source_url="https://example.org/1/")
    append(
        tmp_path,
        [
            item,
            item | dict(source_url="https://example.org/1?utm_source=x"),
            item | dict(source="second"),
        ],
        "synthetic",
    )
    ingest(tmp_path, store)
    assert export(tmp_path, store)["record_count"] == 2
