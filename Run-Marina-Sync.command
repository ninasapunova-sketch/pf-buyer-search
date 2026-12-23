#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
root="$HOME/Library/Application Support/PF Buyer Experience/Dubai Marina/data"
[[ -f "$root/processed/listings.db" ]] || { echo "Missing database in $root"; exit 1; }
mkdir "$root/.running" || { echo "Check for another active run"; exit 1; }
trap 'rmdir "$root/.running"' EXIT
py=.venv-dubai/bin/python
if [[ ! -x "$py" ]]; then
    py=python3
fi
"$py" -c 'import sys; sys.exit(sys.version_info < (3,11))' || {
    echo "Python 3.11 or newer is required."
    exit 1
}
if ! "$py" -c 'from PIL import Image, features; assert features.check("webp")' 2>/dev/null; then
    echo "Installing Pillow with WebP support..."
    if [[ "$py" == python3 ]]; then
        python3 -m venv .venv-dubai
        py=.venv-dubai/bin/python
    fi
    "$py" -m pip install --no-input --disable-pip-version-check --only-binary=:all: --upgrade 'Pillow>=11.3'
fi
export PYTHONPATH="$PWD/src"
"$py" -m pf_ingest.sync "$@" --root "$root" --marina --reveal
