import io
import json

import pytest
from PIL import Image
from test_marina import html, item

from pf_ingest import invest, invest_sync, photos, sync


def collect(root, monkeypatch, full=False):
    pages = {}
    for i, (area, b, lo, hi, n) in enumerate(invest.GROUPS):

        def prop(j, value, i=i, b=b, area=area):
            a = item(1000 * i + j, b or "studio", value)
            a["location_tree"][1]["name"] = area
            a["images"] = [
                {
                    "full": f"https://static.shared.propertyfinder.ae/media/images/listing/{i}/{k}/668x452.jpg"
                }
                for k in range(5)
            ]
            a["floor_plans"] = [{"image_url": a["images"][4]["full"]}]
            return a

        rows = [prop(j, lo if j % 2 else hi) for j in range(1, n + 2 if full else 2)]
        pages[invest.route(area, b)] = html(
            rows
            + [
                rows[0],
                prop(80, lo - 1),
                prop(81, hi + 1),
                prop(82, lo) | {"offering_type": "Residential for Rent"},
                prop(83, hi) | {"completion_status": "off_plan"},
            ]
        )
    monkeypatch.setattr(invest, "request", lambda root, pace, stage, url: pages[url])
    return invest.run(root)


def test_full(tmp_path, monkeypatch):
    data = collect(tmp_path, monkeypatch, True)
    assert len(set(data["listing_ids"])) == 180
    assert [g["saved"] for g in data["queries"]] == [60, 60, 30, 30]
    assert data["listing_ids"][0] == "61"
    assert len(invest_sync.local(tmp_path)[0]) == 180
    assert (
        "floor_plan_urls"
        not in json.loads(
            (tmp_path / "raw/listings.jsonl").read_text().splitlines()[0]
        )["attributes"]
    )


class Cloud:
    def __init__(self):
        self.user = {"app_metadata": {"buyer": True}}
        self.rows = [
            {
                "id": "old",
                "source": "propertyfinder.ae",
                "listing_id": "9999",
                "fingerprint": "kept",
                "listing_images": [],
            }
        ]
        self.files = {}

    def call(self, path, data=None):
        if "bucket/" in path:
            return {"public": False}
        if "offset=" in path:
            return self.rows[int(path.split("offset=")[1]) :]
        if "id=eq." in path:
            return []
        assert path.endswith("publish_listing")
        self.rows.append(dict(data["item"], listing_images=data["gallery"]))

    def upload(self, path, data):
        self.files[path] = data
        return "uploaded"

    def verify(self, key, images):
        assert all(
            sync.digest(self.files[x["object_path"]]) == x["optimized_sha256"]
            for x in images
        )


def test_invest_photos_sync(tmp_path, monkeypatch):
    data = collect(tmp_path, monkeypatch)
    assert [g["shortfall"] for g in data["queries"]] == [59, 59, 29, 29]

    def fetch(row, *args):
        buf = io.BytesIO()
        Image.new("RGB", (120, 120), (row["position"] * 90, 2, 5)).save(buf, "JPEG")
        return buf.getvalue(), "image/jpeg"

    monkeypatch.setattr(photos, "fetch", fetch)
    photos.run(tmp_path, invest=True)
    summary = json.loads((tmp_path / "invest-photo-report.json").read_text())
    assert summary["available"] == 12
    admin = Cloud()
    monkeypatch.setattr(sync, "Cloud", lambda *args, **kw: admin)
    pin = tmp_path / ".invest-project"
    pin.write_text("https://example.supabase.co")
    monkeypatch.setattr(invest_sync, "PROJECT_FILE", pin)
    monkeypatch.setattr(
        sync, "resolve_env", lambda *args: {"SUPABASE_URL": pin.read_text()}
    )
    import sqlite3

    with sqlite3.connect(tmp_path / "processed/listings.db") as db:
        db.execute("update images set usage_status='revoked' where position=1")
        db.execute(
            "update images set redistribution_license='restricted' where position=2"
        )
    report = invest_sync.run(tmp_path)
    assert report["existing_intact"] and report["counts"]["verified_photos"] == 4
    assert len(report["excluded"]) == 8
    photo = admin.rows[1]["image_inventory"][0]
    assert "private Invest" in photo["cloud_permission"]
    assert photo["usage_status"] == "unknown" and not photo["redistribution_license"]
    assert len(invest_sync.run(tmp_path)["existing"]) == 4
    assert len(admin.rows) == 5
    data["queries"][0]["listing_ids"] = ["9999"]
    (tmp_path / "invest-report.json").write_text(json.dumps(data))
    with pytest.raises(ValueError):
        invest_sync.local(tmp_path)


