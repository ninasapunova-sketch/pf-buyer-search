# Property Finder inventory scraper requirements

- **Product** — Private Dubai buyer experience research catalog
- **Primary operator** — A Mac user who downloads a GitHub ZIP and runs a launcher in Finder
- **Delivery** — Python CLI, macOS launchers, local catalog, optional private Supabase sync, separate offline export, reports and automated tests

See [operations](OPERATIONS.md) for commands and [the ingestion format](SCRAPER_SPEC.md) for field definitions. Scenario rules below take precedence.

## 1. Outcome and boundaries

An operator must be able to collect a reproducible selection of real sale listings, inspect gaps, resume interrupted work and make permitted content available to an authenticated prototype. The primary Invest workflow must complete from one double-click after initial setup. It must survive replacing the entire code folder.

- Collect Dubai residential properties for purchase only. Exclude rentals, commercial inventory, other emirates, historical sales transactions and contact profiles.
- Keep the general catalog open to all budgets, sizes, bedroom counts and completion stages. Apply narrower filters only in named scenarios.
- Keep local persistence usable without any cloud account. Use the existing private Supabase project for sync. Introduce no additional paid services.
- Do not build or deploy a frontend, recommendations, search UI, embeddings, market estimates, affordability calculations or matching algorithms. Retain the fields those features will need.
- Treat the sample as inventory observed during a scan. Never describe it as exhaustive market coverage or a historical transaction dataset.

## 2. Operator contract

Support macOS, Python 3.11+, SQLite, Beautiful Soup, Pillow with WebP support and pytest. Launchers must resolve their own directory, quote paths with spaces, use an isolated environment, install dependencies, display the absolute data path and return a nonzero exit status on failure. Use private file permissions, one writer per root and one cloud publisher at a time. Show live stage, page, group, listing, photo and sync progress. Open the results folder on completion.

| Scenario | Local folder under PF Buyer Experience | Entry points in execution order |
|---|---|---|
| Dubai validation | Dubai/data | Run-Dubai.command, Run-Photos.command, Run-Sync.command |
| Dubai Marina | Dubai Marina/data | Run-Marina.command, Run-Marina-Photos.command, Run-Marina-Sync.command |
| Invest | Invest/data | Run-Invest-All.command |
| Invest individual stages | Same Invest root | Run-Invest.command, Run-Invest-Photos.command, Run-Invest-Sync.command |

The application directory is `~/Library/Application Support/PF Buyer Experience/`. Keep data, checkpoints, backups and private configuration outside the checkout. Never depend on a cloud coding session for persistence. A new ZIP must reuse the same scenario folder. No automatic migration between scenarios.

### First run and subsequent runs

1. Validate dependencies, writable paths and configuration. For combined Invest, check the intended Supabase project, reader, private bucket and baseline inventory **before** making live source requests. A missing credential must identify the lookup location without printing its value.
2. If a completed Invest manifest exists, use its IDs and display its timestamp. Otherwise resume saved pages or start the full four-group scan. No five-record gate for Invest.
3. Finish ranking before publishing. Process selected listings in batches of ten including a final partial batch. Download photos, sync and verify each batch. Keep the Mac awake during the combined command.
4. Relaunching must reuse saved pages, local image files and committed cloud rows. An explicit fresh Invest collection replaces the selection only after success. Never silently use an old selection as the result of a failed refresh.
5. Keep the independent stages usable for offline inspection, repair or a later sync. A photo-only run must never discover new listings.

## 3. Scenario configuration and selection

Store scenarios as named configuration separate from parsing and persistence. Define source route, area, bedrooms, inclusive AED bounds, quota and photo limit. Adding a community must not require a second scraper. Validate invalid ranges, overlapping groups and duplicate membership before publication.

**Shared Marina and Invest filters** — Buy, Dubai, residential apartment, explicitly ready, AED, newest first. Furnishing, amenities, size, bathrooms and every unspecified filter are unrestricted. Studio means exactly zero bedrooms. Unknown bedroom count is ineligible.

