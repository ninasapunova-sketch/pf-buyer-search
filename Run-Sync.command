#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
root="$HOME/Library/Application Support/PF Buyer Experience/Dubai/data"
[[ -f "$root/processed/listings.db" ]] || { echo "Missing database in $root"; exit 1; }
mkdir "$root/.running" || { echo "Check for another active run"; exit 1; }
trap 'rmdir "$root/.running"' EXIT
python3 -c 'import sys; sys.exit(sys.version_info < (3,11))' || { echo "Install Python 3.11+"; exit 1; }
[[ -x .venv-dubai/bin/python ]] || python3 -m venv .venv-dubai
py=.venv-dubai/bin/python
"$py" -m pip install --disable-pip-version-check --quiet .
"$py" -m pf_ingest.sync --root "$root" "$@"
open "$root"