def test_all_resume_and_incremental(tmp_path, monkeypatch):
    from pf_ingest import invest_all

    admin = Cloud()
    monkeypatch.setattr(invest_sync, "connect", lambda *args: (admin, admin))
    calls = []

    def request(root, pace, stage, url):
        calls.append(url)
        if len(calls) == 2:
            raise ValueError("interruption")
        if url != invest.route(invest.JVC, 0):
            return html([])
        rows = []
        for n in range(1, 13):
            a = item(n, "studio", 500000)
            a["location_tree"][1]["name"] = invest.JVC
            a["images"] = [
                {
                    "full": f"https://static.shared.propertyfinder.ae/media/images/listing/{n}/1/668x452.jpg"
                }
            ]
            rows.append(a)
        return html(rows)

    monkeypatch.setattr(invest, "request", request)
    with pytest.raises(ValueError, match="interruption"):
        invest_all.run(tmp_path)
    downloads = []

    def fetch(row, *args):
        if len(downloads) == 10:
            assert len(admin.rows) == 11
            raise ValueError("photo interruption")
        downloads.append(row["listing_id"])
        buf = io.BytesIO()
        Image.new("RGB", (120, 120)).save(buf, "JPEG")
        return buf.getvalue(), "image/jpeg"

    monkeypatch.setattr(photos, "fetch", fetch)
    with pytest.raises(ValueError, match="photo interruption"):
        invest_all.run(tmp_path)
    monkeypatch.setattr(photos, "fetch", lambda *args: None)
    result = invest_all.run(tmp_path)
    assert len(calls) == 5
    assert result["photos"]["available"] == 10
    assert result["verified_listings"] == 12 and result["verified_images"] == 10
    assert result["existing_intact"] and len(admin.rows) == 13
    assert len(result["existing_verified"]) == 10
    assert len(admin.files) == 10


@pytest.mark.parametrize("status", [404, 410])
def test_resume_missing_arjan_page(tmp_path, monkeypatch, status):
    from pf_ingest.live import Gone

    cache = tmp_path / "invest-progress"
    cache.mkdir()
    for area, b, *_ in invest.GROUPS[:-1]:
        (cache / f"{area}-{b}-1.json").write_text(json.dumps([[], False, 1]))
    a = item(123, 1, 900000)
    a["location_tree"][1]["name"] = "Arjan"
    row = invest.marina.candidate(
        a, 1, invest.ALLOWED, community="Arjan", queries=((1, 650000, 1400000, 30),)
    )
    for i in range(1, 51):
        (cache / f"Arjan-1-{i}.json").write_text(json.dumps([[row], True, 53]))
    calls = []

    def gone(root, pace, stage, url):
        calls.append(url)
        raise Gone(status)

    monkeypatch.setattr(invest, "request", gone)
    result = invest.run(tmp_path, checkpoint=cache)
    assert calls == [invest.route("Arjan", 1) + "?page=51"]
    group = result["queries"][-1]
    assert (
        group["truncated"] and group["pages"] == 50 and group["advertised_pages"] == 53
    )
    assert group["missing_page"] == {"page": 51, "status": status, "url": calls[0]}
    assert group["shortfall"] == 29 and result["listing_ids"] == ["123"]
    assert len(invest_sync.local(tmp_path)[0]) == 1


def test_first_page_missing_still_stops(tmp_path, monkeypatch):
    from pf_ingest.live import Gone

    def gone(*args):
        raise Gone(404)

    monkeypatch.setattr(invest, "request", gone)
    with pytest.raises(Gone):
        invest.run(tmp_path)
    assert not (tmp_path / "invest-report.json").exists()
