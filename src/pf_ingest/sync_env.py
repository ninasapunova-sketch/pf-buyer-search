"""Resolve the existing local sync credentials without copying them."""

import os
from pathlib import Path

FIELDS = (
    "SUPABASE_URL",
    "SUPABASE_PUBLISHABLE_KEY",
    "SUPABASE_SECRET_KEY",
    "SYNC_READER_EMAIL",
    "SYNC_READER_PASSWORD",
)


def read_env(path):
    values = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = line.partition("=")
        name = name.strip().removeprefix("export ")
        if sep and name in FIELDS:
            value = value.strip()
            if len(value) > 1 and value[0] in ("'", '"') and value.endswith(value[0]):
                value = value[1:-1]
            values[name] = value
    return values


def resolve_env(root, marina, report):
    cwd = Path.cwd()
    local = cwd / ".env"
    if local.is_file() or not marina:
        report["configuration_source"] = "checkout .env"
        return read_env(local)
    if all(os.environ.get(field) for field in FIELDS):
        report["configuration_source"] = "process environment"
        return {field: os.environ[field] for field in FIELDS}
    # A fresh GitHub ZIP omits the ignored .env. Limit recovery to this
    # app's directories and adjacent checkouts with both project markers.
    candidates = [root / ".env"]
    if root.parts[-3:] == ("PF Buyer Experience", "Dubai Marina", "data"):
        candidates.extend([root.parent / ".env", root.parent.parent / ".env"])
    if root.parts[-3:] == ("PF Buyer Experience", "Invest", "data"):
        app = root.parent.parent
        candidates.extend(
            [
                root.parent / ".env",
                app / ".env",
                app / "Dubai Marina/.env",
                app / "Dubai Marina/data/.env",
            ]
        )
    for folder in cwd.parent.glob("pf-buyer-search*"):
        if (
            not folder.is_symlink()
            and (folder / "Run-Sync.command").is_file()
            and (folder / "src/pf_ingest/sync.py").is_file()
        ):
            candidates.append(folder / ".env")
    found = []
    for path in candidates:
        if not path.is_file() or path.is_symlink() or path.stat().st_uid != os.getuid():
            continue
        values = read_env(path)
        if all(values.get(field) for field in FIELDS) and values not in found:
            found.append(values)
    if len(found) == 1:
        report["configuration_source"] = "existing local PF configuration"
        return found[0]
    reason = (
        "Multiple different PF configurations found"
        if found
        else "No complete sync .env found"
    )
    raise ValueError(
        f"{reason}. Expected {local}. Open the launcher in the configured checkout or restore its existing .env. No cloud requests made."
    )
