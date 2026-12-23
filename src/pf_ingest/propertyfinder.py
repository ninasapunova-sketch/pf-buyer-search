"""Read only the property projection embedded in the delivered HTML."""

import json
import re
from datetime import date

from bs4 import BeautifulSoup


def props(doc: BeautifulSoup) -> dict:
    tag = doc.select_one("script#__NEXT_DATA__")
    if not tag:
        return {}
    try:
        return json.loads(tag.string or "{}")["props"]["pageProps"]
    except (ValueError, KeyError, TypeError):
        return {}


def counts(v: object) -> int | None:
    s = str(v).lower()
    if s == "studio":
        return 0
    return int(s) if s.isdecimal() else None


def links(items: list | None, keys: list[str]) -> list[str]:
    result = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        for k in keys:
            url = item.get(k)
            if not isinstance(url, str):
                continue
            if re.fullmatch(
                r"https://(?:[A-Za-z0-9-]+\.)+propertyfinder\.ae/[\w./%-]+(?:\?v=[\w-]+)?",
                url,
            ):
                result.append(url)
                break
    return list(dict.fromkeys(result))


def fields(a: dict) -> dict:
    price = a.get("price") or {}
    size = a.get("size") or {}
    loc = a.get("location") or {}
    coords = loc.get("coordinates") or {}
    tree = {
        x["type"]: x.get("name")
        for x in [*(a.get("location_tree") or []), loc]
        if x.get("type")
    }
    if (
        tree.get("CITY") not in (None, "Dubai")
        or a.get("offering_type") not in (None, "Residential for Sale")
        or price.get("period") not in (None, "sell")
    ):
        raise ValueError("out of scope property")
    photos = a.get("images") or []
    if isinstance(photos, dict):
        photos = photos.get("property")
    urls = links(photos, ["full", "medium", "small"])
    plans = links(a.get("floor_plans"), ["image_url"])
    names = a.get("amenity_names") or [
        i["name"]
        for i in a.get("amenities") or []
        if isinstance(i, dict) and i.get("name")
    ]
    status = {
        "completed": "ready",
        "ready": "ready",
        "off_plan": "off_plan",
        "off-plan": "off_plan",
    }.get(a.get("completion_status"))
    handover = a.get("handover_date") or (a.get("project") or {}).get("handover_date")
    if handover:
        handover = str(handover).split("T")[0]
        try:
            date.fromisoformat(handover + "-01" * (2 - handover.count("-")))
        except ValueError:
            handover = None
    out = dict(
        property_type=a.get("property_type"),
        title=a.get("title"),
        description=a.get("description"),
        community=tree.get("COMMUNITY"),
        subcommunity=tree.get("SUBCOMMUNITY"),
        building_or_project=tree.get("TOWER")
        or tree.get("BUILDING")
        or tree.get("PROJECT"),
        latitude=coords.get("lat"),
        longitude=coords.get("lon"),
        bedrooms=counts(a.get("bedrooms")),
        bathrooms=counts(a.get("bathrooms")),
        area_sqft=size.get("value") if size.get("unit") == "sqft" else None,
        price_aed=price.get("value")
        if price.get("currency") == "AED" and not price.get("is_hidden")
        else None,
        completion_status=status,
        handover_date=handover,
        furnishing={
            "YES": "furnished",
            "NO": "unfurnished",
            "PARTLY": "partly furnished",
            "PARTIALLY": "partly furnished",
        }.get(a.get("furnished")),
        amenities=names,
        listed_at=a.get("listed_date"),
        updated_at=a.get("last_refreshed_at"),
        image_urls=urls,
        cover_image_url=next(iter(urls), None),
        floor_plan_urls=plans,
        image_count=a.get("images_count"),
    )
    return {k: v for k, v in out.items() if v not in (None, "", [])}


def detail(body: bytes, identity: str) -> dict:
    p = props(BeautifulSoup(body, "html.parser"))
    a = (p.get("propertyResult") or {}).get("property") or {}
    if not a:
        raise ValueError("unrecognized detail page or access challenge")
    if str(a.get("id")) != identity:
        raise ValueError("detail ID mismatch")
    if p.get("isAvailable") is False or a.get("is_available") is False:
        return {}
    return fields(a)


def protect(row: dict, allowed: set) -> dict:
    for k in (
        "description",
        "latitude",
        "longitude",
        "image_urls",
        "cover_image_url",
        "floor_plan_urls",
        "image_count",
    ):
        if k not in allowed:
            row.pop(k, None)
    for k in ("description", "title"):
        if row.get(k):
            text = BeautifulSoup(row[k], "html.parser").get_text("\n", strip=True)
            row[k] = "\n".join(
                line
                for line in text.splitlines()
                if not re.search(
                    r"@|https?://|(?:\d[\s().+-]*){8}|\b(?:contact|call|whatsapp|agent|broker|email)\b",
                    line,
                    re.I,
                )
            )
    return row
