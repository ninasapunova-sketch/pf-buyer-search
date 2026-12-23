# Catalog ingestion

[Requirements](REQUIREMENTS.md) · [Operator guide](../../OPERATIONS.md) · [Record format](../../SCRAPER_SPEC.md)

From the repository root on Python 3.11+ run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python -m pf_ingest --help
```

Use the offline fixtures first. The root pyproject.toml declares dependencies. The macOS launchers handle collection, photo preparation and private sync separately. Check source rights and target project before any live run. No collection is needed for the mobile app.