| Scenario | Community | Bedrooms | Min AED | Max AED | Target |
|---|---|---:|---:|---:|---:|
| Marina | Dubai Marina | 3 | 2,000,000 | 2,300,000 | 20 |
| Marina | Dubai Marina | 2 | 2,000,000 | 2,300,000 | 50 |
| Marina | Dubai Marina | 3 | 2,300,001 | 2,530,000 | 15 |
| Marina | Dubai Marina | 2 | 2,300,001 | 2,530,000 | 10 |
| Marina | Dubai Marina | 3 | 1,800,000 | 1,999,999 | 10 |
| Marina | Dubai Marina | 2 | 1,800,000 | 1,999,999 | 15 |
| Invest | Jumeirah Village Circle | 0 | 400,000 | 900,000 | 60 |
| Invest | Jumeirah Village Circle | 1 | 650,000 | 1,400,000 | 60 |
| Invest | Arjan | 0 | 400,000 | 900,000 | 30 |
| Invest | Arjan | 1 | 650,000 | 1,400,000 | 30 |

- Maximums are **120 unique Marina listings and 360 photos**, **180 unique Invest listings and 540 photos**. The Dubai validation sample targets five unique listings. Preserve older larger catalogs.
- Scan each distinct bedroom/community category once. Validate the returned property independently of the URL. Require an available listing, consistent numeric source ID and canonical Dubai apartment purchase URL, visible in-range price and explicit sale, apartment, community and completion evidence. Reject conflicting values.
- Source order may include promotions. Rank all scanned candidates by source listing timestamp descending in UTC, missing or invalid dates last, then source ID descending as a deterministic tie-breaker. Deduplicate by source and listing ID before applying quotas. Keep separate advertisements for the same home separate.
- Take the newest available matches up to each quota. Do not widen filters or transfer unused slots. Count every ID once per selection. A selection manifest must include group rules, pages scanned, available unique matches, saved IDs, shortfall, truncation, completion time and total requests. Validate IDs against SQLite before downstream stages.

## 4. Source access, extraction and failure policy

Only automate authorized sources and paths. Respect applicable terms, robots rules, access denials and stricter source limits. Use verified HTTPS, a descriptive user agent, bounded timeouts and response sizes, approved hosts and expected content types. Never bypass challenges, probe private endpoints, rotate identities or disable TLS verification.

Use sequential requests at least ten seconds apart for live scenario launchers. Share one clock across Invest collection and downloads. Avoid parallel fetches, automatic retries and redirect following. Never issue a request solely to fill a quota after a denial.

**Discovery.** Read permitted public sale category HTML and the embedded property records delivered with it, including the searchResult projection in __NEXT_DATA__. Handle multiple card formats, skip ads, validate page metadata and follow only the exact linked next page on the same category and host. Use page numbers only where permitted. Apply filters locally. Do not stop when the first quota appears full.

**Optional enrichment.** Reuse saved IDs and URLs. For the Dubai pilot only, fetch permitted detail pages when needed, verify the returned ID and record field provenance. Preserve valid stored values when enrichment fails. Marina and Invest use search records without a mandatory detail pass. Support vetted JSON or CSV imports when access is unavailable. Never fabricate missing attributes.

| Event | Required response |
|---|---|
| 401, 403, 429, access challenge, TLS failure or unexpected redirect | Halt the affected run, retain progress and record the failure, including Retry-After when present. Resume only when permitted. |
| First search page 404 or 410 | Fail visibly. Never report an empty market. |
| Linked later Invest page 404 or 410 | End that group, retain earlier matches, mark truncated, record attempted URL, status, advertised total and scanned count. Continue remaining groups and downstream stages. |
| Invest reaches 200 pages with more linked | Stop that category, flag truncation and rank only scanned results. Marina stops on incomplete pagination. |
| Wrong page, malformed payload, unexpected schema or missing required next link | Fail with stage and page. Keep the prior successful selection intact. |
| Individual photo 404 or 410, corrupt or oversized image | Record unavailable or invalid and continue where safe. Never substitute a synthetic Invest image. |
| Interrupted run or cloud failure | Keep successful work. Persist a failure report and allow replay without duplicate records or destructive cleanup. |

Log UTC timestamp, stage, safe URL, page or photo position, listing ID where applicable, HTTP status or transport error and outcome in logs/requests.jsonl. Strip secrets, signed query values and fragments. Retain a non-sensitive page number in the stage even when stripping query strings.

## 5. Data contract and persistence

Keep source adapters, collection, normalization, storage, media, export and sync separate. Provide storage operations for checkpoint lookup, upsert, rejection and eligible reads so a future PostgreSQL adapter can replace SQLite without changing collection.

All paths below are relative to the scenario data root.

