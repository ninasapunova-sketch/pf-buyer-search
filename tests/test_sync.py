import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest
from PIL import Image

from pf_ingest import sync


@pytest.fixture
def dataset(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path(".env").write_text("")
    Path("processed").mkdir()
    db = sqlite3.connect("processed/listings.db")
    db.executescript(Path(sync.__file__).with_name("schema.sql").read_text())
    path = Path("images/optimized/p.webp")
    path.parent.mkdir(parents=True)
    Image.new("RGB", (10, 20)).save(path)
    for n in range(6):
        db.execute(
            """insert into listings(id,source,listing_id,first_seen,last_seen,data_origin,record)
          values (?, 'test', ?, '1','2','test','{"extra":42}')""",
            (str(n), str(n)),
        )
        for pos in range(2):
            db.execute(
                """insert into images(listing_key, kind,position,is_cover,optimized_path,usage_status)
            values (?, 'photo', ?, ?, ?, 'unknown')""",
                (str(n), pos, pos, str(path)),
            )
    db.commit()
    yield db
    db.close()


def launch(*args):
    sys.argv = ["sync", "--root", str(Path.cwd()), *args]
    return sync.main()


def test_inventory(dataset, monkeypatch):
    monkeypatch.setattr(sys, "argv", [])
    dataset.execute("update images set optimized_path=null where listing_key='2'")
    dataset.commit()
    assert launch("--inventory") == 0
    report = json.loads(Path("sync-report-inventory.json").read_text())
    assert len(report["excluded"]) == 10
    assert len(report["missing_files"]) == 2
    assert "price_aed" in report["missing_fields"]["2"]
    assert not report["verified"]


@pytest.fixture
def fake_cloud(monkeypatch):
    objects, records = {}, {}

    class Fake(sync.Cloud):
        def __init__(self, env, reader=False):
            self.url = "project"
            self.reader = reader
            self.user = {"app_metadata": {"buyer": True}}

        def call(self, path, body=None, binary=False):
            if path.startswith("/storage/v1/bucket/"):
                return {"public": False}
            if "&listing_key=eq." in path:
                assert self.reader
                return [
                    {k: i[k] for k in ("object_path", "optimized_sha256")}
                    for i in records[path.split("eq.")[-1]]["gallery"]
                ]
            if path.startswith(sync.OBJECT):
                if binary:
                    return objects[path.split("buyer-photos/")[1]]
                assert not self.reader
                name = path.split("buyer-photos/")[1]
                if name in objects:
                    raise HTTPError(path, 409, "duplicate", {}, None)
                objects[name] = body
            elif body:
                assert not self.reader
                item = body["item"]
                if not records and not getattr(self, "failed", False):
                    self.failed = True
                    raise OSError("interrupted")
                records[item["id"]] = body
            elif "&id=eq." in path:
                key = path.split("eq.")[-1]
                if key not in records:
                    return []
                row = records[key]
                return [
                    {
                        "id": key,
                        "fingerprint": row["item"]["fingerprint"],
                        "listing_images": [
                            {k: i[k] for k in ("object_path", "optimized_sha256")}
                            for i in row["gallery"]
                        ],
                    }
                ]

    monkeypatch.setattr(sync, "Cloud", Fake)
    return objects, records


@pytest.mark.parametrize("options", [[], ["--photos-only"]])
def test_pilot_resume_update_full_and_cloud_only(
    dataset, monkeypatch, options, fake_cloud
):
    monkeypatch.setattr(sys, "argv", [])
    objects, records = fake_cloud
    sha = sync.digest(Path("images/optimized/p.webp").read_bytes())
    Path("sync-approvals.json").write_text(json.dumps({sha: "fixture"}))
    assert launch(*options, "--full") == 1
    assert launch(*options) == 1
    assert len(objects) == 5 and len(records) == 4
    assert launch(*options) == 0
    assert len(objects) == len(records) == 5
    assert records["0"]["item"]["record"] == {"extra": 42}
    assert records["0"]["gallery"][0]["position"] == 1
    dataset.execute("update listings set price_aed=75 where id='1'")
    dataset.commit()
    assert launch(*options, "--full") == 0
    report = json.loads(Path("sync-report-full.json").read_text())
    assert report["counts"]["updated"] == 1
    assert report["counts"]["skipped"] == 4
    assert records["1"]["item"]["price_aed"] == 75
    Path("processed").rename("offline")
    Path("images").rename("offline-images")
    assert launch("--verify", "sync-report-full.json") == 0
    objects[next(iter(objects))] = b"broken"
    assert launch("--verify", "sync-report-full.json") == 1


def test_marina_launcher_inventory_and_finder(dataset, tmp_path, monkeypatch):
    root = (
        tmp_path / "Library/Application Support/PF Buyer Experience/Dubai Marina/data"
    )
    root.mkdir(parents=True)
    dataset.execute("update listings set data_license='CC0-1.0'")
    dataset.execute(
        "update images set usage_status='authorized',redistribution_license='CC0-1.0'"
    )
    dataset.execute("update images set placeholder=1 where listing_key='0'")
    dataset.execute("update images set kind='illustration' where listing_key='1'")
    dataset.execute("update images set usage_status='restricted' where listing_key='2'")
    dataset.commit()
    for directory in ("processed", "images"):
        Path(directory).rename(root / directory)
    (root / "sync-approvals.json").write_text("invalid and ignored")
    launcher = Path(__file__).resolve().parents[1] / "Run-Marina-Sync.command"
    (tmp_path / "python3").symlink_to(sys.executable)
    finder = tmp_path / "open"
    finder.write_text(
        '#!/bin/bash\ntest -f "$2" && printf "%s\\n" "$@" > "$HOME/revealed"\n'
    )
    finder.chmod(0o755)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    subprocess.run(["bash", str(launcher), "--inventory"], check=True)
    path = root / "sync-report-inventory.json"
    assert (tmp_path / "revealed").read_text().splitlines() == ["-R", str(path)]
    report = json.loads(path.read_text())
    assert report["eligible_listings"] == ["3", "4", "5"]
    assert report["counts"]["eligible"] == 3
    assert not (root / ".running").exists()
    assert not (root.parents[1] / "Dubai").exists()


def test_marina_automatic_resume_and_rights(dataset, fake_cloud, monkeypatch):
    monkeypatch.setattr(sys, "argv", [])
    objects, records = fake_cloud
    dataset.execute("""update listings set source='propertyfinder.ae',
        data_origin='live_authorized' where id!='5'""")
    dataset.execute(
        "update images set usage_status='authorized' where listing_key in ('0','1')"
    )
    dataset.execute(
        "update images set redistribution_license='CC0-1.0' where listing_key in ('0','2')"
    )
    dataset.commit()
    path = Path("sync-report-full.json")
    assert launch("--marina") == 1
    assert json.loads(path.read_text())["summary"]["Failed records"] == 1
    assert launch("--marina") == 1
    assert len(objects) == 13
    assert set(records) == set("01234")
    assert records["0"]["gallery"][0]["position"] == 1
    assert all(len(records[key]["gallery"]) == 3 for key in "1234")
    assert launch("--marina") == 1
    report = json.loads(path.read_text())
    assert not report["passed"]
    assert report["photo_coverage_percent"] == 83.33
    assert report["actual_photo_coverage_percent"] == 16.67
    assert report["counts"]["verified_photos"] == 1
    assert report["photo_exclusion_counts"] == {
        "usage_status=unknown": 6,
        "redistribution_license missing or restricted": 6,
    }
    assert report["summary"]["Photos uploaded"] == 0
    assert report["summary"]["Unchanged"] == 5
    assert report["summary"]["Skipped by rights"] == 1
    dataset.execute("update images set usage_status='restricted'")
    dataset.commit()
    assert launch("--marina") == 1
    assert all(i["placeholder"] for i in records["0"]["gallery"])
    report = json.loads(path.read_text())
    assert not report["passed"]
    assert report["actual_photo_coverage_percent"] == 0
    assert report["counts"]["verified_synthetic"] == 15
    assert report["photo_exclusion_counts"]["usage_status=restricted"] == 10


def test_click_installs_missing_pillow_and_launches_full_sync(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    root = (
        tmp_path / "Library/Application Support/PF Buyer Experience/Dubai Marina/data"
    )
    (root / "processed").mkdir(parents=True)
    (root / "processed/listings.db").touch()
    launcher = tmp_path / "Run-Marina-Sync.command"
    launcher.write_bytes(
        (Path(__file__).resolve().parents[1] / launcher.name).read_bytes()
    )
    py = tmp_path / ".venv-dubai/bin/python"
    py.parent.mkdir(parents=True)
    py.write_text("""#!/bin/bash
echo "$*" >> calls
[[ "$*" != *"from PIL"* ]]
""")
    py.chmod(0o755)
    subprocess.run(["bash", str(launcher)], check=True, stdin=subprocess.DEVNULL)
    calls = (tmp_path / "calls").read_text().splitlines()
    assert "pip install --no-input" in calls[-2] and "Pillow" in calls[-2]
    assert calls[-1] == f"-m pf_ingest.sync --root {root} --marina --reveal"


def test_download_metadata_and_zero_photo_verification(
    dataset, fake_cloud, monkeypatch
):
    from types import SimpleNamespace

    from pf_ingest.photos import save

    monkeypatch.setattr(sys, "argv", [])
    objects, records = fake_cloud
    dataset.row_factory = sqlite3.Row
    dataset.execute(
        "update listings set source='propertyfinder.ae',data_origin='live_authorized'"
    )
    dataset.execute("update images set original_url='https://example.org/test.jpg'")
    dataset.execute(
        "update images set usage_status='authorized',redistribution_license='CC0-1.0' where listing_key='0' and position=0"
    )
    info = {
        "original_path": "images/original/test.jpg",
        "local_path": "images/optimized/p.webp",
        "thumbnail_path": "images/thumbnails/test.webp",
        "sha256": "original",
        "width": 10,
        "height": 20,
    }
    for row in dataset.execute("select * from images where listing_key='0'").fetchall():
        save(SimpleNamespace(db=dataset), dict(row), info)
    # First publish is interrupted by the fake API. Retry reuses the same object.
    assert launch("--marina") == 1
    assert launch("--marina") == 0
    assert len(objects) == 16
    assert records["0"]["gallery"][0]["position"] == 0
    assert records["0"]["item"]["image_inventory"][0]["redistribution_license"] is None
    dataset.execute(
        "update images set usage_status='unknown',redistribution_license=null"
    )
    dataset.commit()
    assert launch("--marina") == 0
    path = Path("sync-report-full.json")
    report = json.loads(path.read_text())
    assert report["photo_exclusion_counts"]["usage_status=unknown"] == 12
    assert len(report["verified"]) == 6
    assert report["passed"]
    assert launch("--verify", str(path)) == 0
    for key in objects:
        objects[key] = b"corrupt"
    assert launch("--marina") == 1
    assert not json.loads(path.read_text())["passed"]


def test_108_existing_marina_records(dataset, fake_cloud, monkeypatch):
    monkeypatch.setattr(sys, "argv", [])
    objects, records = fake_cloud
    dataset.execute("delete from images")
    dataset.execute("delete from listings")
    for n in range(108):
        key = str(n)
        dataset.execute(
            """insert into listings(id,source,listing_id,first_seen,last_seen,data_origin,record)
          values (?, 'propertyfinder.ae', ?, '1','2','live_authorized','{}')""",
            (key, key),
        )
        for position in range(3):
            dataset.execute(
                """insert into images(listing_key,kind,position,is_cover,optimized_path,usage_status)
                values (?, 'photo', ?, ?, ?, 'unknown')""",
                (
                    key,
                    position,
                    int(position == 0),
                    "images/optimized/p.webp" if n or position else None,
                ),
            )
        records[key] = {"item": {"fingerprint": "old"}, "gallery": []}
    dataset.commit()
    path = Path("sync-report-full.json")
    path.write_text(
        json.dumps({"errors": {k: "Reader listing/gallery mismatch" for k in records}})
    )
    assert launch("--marina") == 0
    report = json.loads(path.read_text())
    assert report["previous_error_counts"] == {"Reader listing/gallery mismatch": 108}
    assert report["counts"]["updated"] == report["counts"]["verified_listings"] == 108
    assert report["counts"]["uploaded"] == report["counts"]["verified_synthetic"] == 324
    assert report["photo_coverage_percent"] == 100
    assert report["actual_photo_coverage_percent"] == 0
    assert len(report["missing_files"]) == 1
    assert launch("--marina") == 0
    assert json.loads(path.read_text())["summary"]["Photos uploaded"] == 0
    assert len(objects) == 324 and len(records) == 108


def test_reader_claim_repair(monkeypatch):
    from unittest.mock import Mock

    reader = sync.Cloud.__new__(sync.Cloud)
    reader.login = {"email": "reader@example.org"}
    reader.user = {
        "id": "a" * 36,
        "email": "reader@example.org",
        "email_confirmed_at": "today",
        "app_metadata": {},
    }
    admin = Mock()
    monkeypatch.setattr(
        reader, "refresh", lambda: reader.user["app_metadata"].update(buyer=True)
    )
    reader.ensure_reader(admin)
    reader.ensure_reader(admin)
    admin.call.assert_called_once_with(
        "/auth/v1/admin/users/" + "a" * 36,
        {"app_metadata": {"buyer": True}},
        method="PUT",
    )
    reader.user["app_metadata"]["buyer"] = False
    with pytest.raises(ValueError, match="disabled"):
        reader.ensure_reader(admin)


def test_raw_rights_exact_match_only(dataset, fake_cloud, monkeypatch):
    monkeypatch.setattr(sys, "argv", [])
    dataset.execute("update listings set data_license='CC0-1.0'")
    dataset.execute("update images set original_url='https://example.org/p'")
    dataset.commit()
    Path("raw").mkdir()
    Path("raw/listings.jsonl").write_text(
        json.dumps(
            {
                "source": "test",
                "listing_id": "1",
                "collected_at": "2",
                "attributes": {"image_urls": ["https://example.org/p", "other"]},
                "image_rights": "CC0-1.0",
            }
        )
    )
    assert launch("--marina") == 1
    assert launch("--marina") == 0
    _, records = fake_cloud
    assert len(records["1"]["gallery"]) == 1
    assert records["1"]["gallery"][0]["kind"] == "photo"
    assert records["1"]["gallery"][0]["position"] == 0


def test_frontend_password_session_reads_database_and_storage(monkeypatch):
    from io import BytesIO

    photo = (Path(sync.__file__).parent / "interiors/0.webp").read_bytes()
    gallery = [
        {"object_path": "k/synthetic/a.webp", "optimized_sha256": sync.digest(photo)}
    ]
    calls = []

    def respond(request, timeout):
        calls.append(request.full_url)
        assert request.get_header("Apikey") == "sb_publishable_test"
        if "/auth/v1/token?grant_type=password" in request.full_url:
            assert json.loads(request.data) == {
                "email": "reader@example.org",
                "password": "test",
            }
            return BytesIO(
                b'{"user":{"app_metadata":{"buyer":true}},"expires_in":3600,"access_token":"reader"}'
            )
        assert request.get_header("Authorization") == "Bearer reader"
        if "/rest/v1/listings?" in request.full_url:
            return BytesIO(b'[{"id":"k"}]')
        if "/rest/v1/listing_images?" in request.full_url:
            return BytesIO(json.dumps(gallery).encode())
        assert request.full_url.endswith(
            "/storage/v1/object/authenticated/buyer-photos/k/synthetic/a.webp"
        )
        return BytesIO(photo)

    monkeypatch.setattr(sync, "urlopen", respond)
    reader = sync.Cloud(
        {
            "SUPABASE_URL": "https://test.supabase.co",
            "SUPABASE_PUBLISHABLE_KEY": "sb_publishable_test",
            "SYNC_READER_EMAIL": "reader@example.org",
            "SYNC_READER_PASSWORD": "test",
        },
        reader=True,
    )
    reader.verify("k", gallery)
    assert len(calls) == 4


def test_marina_sibling_config_and_conflicts(tmp_path, monkeypatch):
    from pf_ingest.sync_env import FIELDS, resolve_env

    for field in FIELDS:
        monkeypatch.delenv(field, raising=False)
    checkout = tmp_path / "pf-buyer-search-main 3"
    checkout.mkdir()
    monkeypatch.chdir(checkout)
    report = {}
    for n in (1, 2):
        older = tmp_path / f"pf-buyer-search-main {n}"
        (older / "src/pf_ingest").mkdir(parents=True)
        (older / "src/pf_ingest/sync.py").touch()
        (older / "Run-Sync.command").touch()
        (older / ".env").write_text(
            "\n".join(f'{field}="value={n}"' for field in FIELDS)
        )
        if n == 1:
            assert (
                resolve_env(checkout, True, report)["SYNC_READER_PASSWORD"] == "value=1"
            )
            assert "value=1" not in str(report)
            assert not (checkout / ".env").exists()
    with pytest.raises(ValueError, match="Multiple different"):
        resolve_env(checkout, True, report)


def test_missing_configuration_is_not_a_photo_failure(tmp_path, monkeypatch):
    from pf_ingest.sync_env import FIELDS

    for field in FIELDS:
        monkeypatch.delenv(field, raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [])
    assert launch("--marina") == 1
    report = json.loads(Path("sync-report-full.json").read_text())
    assert "No complete sync .env" in report["errors"]["run"]
    assert report["summary"]["Run errors"] == 1
    assert "validation_error" not in report


def test_failed_marina_pilot_does_not_publish_sixth(dataset, fake_cloud, monkeypatch):
    monkeypatch.setattr(sys, "argv", [])
    dataset.execute("update listings set data_license='CC0-1.0'")
    dataset.commit()
    path = Path("sync-report-full.json")
    assert launch("--marina") == 1
    assert "5" not in fake_cloud[1]
    assert not json.loads(path.read_text())["pilot"]["passed"]
    assert launch("--marina") == 0
    report = json.loads(path.read_text())
    assert report["pilot"]["passed"]
    assert report["summary"]["Originals without hosting evidence"] == 12
    assert report["summary"]["Synthetic galleries verified"] == 6
