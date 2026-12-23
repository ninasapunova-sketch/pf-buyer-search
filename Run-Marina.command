#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
root="$HOME/Library/Application Support/PF Buyer Experience/Dubai Marina/data"
mkdir -p "$root"
if ! mkdir "$root/.running" 2>/dev/null; then
    echo "Another run may be active. Check $root/.running before restarting."
    exit 1
fi
trap 'rmdir "$root/.running"' EXIT
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3,11))'; then
    echo "Install Python 3.11 or newer from python.org and run again."
    exit 1
fi
if [[ ! -x .venv-dubai/bin/python ]]; then
    python3 -m venv .venv-dubai
fi
py=.venv-dubai/bin/python
"$py" -m pip install --disable-pip-version-check --quiet .
echo "Saving private results in $root"
echo "Dubai Marina search only. Up to 120 unique ready apartments. No detail or image downloads."
echo "Only enable fields covered by your permission for private storage."
options=()
for field in image-metadata description coordinates; do
    read -r -p "Store $field? [y/N] " answer || answer=n
    case "$answer" in y|Y|yes|YES) options+=("--$field");; esac
done
"$py" -m pf_ingest.marina --root "$root" --interval 10 ${options[@]+"${options[@]}"}
open "$root"
