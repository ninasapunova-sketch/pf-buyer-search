# Dubai residential sale listing ingestion

> **Scope** — This technical reference describes the base ingestion pipeline
> and pilot modes. Use [Scraper requirements](SCRAPER_REQUIREMENTS.md)
> for scenario rules and acceptance tests, and the [README](OPERATIONS.md) for
> current launchers, Invest recovery and private sync. The generic input caps
> and illustration defaults below do not apply to Invest.

The local pilot supplies a prototype catalog across budgets, sizes, home types,
bedroom counts and completion stages. Exclude rentals, commercial property and
non-Dubai records. No representative coverage claim. Product search,
recommendations, embeddings, affordability logic and presentation are out of scope.

## Reproduce on macOS or Linux

Use Python 3.11+, standard sqlite3, Pillow with WebP, Beautiful Soup and pytest.
From the repository root run the following.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pf_ingest collect --mode fixture --limit 50
python -m pf_ingest normalize
python -m pf_ingest export
python -m pytest -q
```

The [README](OPERATIONS.md) includes exact import, live, image and filter examples.

## Collection boundary

collection.py reads fixtures or pre-cleared JSON/CSV and delegates live parsing
to live.py. Check [source assessment](SOURCE_ASSESSMENT.md) and obtain written
authorization before any automated access. No authentication bypass, private
API probing, CAPTCHA evasion, hotlinking or collection of agent information.
Maximum 50 input rows per collection, ten listing requests and 50 optional
image requests per normalization. Sequential requests default to ten seconds
apart, minimum five seconds. Honor stricter quotas with --interval and space
separate invocations manually. No redirects or automatic retries. Denial or
rate limiting halts the affected network stage.

Append one JSON object per observation to data/raw/listings.jsonl. Include
source, listing_id, source_url, UTC collected_at, data_origin, operator grants
and attributes in original input units and types. Preserve all reviewed
fields, including payment plans, service charges, verification and amenities.
Use --allow-field NAME for each additional permitted source attribute.
Unreviewed keys are dropped. Keep source URLs clean and screen nested values
and free text before ingestion. Never archive HTML or complete API envelopes.
Do not edit, reorder or truncate the log.

## Normalization and storage contract

pipeline.py reads new JSONL bytes. normalize.py validates and standardizes
each observation. storage.py implements offset, save, reject and eligible.
A future PostgreSQL adapter can implement these methods and replace Store
at the CLI boundary without changing source adapters. See [DDL](src/pf_ingest/schema.sql).
SQLite lives at data/processed/listings.db and contains three tables.

- listings uses SHA-256 of source, identity type and source listing ID
  (canonical URL fallback) as id. The original listing_id stays nullable.
  Different listings for one home remain separate. Use consistent source names
  and identifiers across batches. Each valid observation replaces the current
  snapshot, including permissions and gallery. Preserve first_seen and set
  last_seen to the latest processed collection timestamp. Supply complete rows.
- images links listing_key to id. Each kind and zero-based position is unique.
  Store original URL, SHA-256, original dimensions, relative paths, source,
  permissions, attribution, placeholder and cover flags. No binary payloads.
- checkpoint tracks a byte offset in the same transaction as each upsert and
  gallery replacement. Rejected rows remain in raw history. A rejected update
  with matching identity suspends export eligibility. Recollect corrected rows.

The record JSON retains the [canonical fields](src/pf_ingest/normalize.py)
alongside typed indexed columns. Require source, identity, residential category,
sale transaction and Dubai emirate. Keep title, community, subcommunity,
building_or_project, property_type, furnishing, amenities, optional approved
description and coordinates, listed_at, updated_at and partial ISO handover_date.
Prices are positive AED, areas positive square feet. Preserve area_sqm in
field_provenance on conversion. Bedrooms and bathrooms are nonnegative integers.
Explicit studio maps to zero. Keep null for missing scalars, empty arrays for
missing galleries or amenities, and ready, off_plan or unknown for completion.
Never infer readiness from advertising. Keep raw supplemental attributes for
later analytics. No vectors, search services or inferred personal profiles.

## Media and export

media.py shares assets.py validation. Accept static PNG, JPEG or WebP with
matching MIME and signature, up to 5 MiB, 16 MP and 8192 pixels per side.
Use an eight-second socket timeout. Cache stable URLs and deduplicate bytes
by SHA-256. Different URLs may need one fetch each to discover identical
content. Use versioned URLs for changed files. data/images/original/<id>
holds unchanged bytes. optimized and thumbnails use the same stable ID
under data/images, preserve proportions and strip metadata. Keep the first
usable photo as cover and up to five additional photos. Store plans separately.
A missing gallery uses original CC0 artwork. No invented floor plans.

export.py selects all eligible rows by default. Combine --location (exact
emirate, community, subcommunity or project), --property-type, inclusive
--min-price and --max-price, --bedrooms, --status and --limit. Order by
stable id. Only explicit operator redistribution grants or synthetic fixtures
qualify. Check listing and media grants separately. Drop unavailable media
and recompute cover, thumbnail and relative gallery paths. No remote image
references or private file paths in public records.

Replace data/export as a unit with listings.json, listings.csv, images/,
manifest.json and quality_report.md. Dataset version hashes JSON and image
content. Collection date is the latest included observation or null. Report
schema version, origin and source counts, missingness and placeholder share
by count. No export timestamp is injected. Never publish automatically.
Keep generated artifacts outside Git. Back up local files separately and
apply license-specific retention and deletion rules manually.

## Dubai HTML pilot override

The next PF HTML pilot supersedes the general volume and fallback defaults.
Target five unique IDs at most. The default pilot requests the first results
page only. Validate storage and back up existing SQLite and JSONL before
network access. Persist discovery before any opt-in enrichment. Record
request stage, safe URL, timestamp and response status in logs/requests.jsonl.
Require explicit initialization of missing databases. Support offline JSONL
replay. Detail mode may also use stored PF URLs. Validate the numeric detail ID before merging nonempty fields.
Retain previous facts and first_seen. Record refreshed keys in detail_fields.
Publicly displayed location coordinates, description and ordered image
metadata require separate operator opt-ins. Do not use marketing text as a
completion or handover signal. Keep absent fields unknown. URL-only images
have no paths. Only optional local illustrative photos replace missing photos
for this pilot. See README for commands and completeness.md definitions.

## Dubai Marina selection

The separate Run-Marina command replaces the five-record bound only for
this cohort. Apply the six inclusive quotas in the README to ready Dubai
Marina apartments for sale in AED. Traverse the linked two- and three-bedroom
category pages, combine matches by ID and sort locally by listed_at. Only
persist the selected records, at most 120 per run. Continue past shortfalls.
Keep the original Dubai and private photo launchers at their existing caps.

## Marina photo pass

Run-Marina-Photos.command reads only the latest completed Marina report and
matching private database. Select at most three eligible photo references
per ID, including the cover. Keep stored metadata for unselected references.
Cap at 120 IDs. Never fall back to a wider catalog. Reuse the private photo
storage, pacing, HTTP stop conditions and exclusion from public export.
