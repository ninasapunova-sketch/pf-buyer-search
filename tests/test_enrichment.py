import json
from types import SimpleNamespace

import pytest

from pf_ingest import live, pilot
from pf_ingest.assets import FIX
from pf_ingest.propertyfinder import detail, fields
from pf_ingest.storage import Store

base = "https://static.shared.propertyfinder.ae/media/"


def page(**data):
    return (
        '<script type="application/json" id="__NEXT_DATA__">'
        + json.dumps({"props": {"pageProps": data}})
        + "</script>"
    ).encode()


def prop(i):
    return dict(
        id=str(i),
        title="Quiet home",
        property_type="Apartment",
        location_tree=[
            dict(type="COMMUNITY", name="Demo"),
            dict(type="SUBCOMMUNITY", name="East"),
        ],
        location=dict(type="TOWER", name="Example", coordinates=dict(lat=25, lon=55)),
        price=dict(value=900000, currency="AED"),
        size=dict(value=820, unit="sqft"),
        furnished="NO",
        bedrooms="studio",
        bathrooms="1",
        completion_status="completed",
        amenities=[dict(name="Balcony")],
        description="Sunny room\nCall 123456789",
        images=dict(
            property=[dict(full=base + "1.jpg?v=1"), dict(full=base + "2.jpg")],
            tower=[dict(full=base + "tower.jpg")],
        ),
        floor_plans=[dict(image_url=base + "plan.jpg")],
    )


def search():
    links = "".join(
        f'<article data-testid="property-card"><a href="/en/plp/buy/apartment-for-sale-dubai-demo-{i}.html"></a></article>'
        for i in (1, 1, 2, 3, 4, 5, 6)
    )
    return links.encode() + page(
        searchResult=dict(listings=[dict(property=prop(i)) for i in range(1, 7)])
    )


def test_enrich(tmp_path, monkeypatch):
    clock = [0]
    starts = []

    def fetch(url, token):
        starts.append(clock[0])
        if url == live.DUBAI:
            return "text/html", search()
        return "text/html", page(
            propertyResult=dict(property=prop(url.split("-")[-1].split(".")[0]))
        )

    monkeypatch.setattr(live, "fetch", fetch)
    monkeypatch.setattr(
        live,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda n: clock.__setitem__(0, clock[0] + n),
        ),
    )
    db = Store(tmp_path)
    pace = live.Pace()
    allowed = pilot.IMAGE_KEYS | {"description", "latitude", "longitude"}
    text = pilot.run(tmp_path, db, allowed, pace, details=True)
    assert starts == [0, 10, 20, 30, 40, 50]
    assert (
        "actual_image_url | 5/5 | 100.0%" in text
        and "actual_photo | 0/5" in text
        and "placeholder | 0/5" in text
    )
    old = db.db.execute(
        "SELECT id,first_seen,record FROM listings ORDER BY id"
    ).fetchall()
    assert len(old) == 5
    d = json.loads(old[0]["record"])
    assert (
        d["bedrooms"] == 0 and d["bathrooms"] == 1 and d["description"] == "Sunny room"
    )
    assert d["amenities"] == ["Balcony"] and d["completion_status"] == "ready"
    assert d["image_urls"] == [base + "1.jpg?v=1", base + "2.jpg"] and d[
        "floor_plan_urls"
    ] == [base + "plan.jpg"]
    assert (
        db.db.execute(
            "select count(*) from images where is_cover=1 and original_path is null"
        ).fetchone()[0]
        == 5
    )
    folder = tmp_path / "illustrations"
    folder.mkdir()
    (folder / "manifest.json").write_text(
        json.dumps(
            {"apartment": {"type": "synthetic", "license": "test", "file": "demo.png"}}
        )
    )
    (folder / "demo.png").write_bytes((FIX / "night.png").read_bytes())
    text = pilot.run(tmp_path, db, set(), pace, details=True)
    assert (
        len(starts) == 11
        and "illustrative | 5/5" in text
        and "actual_photo | 0/5" in text
    )
    new = db.db.execute(
        "SELECT id,first_seen,record FROM listings ORDER BY id"
    ).fetchall()
    assert [x[:2] for x in new] == [x[:2] for x in old]
    assert not json.loads(new[0]["record"])["image_urls"]
    raw = (tmp_path / "raw/listings.jsonl").read_text().splitlines()
    assert len(raw) == 15 and base not in raw[-1] and "Sunny room" not in raw[-1]
    db.close()


def test_card_dom():
    row = live.cards(
        '<meta charset="utf-8"><article data-testid="property-card"><a href="/en/plp/buy/villa-for-sale-dubai-test-42.html"></a><p data-testid="property-card-spec-bedroom">3</p><p data-testid="property-card-spec-area">Area: 2,081 ft²</p></article>'.encode()
    )[0][0]
    assert row["area_sqft"] == "2081" and row["bedrooms"] == "3"


