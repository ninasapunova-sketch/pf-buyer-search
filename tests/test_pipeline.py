import csv
import json

import pytest

from pf_ingest.__main__ import read, run
from pf_ingest.assets import FIX, Downloader
from pf_ingest.normalize import normalize

base = read(FIX / "listings.json", 1)[0]


def test_fixture(tmp_path):
    q = run(tmp_path)
    assert q["statuses"] == {"unknown": 1, "ready": 1, "off_plan": 1}
    assert q["placeholder_share"] == 1
    a, b, c = read(tmp_path / "listings.csv", 50)
    assert a["bedrooms"] == "0" and float(a["area_sqft"]) == 430.56
    assert not c["area_sqft"]
    assert [
        x["asset_source"] for x in json.loads((tmp_path / "manifest.json").read_text())
    ][:2] == ["night.png", "sun.png"]
    assert len((tmp_path / "listings.jsonl").read_text().splitlines()) == 3


@pytest.mark.parametrize(
    "patch",
    [dict(price_aed=x) for x in [0, -1, "bad", "nan", True]]
    + [
        dict(area_sqft=-2),
        dict(transaction_type="rent"),
        dict(category="commercial"),
        dict(property_type="Office"),
        dict(emirate="Sharjah"),
    ],
)
def test_invalid(patch):
    with pytest.raises(ValueError):
        normalize(base | patch, "synthetic", "now")


def test_csv(tmp_path):
    p = tmp_path / "input.csv"
    r = base | dict(
        listing_id="",
        source_url="https://example.org/a/",
        bedrooms="",
        image_usage_status="restricted",
        image_urls='["https://example.org/private"]',
    )
    with p.open("w") as f:
        w = csv.DictWriter(f, fieldnames=r)
        w.writeheader()
        w.writerows(
            [
                r,
                r | dict(source_url="https://example.org/a?utm_source=a"),
                r | dict(listing_id="B"),
                r | dict(price_aed=-1),
            ]
        )
    out = tmp_path / "out"
    q = run(out, p)
    assert (q["duplicates"], q["output"], q["rejected"]) == (1, 2, 1)
    assert q["missing"]["bedrooms"] == 2
    assert all("private" not in f.read_text() for f in out.glob("*.*"))


def test_images(tmp_path, monkeypatch):
    u = "https://example.org/"

    def fetch(self, s):
        return (
            b"broken" if s.endswith("bad") else (FIX / "night.png").read_bytes(),
            "image/png",
        )

    monkeypatch.setattr(Downloader, "get", fetch)
    p = tmp_path / "in.json"
    p.write_text(
        json.dumps(
            [
                base
                | dict(
                    image_usage_status="authorized",
                    license="test",
                    cover_image_url=u + "bad",
                    image_urls=[u + "1", u + "2"],
                    floor_plan_urls=[u + "plan"],
                )
            ]
        )
    )
    out = tmp_path / "out"
    assert run(out, p, host="example.org")["image_coverage"] == 1
    d = json.loads((out / "listings.jsonl").read_text())
    assert d["cover_image_url"] == u + "1" and len(d["local_image_paths"]) == 1
    m = json.loads((out / "manifest.json").read_text())
    assert len(m) == 2 and m[1]["kind"] == "floor_plan"
    assert all((out / t["local_path"]).exists() for t in m[0]["thumbnails"])


def test_limit(tmp_path):
    with pytest.raises(ValueError):
        run(tmp_path, limit=51)


def test_public(monkeypatch, tmp_path):
    from pf_ingest.__main__ import main

    monkeypatch.setattr(
        "sys.argv",
        [
            "pf_ingest",
            "--mode",
            "import",
            "--input",
            "restricted.json",
            "--public",
            "--out",
            str(tmp_path),
        ],
    )
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2 and not list(tmp_path.iterdir())


def test_denial(monkeypatch):
    import pf_ingest.assets as a

    class Denied:
        status = 429

        def request(self, *args):
            pass

        def getresponse(self):
            return self

        def close(self):
            pass

    monkeypatch.setattr(a, "HTTPSConnection", lambda *args, **kwargs: Denied())
    monkeypatch.setattr(
        a.socket, "getaddrinfo", lambda *args: [(0, 0, 0, 0, ("8.8.8.8", 443))]
    )
    c = Downloader("example.org")
    assert c.get("https://example.org/photo") is None
    assert c.remaining == 0


def test_mime(tmp_path):
    from pf_ingest.assets import render

    with pytest.raises(ValueError):
        render((FIX / "sun.png").read_bytes(), "image/jpeg", tmp_path)


def test_id_dedup(tmp_path):
    p = tmp_path / "authorized.json"
    p.write_text(json.dumps([base, base, base | dict(source="second")]))
    q = run(tmp_path / "out", p)
    assert q["duplicates"] == 1 and q["output"] == 2
