"""Explicitly authorized, sequential listing collection."""

import json
import re
import time
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from .propertyfinder import fields, props, protect

DUBAI = "https://www.propertyfinder.ae/en/buy/dubai/properties-for-sale.html"
MAX_BYTES = 8 * 1024 * 1024


class Pace:
    def __init__(self, seconds: int = 10):
        if not 5 <= seconds <= 86400:
            raise ValueError("interval must be 5–86400 seconds")
        self.seconds = seconds
        self.next_at = 0.0
        self.requests = 0

    def wait(self) -> None:
        while (delay := self.next_at - time.monotonic()) > 0:
            time.sleep(delay)
        self.next_at = time.monotonic() + self.seconds
        self.requests += 1


class ResponseError(ValueError):
    def __init__(self, status: int, hint: str = ""):
        self.status = status
        super().__init__(f"collection stopped on HTTP {status}{hint}")


class Gone(ResponseError):
    """A previously discovered listing no longer exists."""


def fetch(url: str, token: str | None) -> tuple[str, bytes]:
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.netloc != u.hostname or u.fragment:
        raise ValueError("use an HTTPS source without credentials, fragment or port")
    headers = {
        "User-Agent": "PFBuyerPilot/0.2",
        "Accept": "text/html, application/json",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    conn = HTTPSConnection(u.hostname, timeout=15)
    try:
        conn.request(
            "GET", (u.path or "/") + ("?" + u.query if u.query else ""), headers=headers
        )
        res = conn.getresponse()
        if res.status in (404, 410):
            raise Gone(res.status)
        if res.status != 200:
            retry = res.getheader("Retry-After")
            hint = f"; Retry-After: {retry}" if retry else ""
            raise ResponseError(res.status, hint)
        data = res.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("oversized page")
        return res.headers.get_content_type(), data
    except HTTPException as exc:
        raise ValueError("listing request failed") from exc
    finally:
        conn.close()


def cards(body: bytes) -> tuple[list[dict], str | None]:
    doc = BeautifulSoup(body, "html.parser")
    entries = (props(doc).get("searchResult") or {}).get("listings") or []
    indexed = {
        str(x["property"]["id"]): x["property"]
        for x in entries
        if (x.get("property") or {}).get("id")
    }
    rows = []
    for card in doc.select(
        '[data-testid="property-card"], article[data-testid^="property-card-"]'
    ):
        link = card.select_one('a[href*="/en/plp/buy/"]') or card.find_parent(
            "a", href=True
        )
        if not link:
            continue
        u = urlsplit(urljoin(DUBAI, link["href"]))
        match = re.fullmatch(
            r"/en/plp/buy/([^/]+)-for-sale-dubai-.+-(\d+)\.html", u.path
        )
        if not match or u.netloc != "www.propertyfinder.ae":
            continue

        def field(name: str) -> str:
            tag = card.select_one(
                f'[data-testid="property-card-{name}"],[data-testid="property-card-spec-{name}"]'
            )
            return tag.get_text(" ", strip=True) if tag else ""

        def amount(value: str, pattern: str) -> str | None:
            m = re.fullmatch(pattern, value.replace(",", ""), re.I)
            return m[1] if m else None

        beds = field("bedroom") or field("bedrooms")
        rows.append(
            dict(
                source="propertyfinder.ae",
                source_url="https://www.propertyfinder.ae" + u.path,
                listing_id=match[2],
                category="residential",
                transaction_type="sale",
                emirate="Dubai",
                property_type=match[1].replace("-", " "),
                title=field("title"),
                price_aed=amount(
                    field("price"), r"(?:AED\s*)?(\d+(?:\.\d+)?)\s*(?:AED)?"
                ),
                area_sqft=amount(
                    field("area") or field("size"),
                    r"(?:Area:\s*)?(\d+(?:\.\d+)?)\s*(?:sq\.?\s*ft|ft²)",
                ),
                bedrooms=amount(beds, r"(studio|\d+)(?:\s*beds?)?"),
                bathrooms=amount(
                    field("bathroom") or field("bathrooms"), r"(\d+)(?:\s*baths?)?"
                ),
            )
        )
        if match[2] in indexed:
            try:
                rows[-1].update(fields(indexed[match[2]]))
            except ValueError:
                rows.pop()
    if not rows:
        raise ValueError("no recognizable Dubai sale cards; check markup or access")
    nxt = doc.select_one('[rel~="next"][href], a[data-testid="pagination-next"][href]')
    return rows, nxt["href"] if nxt else None


def collect(
    start: str, limit: int, pace: Pace, token: str | None = None, *, allowed=()
) -> list:
    initial = urlsplit(start)
    html = start == DUBAI
    if html:
        limit = min(limit, 5)
    if html and token:
        raise ValueError("tokens are for JSON feeds only")
    page = start
    seen = set()
    rows = []
    while len(seen) < 10:
        u = urlsplit(page)
        if (u.scheme, u.netloc, u.path) != (
            initial.scheme,
            initial.netloc,
            initial.path,
        ):
            raise ValueError("pagination left authorized endpoint")
        if html and u.query and not re.fullmatch(r"page=[1-9]\d*", u.query):
            raise ValueError("unexpected pagination")
        if page in seen:
            break
        seen.add(page)
        pace.wait()
        mime, body = fetch(page, token)
        if html and mime == "text/html":
            batch, nxt = cards(body)
        elif not html and mime == "application/json":
            obj = json.loads(body)
            batch, nxt = (
                (obj.get("items"), obj.get("next"))
                if isinstance(obj, dict)
                else (obj, None)
            )
            if not isinstance(batch, list):
                raise ValueError("expected JSON array or items")
        else:
            raise ValueError("unexpected response type")
        if html:
            ids = {r["listing_id"] for r in rows}
            for r in batch:
                if r["listing_id"] not in ids:
                    rows.append(protect(r, set(allowed)))
                    ids.add(r["listing_id"])
                if len(rows) >= limit:
                    break
        else:
            rows.extend(batch[: limit - len(rows)])
        if not batch or not nxt or len(rows) >= limit:
            break
        if not isinstance(nxt, str):
            raise ValueError("invalid next URL")
        page = urljoin(page, nxt)
    return rows
