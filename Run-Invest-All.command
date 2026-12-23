#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
root="$HOME/Library/Application Support/PF Buyer Experience/Invest/data"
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
if [[ ! -x .venv-invest/bin/python ]]; then
    python3 -m venv .venv-invest
fi
py=.venv-invest/bin/python
"$py" -m pip install --disable-pip-version-check --quiet .
echo "Saving private results in $root"
trap 'rmdir "$root/.running"; open "$root"' EXIT
caffeinate -i "$py" -u -m pf_ingest.invest_all --root "$root"
