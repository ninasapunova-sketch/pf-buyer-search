import json
from contextlib import closing
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from pf_ingest import live, marina
from pf_ingest.storage import Store


def item(i, beds, price):
    return dict(
        id=str(i),
        property_type="Apartment",
        offering_type="Residential for Sale",
        price=dict(period="sell", currency="AED", value=price),
        bedrooms=str(beds),
        completion_status="completed",
        location_tree=[
            dict(type="CITY", name="Dubai"),
            dict(type="COMMUNITY", name="Dubai Marina"),
        ],
        share_url=f"https://www.propertyfinder.ae/en/plp/buy/apartment-for-sale-dubai-dubai-marina-test-{i}.html",
        listed_date=(datetime(2025, 1, 1, tzinfo=UTC) + timedelta(hours=i)).isoformat(),
    )


def html(rows, page=1, total=1, link=True):
    payload = dict(
        props=dict(
            pageProps=dict(
                searchResult=dict(
                    meta=dict(page=page, page_count=total),
                    listings=[dict(property=r) for r in rows],
                )
            )
        )
    )
    nxt = f'<link rel="next" href="?page={page + 1}">' if page < total and link else ""
    return (
        "<script id='__NEXT_DATA__'>" + json.dumps(payload) + "</script>" + nxt
    ).encode()


def test_all_quotas_newest_and_duplicates():
    rows = []
    expected = []
    for i, (b, lo, hi, n) in enumerate(marina.QUERIES):
        batch = [
            marina.candidate(item(i * 100 + j, b, lo if j % 2 else hi), b, set())
            for j in range(n + 2)
        ]
        rows.extend(batch + [batch[-1]])
        expected.append([r["listing_id"] for r in batch[:1:-1]])
    chosen, groups = marina.select(rows)
    assert len(set(r["listing_id"] for r in chosen)) == 120
    assert [q["saved"] for q in groups] == [20, 50, 15, 10, 10, 15]
    assert [q["listing_ids"] for q in groups] == expected
    assert [int(r["listing_id"]) for r in chosen] == sorted(
        [int(r["listing_id"]) for r in chosen], reverse=True
    )


@pytest.mark.parametrize(
    "patch",
    [
        dict(price=dict(value=2000000, period="rent", currency="AED")),
        dict(price=dict(value=2000000, period="sell", currency="USD")),
        dict(completion_status="off_plan"),
        dict(completion_status=None),
        dict(property_type="Villa"),
        dict(bedrooms="1"),
        dict(location_tree=[dict(type="COMMUNITY", name="Dubai Harbour")]),
        dict(offering_type="Commercial for Sale"),
        dict(is_available=False),
        dict(price=dict(value=1799999, period="sell", currency="AED")),
        dict(price=dict(value=2530001, period="sell", currency="AED")),
    ],
)
def test_exclusions(patch):
    assert marina.candidate(item(1, 2, 2000000) | patch, 2, set()) is None


def test_shortfalls_paging_and_storage(tmp_path, monkeypatch):
    clock = [0]
    calls = []
    monkeypatch.setattr(
        live,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda n: clock.__setitem__(0, clock[0] + n),
        ),
    )
    pages = {
        marina.BASE.format(3): html([]),
        marina.BASE.format(2): html([item(1, 2, 2300000)], 1, 2),
        marina.BASE.format(2) + "?page=2": html(
            [item(1, 2, 2300000), item(2, 2, 2300001), item(3, 2, 1999999)], 2, 2
        ),
    }

    def fetch(url, token):
        calls.append((url, clock[0]))
        return "text/html", pages[url]

    monkeypatch.setattr(live, "fetch", fetch)
    r = marina.run(tmp_path, set())
    assert [q["saved"] for q in r["queries"]] == [0, 1, 0, 1, 0, 1]
    assert r["listing_ids"] == ["3", "2", "1"]
    assert [t for _, t in calls] == [0, 10, 20]
    assert json.loads((tmp_path / "marina-report.json").read_text()) == r
    assert len((tmp_path / "raw/listings.jsonl").read_text().splitlines()) == 3
    with closing(Store(tmp_path)) as db:
        assert db.db.execute("select count(*) from listings").fetchone()[0] == 3


def test_incomplete_does_not_claim_shortage(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="missing next"):
        marina.page(html([], 1, 2, False), 3, 1, set())

    def deny(url, token):
        raise live.ResponseError(403)

    monkeypatch.setattr(live, "fetch", deny)
    with pytest.raises(ValueError, match="403"):
        marina.run(tmp_path, set())
    assert not (tmp_path / "marina-report.json").exists()


def test_complete_run(tmp_path, monkeypatch):
    pages = {}
    for beds in (3, 2):
        items = [
            item(i * 100 + j, b, lo)
            for i, (b, lo, hi, n) in enumerate(marina.QUERIES)
            if b == beds
            for j in range(n + 1)
        ]
        pages[marina.BASE.format(beds)] = html(items)
    monkeypatch.setattr(live, "fetch", lambda url, token: ("text/html", pages[url]))
    monkeypatch.setattr(live.Pace, "wait", lambda self: None)
    result = marina.run(tmp_path, set())
    assert result["saved"] == 120
    with closing(Store(tmp_path)) as db:
        for b, lo, hi, n in marina.QUERIES:
            assert (
                db.db.execute(
                    "select count(*) from listings where bedrooms=? and price_aed between ? and ? and community='Dubai Marina' and completion_status='ready'",
                    (b, lo, hi),
                ).fetchone()[0]
                == n
            )
    log = [
        json.loads(line)
        for line in (tmp_path / "raw/listings.jsonl").read_text().splitlines()
    ]
    assert [x["listing_id"] for x in log] == result["listing_ids"]
