import hashlib
import io
import ipaddress
import socket
import time
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageOps

from .live import Pace
from .normalize import array, number

FIX = Path(__file__).parent / "fixtures"
MAX = 5 * 1024 * 1024


class Downloader:
    def __init__(self, host: str | None, pace: Pace | None = None):
        self.pace = pace
        self.host = host
        self.cache = {}
        self.remaining = 50
        self.last = 0.0

    def get(self, s: str) -> tuple[bytes, str] | None:
        if s in self.cache:
            return self.cache[s]
        u = urlsplit(s)
        if (
            not self.host
            or not self.remaining
            or u.scheme != "https"
            or u.netloc != self.host
            or u.hostname != self.host
        ):
            return None
        if any(
            self.host == h or self.host.endswith("." + h)
            for h in ("propertyfinder.ae", "propertyfinder.com")
        ):
            return None
        self.remaining -= 1
        self.cache[s] = None
        if self.pace:
            self.pace.wait()
        else:
            time.sleep(max(0, self.last + 2 - time.monotonic()))
        self.last = time.monotonic()
        conn = HTTPSConnection(self.host, timeout=8)
        try:
            if not all(
                ipaddress.ip_address(a[4][0]).is_global
                for a in socket.getaddrinfo(self.host, 443)
            ):
                return None
            conn.request("GET", u.path or "/")
            res = conn.getresponse()
            if res.status in (401, 403, 429):
                self.remaining = 0
            if res.status == 200:
                data = res.read(MAX + 1)
                if len(data) <= MAX:
                    self.cache[s] = (data, res.headers.get_content_type())
        finally:
            conn.close()
        return self.cache[s]


def decode(data: bytes, mime: str) -> Image.Image:
    with Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
        if (
            Image.MIME.get(im.format) != mime
            or im.width * im.height > 16000000
            or max(im.size) > 8192
            or getattr(im, "is_animated", False)
        ):
            raise ValueError("image")
        pic = ImageOps.exif_transpose(im).convert("RGB")
        pic.info.clear()
    return pic


def render(data: bytes, mime: str, out: Path) -> list[dict]:
    pic = decode(data, mime)
    digest = hashlib.sha256(repr(pic.size).encode() + pic.tobytes()).hexdigest()
    result = []
    for width in (0, 640, 320):
        path = Path("assets") / f"{digest}-{width}.png"
        copy = pic.copy()
        if width:
            copy.thumbnail((width, width))
        if not (out / path).exists():
            copy.save(out / path)
        result.append(dict(local_path=str(path), width=copy.width, height=copy.height))
    return result


def assets(
    d: dict, r: dict, out: Path, client: Downloader, *, renderer=render
) -> list[dict]:
    fake = d["data_origin"] == "synthetic"
    status = r.get("image_usage_status")
    allowed = (
        status == "authorized"
        and isinstance(r.get("license"), str)
        and r["license"].strip()
    )
    d.update(
        image_usage_status="synthetic"
        if fake
        else "authorized"
        if allowed
        else "restricted"
        if status == "restricted"
        else "unknown",
        image_urls=[],
        floor_plan_urls=[],
        local_image_paths=[],
        image_is_placeholder=True,
    )
    records = []

    def add(name: str, kind: str, placeholder: bool) -> bool:
        try:
            pair = (
                ((FIX / name).read_bytes(), "image/png")
                if placeholder
                else client.get(name)
            )
            if not pair:
                return False
            versions = renderer(*pair, out)
        except (
            OSError,
            ValueError,
            HTTPException,
            Image.DecompressionBombError,
            SyntaxError,
        ):
            return False
        path = versions[0]["local_path"]
        if any(a["local_path"] == path and a["kind"] == kind for a in records):
            return False
        records.append(
            dict(
                source=d["source"],
                listing_id=d["listing_id"],
                source_url=d["source_url"],
                kind=kind,
                position=sum(a["kind"] == kind for a in records),
                asset_source=name,
                license="CC0-1.0" if placeholder else r["license"],
                attribution="PF prototype contributors"
                if placeholder
                else r.get("attribution"),
                placeholder=placeholder,
                **versions[0],
                thumbnails=versions[1:],
            )
        )
        if kind == "photo":
            d["local_image_paths"].append(path)
        return True

    if fake:
        for name in array(r.get("gallery"))[:6]:
            if name in ("sun.png", "night.png"):
                add(name, "photo", True)
        d.update(image_source="synthetic", image_count=len(records))
    elif allowed:

        def clean(items: list) -> list[str]:
            return [
                s
                for s in items
                if isinstance(s, str)
                and s.startswith("https://")
                and urlsplit(s).hostname
                and not any(c in s for c in "?#@\\ \r\n\t")
            ]

        photos = (
            clean(
                list(
                    dict.fromkeys(
                        [r.get("cover_image_url")] + array(r.get("image_urls"))
                    )
                )
            )
            if isinstance(r.get("cover_image_url"), (str, type(None)))
            else []
        )
        plans = clean(array(r.get("floor_plan_urls")))[:5]
        count = number(
            None if r.get("image_count") == "" else r.get("image_count"), "image_count"
        )
        if count is not None and (not count.is_integer() or count < len(photos)):
            raise ValueError("image_count")
        d.update(
            image_source=d["source"],
            image_count=int(count) if count is not None else len(photos) or None,
            image_urls=photos[:6],
            floor_plan_urls=plans,
            cover_image_url=next(iter(photos), None),
        )
        for s in photos[:6]:
            if add(s, "photo", False) and d["image_is_placeholder"]:
                d.update(cover_image_url=s, image_is_placeholder=False)
        for s in plans:
            add(s, "floor_plan", False)
    if not d["local_image_paths"]:
        add("sun.png", "photo", True)
    return records
