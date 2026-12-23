import io
import json
import sys
from contextlib import closing
from types import SimpleNamespace

import pytest
from PIL import Image

from pf_ingest import live, photos
from pf_ingest.collection import append
from pf_ingest.pipeline import ingest
from pf_ingest.storage import Store


def seed(root, count=5):
    rows = []
    for i in range(1, count + 1):
        urls = [
            f"https://{photos.HOST}/media/images/listing/{i}/{pos}/668x452.jpg?v="
            + "a" * 32
            for pos in range(4)
        ]
        rows.append(
            dict(
                source="propertyfinder.ae",
                listing_id=str(i),
                category="residential",
                transaction_type="sale",
                emirate="Dubai",
                community="Dubai Marina",
                detail_fields=[],
                image_urls=urls,
                cover_image_url=urls[0],
                floor_plan_urls=["https://example.org/plan.jpg"],
            )
        )
    append(root, rows, "live_authorized")
    with closing(Store(root)) as s:
        ingest(root, s)
    return rows


def test_photos(tmp_path, monkeypatch):
    rows = seed(tmp_path)
    calls = []
    clock = [0]
    monkeypatch.setattr(
        live,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda n: clock.__setitem__(0, clock[0] + n),
        ),
    )

    class Connection:
        def __init__(self, host, timeout):
            assert host == photos.HOST

        def request(self, method, path, headers):
            calls.append((path, clock[0]))

        def getresponse(self):
            buf = io.BytesIO()
            Image.new("RGB", (668, 452), (len(calls) * 10, 0, 0)).save(buf, "JPEG")
            return SimpleNamespace(
                status=200,
                headers=SimpleNamespace(get_content_type=lambda: "image/jpeg"),
                read=lambda n: buf.getvalue(),
            )

        def close(self):
            pass

    monkeypatch.setattr(photos, "HTTPSConnection", Connection)
    monkeypatch.setattr(sys, "argv", ["pf_ingest.photos", "--root", str(tmp_path)])
    photos.main()
    with closing(Store(tmp_path)) as store:
        assert all(
            i["license"] is None and i["usage_status"] == "unknown"
            for i in photos.plan(store.db)
        )
        assert all(
            json.loads(r[0])["image_usage_status"] == "unknown"
            for r in store.db.execute("SELECT record FROM listings")
        )
    assert [c[1] for c in calls] == list(range(0, 200, 10))
    assert all("/0/668x452.jpg?v=" in c[0] for c in calls[:5])
    append(tmp_path, rows, "live_authorized")
    with closing(Store(tmp_path)) as s:
        ingest(tmp_path, s)
        assert not list(s.eligible())
        for item in photos.plan(s.db):
            assert item["redistribution_license"] is None
            with Image.open(tmp_path / item["thumbnail_path"]) as im:
                assert im.width == 360
    photos.run(tmp_path)
    assert len(calls) == 20
    assert json.loads((tmp_path / "photo-report.json").read_text())["available"] == 20


@pytest.mark.parametrize("status", [301, 401, 403, 429])
def test_photo_denial(tmp_path, monkeypatch, status):
    seed(tmp_path)

    class Deny:
        def __init__(self, *a, **kw):
            pass

        def request(self, *a, **kw):
            pass

        def getresponse(self):
            return SimpleNamespace(status=status, getheader=lambda k: None)

        def close(self):
            pass

    monkeypatch.setattr(photos, "HTTPSConnection", Deny)
    with pytest.raises(ValueError, match=str(status)):
        photos.run(tmp_path)
    assert (
        json.loads((tmp_path / "logs/requests.jsonl").read_text())["status"] == status
    )
    with closing(Store(tmp_path)) as store:
        assert all(not i["original_path"] for i in photos.plan(store.db))


@pytest.mark.parametrize(
    "name,area,args",
    [
        ("Run-Photos.command", "Dubai", ""),
        ("Run-Marina-Photos.command", "Dubai Marina", " --marina"),
    ],
)
def test_mac_launcher_without_input(tmp_path, monkeypatch, name, area, args):
    import shutil
    import subprocess
    from pathlib import Path

    script = tmp_path / name
    shutil.copyfile(Path(__file__).parents[1] / script.name, script)
    python = tmp_path / ".venv-dubai/bin/python"
    python.parent.mkdir(parents=True)
    python.write_text(
        '#!/bin/bash\nif [[ "$2" == pip ]]; then exit 0; fi\necho "$@" >> calls\n'
    )
    finder = tmp_path / "open"
    finder.write_text('#!/bin/bash\necho "$1" >> opened\n')
    for path in (finder, python):
        path.chmod(0o755)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path), prepend=":")
    subprocess.run(["bash", str(script)], input=b"", check=True, timeout=10)
    root = tmp_path / f"Library/Application Support/PF Buyer Experience/{area}/data"
    assert (tmp_path / "calls").read_text().splitlines() == [
        f"-m pf_ingest.photos{args} --root {root}"
    ]
    assert (tmp_path / "opened").read_text().splitlines() == [str(root)]


def test_marina_latest_batch_and_cap(tmp_path, monkeypatch):
    seed(tmp_path, 121)
    ids = [str(i) for i in range(2, 122)]
    report = tmp_path / "marina-report.json"
    report.write_text(json.dumps(dict(saved=120, listing_ids=ids)))
    with closing(Store(tmp_path)) as store:
        rows = photos.plan(store.db, photos.marina_ids(tmp_path))
        assert len(rows) == 360
        assert [r["listing_id"] for r in rows[:120]] == ids
        assert all(r["is_cover"] for r in rows[:120])
        assert [r["position"] for r in rows] == [0] * 120 + [1] * 120 + [2] * 120
    report.write_text(json.dumps(dict(saved=2, listing_ids=["3", "2"])))
    calls = []

    def fake(row, pace, root):
        calls.append((row["listing_id"], row["position"]))
        buf = io.BytesIO()
        Image.new("RGB", (64, 48), (len(calls) * 30, 20, 0)).save(buf, "JPEG")
        return buf.getvalue(), "image/jpeg"

    monkeypatch.setattr(photos, "fetch", fake)
    photos.run(tmp_path, marina=True)
    photos.run(tmp_path, marina=True)
    assert calls == [(i, p) for p in range(3) for i in ("3", "2")]
    summary = json.loads((tmp_path / "marina-photo-report.json").read_text())
    assert summary["available"] == 6 and summary["listings_with_photos"] == 2
    assert all(i["result"] == "cached" for i in summary["photos"])
    assert not (tmp_path / "photo-report.json").exists()


def test_marina_never_falls_back_to_pilot(tmp_path, monkeypatch):
    seed(tmp_path)
    monkeypatch.setattr(photos, "fetch", lambda *a: pytest.fail("unexpected request"))
    with pytest.raises(ValueError, match="missing"):
        photos.run(tmp_path, marina=True)
    for ids in ([], ["1", "1"], ["999"], [str(i) for i in range(121)]):
        (tmp_path / "marina-report.json").write_text(
            json.dumps(dict(saved=len(ids), listing_ids=ids))
        )
        with pytest.raises(ValueError):
            photos.run(tmp_path, marina=True)