| Path | Contract |
|---|---|
| raw/listings.jsonl | Append one UTF-8 JSON object per retained observation. Include source, source URL, source ID, UTC collected_at, origin, permissions and all permitted reviewed attributes in original units and types. Never archive whole pages, credentials or agent records. |
| processed/listings.db | SQLite master with listings, images and checkpoint tables. No image binaries. |
| invest-progress/ | Atomic per-category, per-page parsed results including continuation state. Resume only compatible scans. Clear completed checkpoints after committing the successful selection. |
| backups/ | Timestamped preflight snapshots of existing database and raw history. Maintain separate complete backups including media. |
| images/ | Original files, derivatives, thumbnails and private cache. |
| export/ | Replaceable, self-contained redistribution package. |

### Canonical listing

- **Identity** — Stable internal ID from SHA-256 of the JSON array of source, identity type and source ID or canonical URL fallback for authorized imports. Preserve upstream listing_id and source_url. Use the same identity across local scenarios, exports and cloud sync.
- **Time and origin** — first_seen, last_seen, collected_at, listed_at, updated_at, data_origin, data_license, schema_version and field provenance. Use timezone-aware timestamps. Distinguish live observations, approved imports and synthetic fixtures.
- **Location** — emirate, community, subcommunity, building_or_project, optional latitude and longitude. Prefer typed location hierarchy. Validate coordinate ranges and avoid guessing missing geography.
- **Property** — transaction_type, category, property_type, price_aed, bedrooms, bathrooms, area_sqft, completion_status, handover_date, furnishing, amenities, title and permitted description. Preserve searchable text after removing personal contact details. Keep available permitted service charges, payment terms, developer, tenure and other supplemental data in raw history.
- **Validation** — Positive visible AED prices and positive square feet. Convert square metres using 10.76391041671 and retain source units. Rooms are nonnegative integers. Preserve zero and false. Missing scalars are null, missing arrays empty, completion is ready, off_plan or unknown. Never infer readiness from ad copy. Preserve handover precision without inventing a day.
- **Media** — Ordered image URLs, primary URL, image count, separate permitted floor plan URLs where applicable, local references and provenance. URL discovery, downloading, private sync and redistribution are separate decisions.

Keep frequently filtered values in typed columns indexed by location, price, type, bedrooms, bathrooms, size and completion. Store the full normalized record alongside them. Upsert by stable identity, preserve first_seen, update last_seen and maintain ordered image associations. Commit each observation and its raw byte offset atomically. Replaying an unchanged log must cause zero new upserts. Report rejected rows and retain their raw history.

Validate integrity, foreign keys, schema compatibility and checkpoint boundaries before updating existing data. A nonempty database with missing history, truncated JSONL or incompatible schema must stop safely. Never recreate a populated database to resolve an error. Require a backup and explicit tested migration for schema changes.

## 6. Photo pipeline

- For Marina and Invest select up to three eligible real photos per listing, cover first then source position. Exclude floor plans, illustrations, placeholders, agent portraits and logos. The separate Dubai pilot supports up to four. Metadata filtering cannot guarantee visual classification. Report suspected misclassification for review.
- Fetch only validated gallery URLs on approved media hosts. Cache by URL, deduplicate by SHA-256 and verify files before reuse. Different URLs may require one download each to discover identical content.
- Validate MIME, signature and decoding. Enforce 5 MiB, 16 megapixels and 8192 pixels per side. Preserve original bytes under images/original/<stable_id>/. Generate proportional WebP derivatives under images/optimized/ and images/thumbnails/ with the same ID layout, maximum edges 1600 and 360 pixels respectively. Avoid cropping and upscaling.
- Store listing key, kind, zero-based position, cover flag, original URL, relative paths, dimensions, digest, source, usage status, license, attribution and placeholder flag. Keep an unavailable image distinguishable from a listing with no URLs.
- Only explicitly designated illustration workflows may use licensed or synthetic property-type-appropriate imagery. Label it illustrative, record provenance and exclude it from real photo coverage. Preserve Marina's existing separately labeled fallback behavior. Never substitute an illustration for Invest.

## 7. Private sync and public export

**Private sync.** Resolve the existing five settings SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, SUPABASE_SECRET_KEY, SYNC_READER_EMAIL and SYNC_READER_PASSWORD from trusted local configuration. Prefer a persistent plain-text .env outside Git for ZIP users. Restrict file access to the owner. Reject missing or ambiguous settings. Never include secret keys in logs, reports, the browser or exports.