def test_detail_guards():
    with pytest.raises(ValueError):
        detail(page(propertyResult=dict(property=prop(2))), "1")
    with pytest.raises(ValueError):
        detail(b"captcha", "1")
    d = fields(
        dict(
            completion_status="off_plan",
            handover_date="2028-04",
            bedrooms=None,
            bathrooms="none",
        )
    )
    assert d == dict(completion_status="off_plan", handover_date="2028-04")
    assert "completion_status" not in fields(dict(title="Ready soon"))


def test_stop_after_denial(tmp_path, monkeypatch):
    calls = []

    def fetch(url, token):
        calls.append(url)
        if len(calls) == 1:
            return "text/html", search()
        if len(calls) == 2:
            raise live.Gone("404")
        raise ValueError("HTTP 429")

    monkeypatch.setattr(live, "fetch", fetch)
    db = Store(tmp_path)
    with pytest.raises(ValueError, match="429"):
        pilot.run(tmp_path, db, set(), SimpleNamespace(wait=lambda: None), details=True)
    assert len(calls) == 3
    assert (
        "Search records saved: 5. Detail updates: 0"
        in (tmp_path / "completeness.md").read_text()
    )
    db.close()


def test_search_only_and_backup(tmp_path, monkeypatch):
    import sqlite3

    from pf_ingest.safety import prepare

    with pytest.raises(ValueError, match="missing"):
        prepare(tmp_path)
    assert not (tmp_path / "processed/listings.db").exists()
    prepare(tmp_path, True)
    calls = []

    def fetch(url, token):
        calls.append(url)
        assert url == live.DUBAI
        return "text/html", search()

    monkeypatch.setattr(live, "fetch", fetch)
    db = Store(tmp_path)
    text = pilot.run(tmp_path, db, pilot.IMAGE_KEYS, live.Pace())
    assert calls == [live.DUBAI] and "Search records saved: 5" in text
    assert "actual_image_url | 5/5" in text
    raw = tmp_path / "raw/listings.jsonl"
    before = raw.read_bytes()
    assert len(before.splitlines()) == 5
    snapshot = list(db.db.iterdump())
    db.close()
    prepare(tmp_path)
    backup = next((tmp_path / "backups").iterdir())
    assert (backup / raw.name).read_bytes() == before
    copy = sqlite3.connect(backup / "listings.db")
    assert list(copy.iterdump()) == snapshot
    copy.close()

    def blocked(url, token):
        raise live.ResponseError(403)

    monkeypatch.setattr(live, "fetch", blocked)
    db = Store(tmp_path)
    with pytest.raises(ValueError, match="search .*403"):
        pilot.run(tmp_path, db, set(), live.Pace())
    assert list(db.db.iterdump()) == snapshot and raw.read_bytes() == before
    requests = [
        json.loads(x)
        for x in (tmp_path / "logs/requests.jsonl").read_text().splitlines()
    ]
    assert [r["status"] for r in requests] == [200, 403]
    assert requests[1]["stage"] == "search" and requests[1]["url"] == live.DUBAI
    db.close()


def test_detail_denial_after_discovery(tmp_path, monkeypatch):
    def fetch(url, token):
        if url == live.DUBAI:
            return "text/html", search()
        raise live.ResponseError(403)

    monkeypatch.setattr(live, "fetch", fetch)
    db = Store(tmp_path)
    with pytest.raises(ValueError, match="detail .*403"):
        pilot.run(tmp_path, db, set(), SimpleNamespace(wait=lambda: None), details=True)
    assert db.db.execute("select count(*) from listings").fetchone()[0] == 5
    assert len((tmp_path / "raw/listings.jsonl").read_text().splitlines()) == 5
    event = json.loads((tmp_path / "logs/requests.jsonl").read_text().splitlines()[-1])
    assert (
        event["stage"] == "detail"
        and event["status"] == 403
        and event["url"].endswith("demo-1.html")
    )
    db.close()


def test_recover_and_missing_log(tmp_path, monkeypatch):
    from shutil import copyfile

    from pf_ingest.pipeline import ingest
    from pf_ingest.safety import prepare

    monkeypatch.setattr(live, "fetch", lambda *_: ("text/html", search()))
    db = Store(tmp_path)
    pilot.run(tmp_path, db, set(), live.Pace())
    db.close()
    recovered = tmp_path / "recovered"
    (recovered / "raw").mkdir(parents=True)
    copyfile(tmp_path / "raw/listings.jsonl", recovered / "raw/listings.jsonl")
    prepare(recovered, True)
    db = Store(recovered)
    assert ingest(recovered, db) == {"upserts": 5, "rejected": 0}
    db.close()
    (recovered / "raw/listings.jsonl").rename(recovered / "raw/renamed")
    with pytest.raises(ValueError, match="missing raw history"):
        prepare(recovered)
