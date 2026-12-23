import json
import math
import re
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

FIELDS = [
    "listing_id",
    "source",
    "source_url",
    "collected_at",
    "data_origin",
    "title",
    "property_type",
    "transaction_type",
    "emirate",
    "community",
    "subcommunity",
    "building_or_project",
    "price_aed",
    "bedrooms",
    "bathrooms",
    "area_sqft",
    "completion_status",
    "handover_date",
    "furnishing",
    "amenities",
    "latitude",
    "longitude",
    "description",
    "listed_at",
    "updated_at",
    "field_provenance",
    "schema_version",
    "cover_image_url",
    "image_urls",
    "image_count",
    "floor_plan_urls",
    "image_source",
    "image_usage_status",
    "local_image_paths",
    "image_is_placeholder",
]


def array(x: object) -> list[str]:
    if not x:
        return []
    if isinstance(x, str):
        x = json.loads(x)
    if not isinstance(x, list) or any(not isinstance(i, str) for i in x):
        raise ValueError("array")
    return list(dict.fromkeys(i.strip() for i in x if i.strip()))


def url(x: str) -> str:
    u = urlsplit(x)
    if (
        u.scheme not in ("http", "https")
        or not u.hostname
        or u.username is not None
        or re.search(r"\s", x)
    ):
        raise ValueError("url")
    q = sorted(
        (k, v)
        for k, v in parse_qsl(u.query)
        if not k.lower().startswith("utm_") and k != "fbclid"
    )
    return urlunsplit(
        (u.scheme, u.netloc.lower(), u.path.rstrip("/"), urlencode(q), "")
    )


def number(x: object, key: str) -> float | None:
    if x is None:
        return None
    try:
        if isinstance(x, bool):
            raise ValueError
        n = float(x)
        if not math.isfinite(n):
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError(key)
    return n


def normalize(raw: dict, origin: str, now: str) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("row")
    r = {k: (v.strip() or None if isinstance(v, str) else v) for k, v in raw.items()}

    def lower(k: str) -> str:
        return str(r.get(k) or "").lower()

    if lower("transaction_type") != "sale" or lower("emirate") != "dubai":
        raise ValueError("scope")
    if lower("category") != "residential" or re.search(
        "office|commercial|warehouse|retail|shop|showroom|industrial|factory",
        lower("property_type"),
    ):
        raise ValueError("category")
    d = dict.fromkeys(FIELDS)
    for k in [
        "source",
        "title",
        "property_type",
        "community",
        "subcommunity",
        "building_or_project",
        "furnishing",
        "listed_at",
        "updated_at",
        "handover_date",
    ]:
        if r.get(k) is not None and not isinstance(r[k], str):
            raise ValueError(k)
        d[k] = r.get(k)
    if not d["source"]:
        raise ValueError("source")
    if r.get("source_url"):
        d["source_url"] = url(str(r["source_url"]))
    if r.get("listing_id") is not None:
        if type(r["listing_id"]) not in (int, str):
            raise ValueError("listing_id")
        d["listing_id"] = str(r["listing_id"])
    if not (d["listing_id"] or d["source_url"]):
        raise ValueError("identity")
    if d["handover_date"]:
        h = d["handover_date"]
        if not re.fullmatch(r"\d{4}(-\d\d(-\d\d)?)?", h):
            raise ValueError("handover_date")
        date.fromisoformat(h + "-01" * (2 - h.count("-")))
    d.update(
        transaction_type="sale",
        emirate="Dubai",
        data_origin=origin,
        collected_at=now,
        schema_version="0.2",
        amenities=array(r.get("amenities")),
    )
    status = lower("completion_status").replace("-", "_").replace(" ", "_")
    d["completion_status"] = status if status in ("ready", "off_plan") else "unknown"
    p = {
        "source_fields": [
            k
            for k in d
            if k in r
            and d[k] is not None
            and k not in ("data_origin", "collected_at", "schema_version")
        ],
        "derived": [
            "data_origin",
            "collected_at",
            "schema_version",
            "local_image_paths",
            "image_is_placeholder",
        ],
    }
    for k in ("price_aed", "area_sqft", "bedrooms", "bathrooms"):
        x = r.get(k)
        if k == "bedrooms" and lower(k) == "studio":
            x = 0
        if k == "area_sqft" and x is None and r.get("area_sqm") is not None:
            x = round(number(r["area_sqm"], k) * 10.76391041671, 2)
            p[k] = {"area_sqm": r["area_sqm"]}
        elif x is not None:
            p["source_fields"].append(k)
        n = number(x, k)
        if n is None:
            continue
        if k in ("bedrooms", "bathrooms"):
            if n < 0 or not n.is_integer():
                raise ValueError(k)
            n = int(n)
        elif n <= 0:
            raise ValueError(k)
        d[k] = n
    d["field_provenance"] = p
    return d
