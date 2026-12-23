import hashlib
import json
import os
import shutil
from pathlib import Path

from .assets import Downloader, assets, decode


class Library(Downloader):
    def __init__(self, root: Path, *args):
        super().__init__(*args)
        self.root = root
        self.index = root / "images/cache"
        self.index.mkdir(parents=True, exist_ok=True)

    def get(self, s: str):
        key = self.index / hashlib.sha256(s.encode()).hexdigest()
        if key.is_file():
            path, mime, digest = json.loads(key.read_text())
            if (self.root / path).is_file():
                data = (self.root / path).read_bytes()
                if hashlib.sha256(data).hexdigest() == digest:
                    return data, mime
        pair = super().get(s)
        if pair:
            data, mime = pair
            decode(data, mime)
            digest = hashlib.sha256(data).hexdigest()
            blob = self.index / digest
            if not blob.exists():
                blob.write_bytes(data)
            key.write_text(json.dumps([str(blob.relative_to(self.root)), mime, digest]))
        return pair

    def render(self, data: bytes, mime: str, folder: Path) -> list[dict]:
        pic = decode(data, mime)
        sha = hashlib.sha256(data).hexdigest()
        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}[mime]
        original = Path("images/original") / folder / f"{sha}.{ext}"
        (self.root / original).parent.mkdir(parents=True, exist_ok=True)
        blob = self.index / sha
        if not blob.exists():
            blob.write_bytes(data)
        if not (self.root / original).exists():
            try:
                os.link(blob, self.root / original)
            except OSError:
                shutil.copyfile(blob, self.root / original)
        paths = []
        for directory, size in (("optimized", 1600), ("thumbnails", 360)):
            path = Path("images") / directory / folder / f"{sha}.webp"
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                copy = pic.copy()
                copy.thumbnail((size, size))
                copy.save(target, "WEBP", quality=82)
            paths.append(str(path))
        return [
            dict(
                local_path=paths[0],
                thumbnail_path=paths[1],
                original_path=str(original),
                width=pic.width,
                height=pic.height,
                sha256=sha,
                mime=mime,
            )
        ]

    def gallery(self, d: dict, event: dict) -> list[dict]:
        if d["data_origin"] == "live_authorized" and d["source"] == "propertyfinder.ae":
            raw = event["attributes"]
            d.update(
                image_urls=raw.get("image_urls") or [],
                cover_image_url=raw.get("cover_image_url"),
                floor_plan_urls=raw.get("floor_plan_urls") or [],
                image_count=raw.get("image_count"),
                image_usage_status="unknown",
                local_image_paths=[],
                image_is_placeholder=None,
                image_source=d["source"] if raw.get("image_urls") else None,
            )
            d["field_provenance"]["detail_fields"] = raw.get("detail_fields", [])
            metadata = []
            for kind, key in (
                ("photo", "image_urls"),
                ("floor_plan", "floor_plan_urls"),
            ):
                for pos, url in enumerate(d[key]):
                    metadata.append(
                        dict(
                            listing_key=d["id"],
                            kind=kind,
                            position=pos,
                            is_cover=kind == "photo" and pos == 0,
                            original_url=url,
                            source=d["source"],
                            usage_status="unknown",
                            placeholder=False,
                        )
                    )
            return metadata + self.illustration(d)
        items = assets(
            d, event["attributes"], Path(d["id"]), self, renderer=self.render
        )
        records = []
        for item in items:
            placeholder = item["placeholder"]
            url = None if placeholder else item["asset_source"]
            records.append(
                dict(
                    listing_key=d["id"],
                    kind=item["kind"],
                    position=item["position"],
                    is_cover=item["kind"] == "photo" and item["position"] == 0,
                    original_url=url,
                    optimized_path=item["local_path"],
                    source="synthetic" if placeholder else d["source"],
                    usage_status="synthetic" if placeholder else "authorized",
                    redistribution_license="CC0-1.0"
                    if placeholder
                    else event["image_rights"],
                    **{
                        k: item[k]
                        for k in (
                            "original_path",
                            "thumbnail_path",
                            "sha256",
                            "width",
                            "height",
                            "license",
                            "attribution",
                            "placeholder",
                        )
                    },
                )
            )
        return records

    def illustration(self, d: dict) -> list[dict]:
        folder = self.root / "illustrations"
        config = folder / "manifest.json"
        if not config.is_file():
            return []
        entry = json.loads(config.read_text()).get((d["property_type"] or "").lower())
        if (
            not entry
            or not entry.get("license")
            or entry.get("type") not in ("licensed", "synthetic")
        ):
            return []
        path = (folder / entry["file"]).resolve()
        if (
            path.parent != folder.resolve()
            or not path.is_file()
            or path.stat().st_size > 5242880
        ):
            return []
        mime = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".png": "image/png",
        }.get(path.suffix.lower())
        if not mime:
            return []
        try:
            info = self.render(path.read_bytes(), mime, Path(d["id"]))[0]
        except (OSError, ValueError):
            return []
        label = "Illustrative " + entry["type"] + " photograph"
        d.update(
            local_image_paths=[info["local_path"]],
            image_is_placeholder=True,
            image_source=label,
        )
        info.pop("mime")
        return [
            dict(
                listing_key=d["id"],
                kind="illustration",
                position=0,
                is_cover=not d["image_urls"],
                original_url=None,
                optimized_path=info.pop("local_path"),
                source=label,
                usage_status=entry["type"],
                license=entry["license"],
                attribution=entry.get("attribution"),
                redistribution_license=None,
                placeholder=True,
                **info,
            )
        ]