Use the existing listings and listing_images tables and private buyer-photos bucket. Keep row-level security and authenticated buyer access. Only the local publisher uses the secret key. Invest requires advance authorization for private prototype uploads without per-photo confirmations or approval files. Respect explicit restrictions and retain source license metadata. This grants no public distribution rights. Keep the separate Dubai and Marina sync policies independent.

Snapshot existing IDs, fingerprints and gallery references. Skip existing Invest identities across the shared catalog, preserving earlier galleries even when empty. Prevent concurrent publishers. Store eligible optimized WebP objects under deterministic listing and digest keys. Commit metadata and gallery together after upload. On a collision, verify bytes before reuse. Verify listing visibility, gallery references and file checksums with the buyer reader. Compare the preexisting snapshot after sync. Flag any mismatch. Separate inserts, preexisting rows, uploads, reused objects and reader-verified totals.

**Offline export.** Default to all redistribution-eligible records. Combine optional exact location, property type, inclusive price range, bedrooms, completion and maximum count filters. Check listing and media rights separately. Omit private URLs and secrets. Use stable ordering, deployment-relative image paths and explicit origin and placeholder labels.

Produce listings.json, listings.csv, images/, manifest.json and quality_report.md. The manifest includes a content-derived dataset version, schema version, latest included collection date, record count, sources and origins. Regenerating unchanged inputs must produce byte-identical outputs. Replace a recognized export safely. Never deploy automatically.

## 8. Reporting and acceptance

Provide a readable summary plus machine-readable reports for selection, image processing and sync. The combined Invest report is invest-all-report.json. Include stage, failure reason, group counts versus targets, duplicate handling, missing pages, selection IDs, downloaded versus cached photos, unavailable or excluded files, verified listings and photos, shortfalls and inventory preservation. Separate current selection from cumulative catalog and latest-run activity from existing cloud totals.

For each attribute report populated count, denominator and percentage. Count studio zero as present. Treat null, empty strings, empty arrays and unknown statuses as missing. Report separate listing-level coverage for real image URLs, downloaded real photos, illustrative images and placeholders. An empty sample has no measurable coverage. Zero coverage across core fields requires an extraction warning before increasing volume.

### Release tests

Use synthetic fixtures, fake clocks and simulated HTTP and Supabase responses in CI. A live run requires separate permission and its own evidence. A successful test suite alone cannot establish live availability.

| Test | Required evidence |
|---|---|
| Fresh Mac and replacement ZIP | Paths with spaces work. Missing settings stop before source requests. Persistent credentials and catalogs survive code replacement. |
| Field extraction | Rich search and permitted detail fixtures populate location, rooms, area, text, amenities, status and gallery. Missing optional fields stay missing. Reject mismatched IDs and contacts. |
| Quotas | Full fixtures yield 20/50/15/10/10/15 Marina and 60/60/30/30 Invest. Exercise exact boundaries, adjacent prices, unknown bedrooms, duplicates, old promoted cards, different currencies, rentals and off-plan listings. |
| Short supply | Seven matches for a target of 30 produce seven selections and a shortfall of 23. No other quota changes. |
| Resume | With 50 saved Arjan one-bedroom pages out of 53, page 51 returning 404 causes one network request for that group, 50 retained pages and a visible truncation. First-page 404, 403 and 429 still halt. |
| Persistence | Two observations of one ID produce two raw lines and one master row. Preserve first_seen, update last_seen, replay safely and reject corrupt history without data loss. |
| Photos | Test duplicate bytes, broken URLs, missing covers, invalid files, explicit restrictions, thumbnails, gallery order and the three-photo ceiling. No generated Invest photos. |
| Sync | Interrupt after ten committed listings. Resume without duplicates, verify cached objects and reader checksums, retain existing galleries and detect a changed baseline. |
| Export | Rebuild twice, compare hashes, resolve all relative paths offline and verify private-only data is absent. |
| Repository hygiene | Commit only implementation, schemas, documentation, tests and small safe fixtures. Exclude databases, media, credentials, logs, reports and generated datasets. |

### Delivery checklist

Ship the launchers, modular package, dependency manifest, schema and migration instructions, ignored local paths, fixture tests and a README with exact setup, refresh, resume, export and recovery commands. Report tested scenarios, actual versus simulated results, unresolved permissions, source limitations and any unverified environment. Never claim 180 listings or 540 photos solely because those were the configured targets.
