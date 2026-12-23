import json
from types import SimpleNamespace

import pytest

from pf_ingest import live
from pf_ingest.__main__ import run


def test_pilot(monkeypatch, tmp_path):
    clock = [0.0]
    starts = []

    def sleep(n):
        clock[0] += n

    monkeypatch.setattr(
        live, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep)
    )

    def page(url, token):
        starts.append(clock[0])
        clock[0] += 2
        return (
            "text/html",
            f"""<article data-testid="property-card"><a href="/en/plp/buy/villa-for-sale-dubai-marina-{len(starts)}.html"></a><span data-testid="property-card-price">1,500,000 AED</span></article><a rel="next" href="?page={len(starts) + 1}"></a>""".encode(),
        )

    monkeypatch.setattr(live, "fetch", page)
    q = run(tmp_path, live=live.DUBAI, limit=3)
    assert starts == [0, 10, 20]
    assert q["origins"] == {"live_authorized": 3}
    assert (
        json.loads((tmp_path / "listings.jsonl").read_text().splitlines()[0])[
            "price_aed"
        ]
        == 1500000
    )


@pytest.mark.parametrize("status", [301, 401, 403, 429, 503])
def test_stop(monkeypatch, status):
    calls = []

    class Response:
        def getheader(self, key):
            return "120"

        def request(self, *a, **kw):
            calls.append(1)

        def getresponse(self):
            return self

        def close(self):
            pass

    Response.status = status
    monkeypatch.setattr(live, "HTTPSConnection", lambda *a, **kw: Response())
    with pytest.raises(ValueError, match=f"HTTP {status}; Retry-After: 120"):
        live.collect(live.DUBAI, 50, live.Pace())
    assert calls == [1]


def test_feed_boundary(monkeypatch):
    monkeypatch.setattr(
        live,
        "fetch",
        lambda *a: (
            "application/json",
            b'{"items":[{}],"next":"https://other.example/feed"}',
        ),
    )
    with pytest.raises(ValueError, match="pagination"):
        live.collect("https://example.org/feed", 50, live.Pace(), "test")


def test_bounds():
    with pytest.raises(ValueError):
        live.Pace(4)
    with pytest.raises(ValueError):
        live.cards(b"<html>captcha</html>")
