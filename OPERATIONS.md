# Property Finder buyer experience · local catalog and private cloud sync

This Python CLI collects Dubai residential sale observations, maintains a local
SQLite catalog and builds a static, permission-filtered dataset. Optional
[Supabase sync](#private-supabase-sync) publishes a private cloud dataset. The [frontend](frontend/README.md) runs separately.

## Start here

[Scraper requirements and acceptance tests](SCRAPER_REQUIREMENTS.md) ·
[Technical ingestion reference](SCRAPER_SPEC.md) ·
[Source assessment](SOURCE_ASSESSMENT.md)

| Goal | Where to start |
|---|---|
| Collect JVC and Arjan, process photos and sync privately | [Invest on macOS](#invest-inventory-on-macos) · up to 180 listings |
| Collect Dubai Marina only | [Marina selection](#dubai-marina--newest-ready-apartments) · up to 120 listings |
| Check extraction on five Dubai listings | [Dubai pilot](#dubai-search-only-pilot-on-macos) |
| Test locally without credentials or network collection | [Offline fixture workflow](#macos-quick-start) |
| Import a permitted file | [Authorized imports](#authorized-imports) |

### Fastest path for Invest

Before any Invest upload, save the authorised Supabase project URL alone in a plain text file named `.invest-project` in the checkout root. This separate target check prevents uploading to a different project. Use the source checkout or an editable install.

Use Python 3.11 or newer. Download and extract the latest main ZIP. Keep your
Mac awake with the lid open. Use only with permission for the source and volume.
If the permanent configuration already works, skip setup.

1. For an existing Supabase project, store the five values shown in
   [.env.example](.env.example) in a plain UTF-8 file named
   `~/Library/Application Support/PF Buyer Experience/.env`. Use one
   `NAME=value` per line. Use plain text in TextEdit and check for accidental
   .txt or .rtf extensions. Do not paste keys in chat or commit this file.
   A checkout .env takes precedence, even when incomplete. If you are
   provisioning a project, read [Private Supabase sync](#private-supabase-sync)
   first. Invest checks the configured project against its expected project.
2. From Terminal in the extracted folder, run the following commands. You
   can also double-click **Run-Invest-All.command** after setup.

   ```bash
   chmod 600 "$HOME/Library/Application Support/PF Buyer Experience/.env"
   bash Run-Invest-All.command
   ```

3. Finder opens the results folder. Check `invest-all-report.json` for the
   final status, verified totals and inventory comparison. Check
   `invest-report.json` for each quota and any truncated scan, and
   `completeness.md` for field and photo coverage. A completed run can have
   shortfalls. Only reader-verified results establish cloud coverage.

### Resume, refresh and troubleshoot

| Symptom or goal | Action |
|---|---|
| Updating the code | Extract a fresh ZIP. Keep Application Support intact. Do not copy a virtual environment between checkouts. |
| Interrupted or failed Invest batch | Relaunch the combined command after resolving the cause. Rapid page messages can indicate local checkpoint replay. |
| Want a fresh selection | Run `bash Run-Invest.command` first. Check success and the new manifest timestamp before running the combined command. |
| Missing configuration | Check the permanent path, file type and all five names. Check for a shadowing checkout .env or conflicting adjacent configurations. Never share file contents. |
| Later Invest page returns 404 or 410 | The group ends early. See [missing page recovery](#invest-recovery-after-a-missing-search-page). |
| 403, 429 or TLS failure | Stop and inspect the stage in `logs/requests.jsonl`. Resolve access, rate or trust issues before retrying. Never disable certificate verification. |
| Empty catalog or missing raw history | Check the printed scenario root. Preserve the whole folder and restore only a matched database and raw log from backup. |
| Missing photos after sync | Compare `invest-photo-report.json` and `invest-sync-report.json`. Existing cloud IDs are skipped, so rerunning does not backfill their galleries. |

## Dubai Marina · newest ready apartments

On macOS with Python 3.11+, run the following from the extracted project
directory. Use only with permission for the two bedroom-specific results
pages, pagination and the volume involved.

```sh
bash Run-Marina.command
```

The launcher uses a separate directory at
`~/Library/Application Support/PF Buyer Experience/Dubai Marina/data`.
The Dubai pilot and its photos stay separate. The prompts affect optional
metadata only. No detail pages or photos are requested.

| Bedrooms | Min AED | Max AED | Target |
|---:|---:|---:|---:|
| 3 | 2,000,000 | 2,300,000 | 20 |
| 2 | 2,000,000 | 2,300,000 | 50 |
| 3 | 2,300,001 | 2,530,000 | 15 |
| 2 | 2,300,001 | 2,530,000 | 10 |
| 3 | 1,800,000 | 1,999,999 | 10 |
| 2 | 1,800,000 | 1,999,999 | 15 |

The collector reads each linked results page once per run with at least
10 seconds between requests. It requires Dubai Marina, residential sale,
apartment, explicitly ready and AED. It deduplicates numeric listing IDs,
sorts by listing date descending (missing dates last, ID breaks ties), then
takes up to each inclusive quota. Unfilled slots never move between groups.
Source pages can change during collection. The first checked category counts
implied about 16 minutes for both searches. Leave Terminal open.

See marina-report.json for current-run counts, shortfalls and ordered IDs.
completeness.md covers both this selection and the cumulative local catalog.
The database upserts selected records across runs, so historical totals may
exceed 120. The raw log appends each completed selection newest first.
The collector waits for both scans before writing the selected listings,
because source ordering is not chronological. Access denial, unexpected
pagination or the 200-page safety cap per category stops an incomplete
run. Check logs/requests.jsonl and the previous report timestamp before
using results. Do not retry a denied request without resolving access.

Equivalent CLI after installation

```sh
python -m pf_ingest.marina --root "$HOME/Library/Application Support/PF Buyer Experience/Dubai Marina/data" --interval 10
```

### Download photos for the latest Marina selection

After a successful Marina collection with image metadata enabled, run the
following from the project folder. Use only where private downloading and
resizing are permitted.

```sh
bash Run-Marina-Photos.command
```

This uses the same Dubai Marina data folder and the IDs in the last completed
marina-report.json. It skips older catalog listings and floor plans. The
cover counts toward the three-photo total. Cached files count too. The
maximum is 360 requests for 120 listings, taking about one hour at ten seconds
between starts. Missing URLs and unavailable previews can reduce coverage.
The downloader does not request listing pages or replace missing photos with
illustrations. Each success is committed separately. A rerun skips complete
local copies. Access denial and rate limiting stop the run.

Finder opens the results folder after success. Check marina-photo-report.json,
logs/requests.jsonl and images/{original,optimized,thumbnails}. The separate
Run-Photos.command still targets the original Dubai pilot. No need to recollect
if the latest Marina run already saved photo URLs.

## Sync existing Dubai Marina listings

Use the existing Supabase project and Vercel deployment. Leave
`Run-Sync.command` for Dubai. The Marina launcher reads the entire local
Marina catalog, including earlier batches, from
`~/Library/Application Support/PF Buyer Experience/Dubai Marina/data/processed/listings.db`.
It reuses the existing .venv-dubai environment when available. Use the checkout where you ran the Marina launchers.
There is no need to rerun collection or photo downloads.

### Prepare the existing project

1. Confirm the existing migration has created listings, listing_images,
   publish_listing and the private buyer-photos bucket. No new migration
   is needed for Marina.
2. Reuse your approved test reader or create a confirmed user in Supabase
   Authentication → Users. Marina handles a missing buyer flag automatically.
3. From the repository root run `cp -n .env.example .env` and `chmod 600 .env`.
   Set SUPABASE_URL from Connect and SUPABASE_PUBLISHABLE_KEY and
   SUPABASE_SECRET_KEY from Project Settings → API Keys. Set
   SYNC_READER_EMAIL and SYNC_READER_PASSWORD to the confirmed user's
   credentials. Keep the secret and reader credentials off Vercel and Git.
   See [local configuration](#local-configuration-and-rights) for key formats.

### One-click Marina sync

Double-click **Run-Marina-Sync.command**. With Python 3.11+, the existing
.env and the reader account above, the launcher checks for Pillow with
WebP support and installs it in .venv-dubai if missing. Only dependency
installation may need the Python package index. The launcher runs the full
catalog immediately, without prompts, an inventory, a prior pilot or an
approval file. It never contacts the property site.

A fresh ZIP from GitHub omits the ignored .env. Marina first uses this
checkout's .env. If absent it checks the five exported sync variables,
then looks for a complete existing .env in the Marina data folder, its
Dubai Marina and PF Buyer Experience parents, or an adjacent
pf-buyer-search* checkout. It reads the values without copying
files or logging secrets. Conflicting or missing configurations stop the
run before cloud requests. A run error with zero records means startup
failed. It provides no evidence about photo eligibility.

Each full sync first publishes and reads back five listings (or all if
fewer). A failed pilot stops the rest automatically. A passing pilot
continues directly without repeating the first five. The report shows
the pilot result and counts source files missing hosting evidence
separately from restricted originals. Both counts can be nonzero even
with complete verified synthetic gallery coverage. Check verified images
and the per-listing paths in verified to audit the actual downloads.

Marina uses the existing private, authenticated buyer project. The sync
includes Property Finder live_authorized records for private use and
records with a data license. It preserves the original listing record and
image provenance. Private access does not grant public redistribution rights.

### Automatic gallery selection and verification

The local Marina collector stored unknown usage. Earlier downloaders cleared
redistribution_license on save. Sync inspects the SQLite snapshot,
raw/listings.jsonl and the two photo reports automatically. A saved or
cached download proves availability only. The launcher accepts authorized
or licensed optimized photos with recorded redistribution rights. It can
recover explicit image_rights from the latest matching raw observation
when the source, listing ID, timestamp, image position and URL agree
and no restriction conflicts. The original records and files stay intact.

When no eligible local photos exist, the launcher assigns a stable
three-image gallery from nine bundled AI-generated WebPs. The three
interior styles repeat across listings. These rooms are fictional.
Display **AI-generated illustration** on every card and gallery frame
with placeholder=1. The rows use kind=illustration, preserve attribution
and have no invented license. No API key for generation is needed.
A later eligible gallery replaces the synthetic references. Unlinked
objects remain private.

The writer can insert listings that a reader cannot see. A successful
empty query does not demonstrate access. The launcher signs in with the
configured reader email and password using the publishable key. For a
confirmed matching account missing the buyer flag, the local admin client
sets app_metadata.buyer and signs the reader back in. An explicit false
value blocks sync. The launcher checks visibility of an existing row,
checks that buyer-photos is private, then reads listing fields and gallery
references separately under RLS. It downloads every associated WebP with
the reader token and compares its SHA-256, including unchanged objects.
The secret key never substitutes for reader verification.

Finder selects sync-report-full.json. The preceding run is saved as
sync-report-full.previous.json. Check previous_error_counts for the earlier
failure groups and reader_access for any claim repair. A historical generic
mismatch cannot establish whether RLS or a gallery difference caused it.
The new errors map records current failures by listing or run, including
the endpoint and server message for HTTP errors. source_audit summarizes
local observations. photo_exclusions and missing_files explain omissions.

Success requires every selected Marina listing to have a verified nonempty
gallery and zero errors. photo_coverage_percent measures verified gallery
coverage across all selected listings, counting synthetic sets.
actual_photo_coverage_percent counts only listings with verified source
photos. The summary separates uploaded, verified source and verified
synthetic images. Zero new uploads is normal on an unchanged rerun.

For optional local diagnostics, run `bash Run-Marina-Sync.command --inventory`.
This writes sync-report-inventory.json without accessing Supabase.
An optional five-listing run uses `bash Run-Marina-Sync.command --ids ID1 ID2 ID3 ID4 ID5`
with local listings.id values. Neither command is required for full sync.

## macOS quick start

Use Python 3.11 or later with SQLite. Run in a local checkout on your Mac.
Pillow handles WebP and Beautiful Soup parses authorized HTML.
The test extra installs pytest.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python -m pf_ingest collect --mode fixture
python -m pf_ingest normalize
python -m pf_ingest export
```

The three sample properties and two CC0 skyline drawings are fictional.
Repeat collect to append observations, normalize to apply pending changes,
and export to replace the generated export folder. Running export alone on
unchanged inputs produces the same files. Each subcommand accepts
`--root /path/to/private/catalog` instead of data. Use separate roots for
experiments and actual data. Keep each root on a persistent local disk,
back up the whole directory while idle, and run one command at a time.

```text
data/
  raw/listings.jsonl          append-only observations
  processed/listings.db       local master and processing checkpoint
  images/
    original/<id>/            private source bytes
    optimized/<id>/           WebP up to 1600 px
    thumbnails/<id>/          card WebP up to 360 px
    cache/                    private URL index and content hashes
  export/
    listings.json             array with relative paths
    listings.csv              structured columns encoded as JSON
    manifest.json             content version, date, counts and origins
    quality_report.md         missingness, coverage and statuses
    images/                   permitted derivatives only
```

The [schema](src/pf_ingest/schema.sql) indexes location, price, type, rooms,
area and completion. Listings have a stable id, upstream listing_id, first_seen,
last_seen and normalized record. Images reference id by listing_key and carry
position, cover flag, paths, dimensions, rights and attribution. See the
[specification](SCRAPER_SPEC.md) for update semantics and input fields.

## Authorized imports

Pre-screen UTF-8 CSV or a JSON array. Strip all personal data, signed URLs,
agent imagery and unlicensed fields. CSV arrays must be JSON strings.
For example, a minimal row looks like this.

```json
[{"source":"example","listing_id":"17","category":"residential","transaction_type":"sale","emirate":"Dubai","bedrooms":"studio","area_sqm":42}]
```

```sh
python -m pf_ingest collect --mode import --input raw/export.json
python -m pf_ingest normalize
python -m pf_ingest export --location Dubai --property-type Apartment --min-price 100000 --max-price 2000000 --bedrooms 0 --status ready --limit 20
```

Real listings stay private by default. Only when a grant covers the **entire
batch** add `--data-license "actual redistribution license or grant reference"`
to collect. A separate `--image-license "actual media redistribution grant"`
is required for real images. Use public-safe references, never credentials.
Split mixed grants into separate batches. Verify rights before sharing any output.
Use repeated `--allow-field` options for additional reviewed raw attributes.
The description and public coordinates require explicit field opt-in.

For private image processing supply image_usage_status authorized, license,
attribution where required, and clean HTTPS image_urls, cover_image_url or
floor_plan_urls. Add `--authorized-image-host media.example.org` to normalize
on the first pass with your approved independent host. Recollect if needed.
Without an authorized source the catalog can use synthetic placeholders.

## Dubai search-only pilot on macOS

Use only with permission for the public Dubai sale results and selected
fields. Install Python 3.11+ and run once from the extracted project folder.

```sh
bash Run-Dubai.command
```

The launcher installs the checkout in .venv-dubai, prints the data path and
prompts before initializing a missing database. An existing empty database
with no checkpoint can start without a raw file. Select y for private retention
of permitted image metadata, descriptions or location coordinates. Default
is no for each. Review free text for personal information.

The root remains
`~/Library/Application Support/PF Buyer Experience/Dubai/data`.
Before any pilot request the CLI verifies SQLite integrity and table layouts,
checks the checkpoint against the raw log, shows counts and snapshots available
SQLite and JSONL files under backups/<UTC timestamp>/. These snapshots exclude
media and are on the same disk. Maintain a separate full backup. Never replace
an existing database with an unrelated raw log. A nonempty database missing
its raw history stops before collection.

One HTTPS search request selects up to five unique IDs. No detail page,
pagination or image download runs by default. Search observations are appended
to raw/listings.jsonl, flushed and applied to processed/listings.db before
any optional detail step. A search failure leaves previously committed
observations intact. Pending local observations are replayed before search.
Search galleries can be partial. Only fields selected for retention are saved
in new snapshots. Historical raw records remain private.

Read completeness.md for search saves, detail updates, total database size
and separate pilot and live catalog coverage. A failed search can leave the
previous report in place. Check logs/requests.jsonl for UTC timestamps, stage,
URL without query or fragment, listing ID when applicable and HTTP status.
A null status indicates no usable HTTP status. No automatic retries. Stop on
403 or 429 and investigate permission and Retry-After before any further run.

### Recovery and optional detail mode

If an earlier raw log is found, copy it into a **separate empty** recovery
folder as raw/listings.jsonl. Replay trusted local observations offline
without touching the active catalog. From the installed checkout run

```sh
.venv-dubai/bin/python -m pf_ingest.pilot --root "$HOME/PF-Recovery" --init --recover-only
```

Inspect the recovered catalog before deciding how to merge it. Missing data
cannot be recovered from an empty database alone.

For separately authorized detail access only, the pilot CLI supports --details
to update up to five existing IDs and --details --discover to search and
persist first. Leave these flags off while detail access is unresolved.
TLS verification remains enabled. Pilot request starts are spaced at least
ten seconds apart. 404 and 410 details are skipped. Use a single process.
The launcher guards against overlapping runs. Verify no process is active
before removing a stale empty .running directory.

### Optional illustrative photography

No generic illustration is assigned to enriched PF records. For a private
fallback put your licensed or synthetic realistic JPG, PNG or WebP photos
and manifest.json in the data root under illustrations/ before running.
Use lowercase property types as keys. Example manifest

```json
{
  "apartment": {"file":"apartment.jpg","type":"licensed","license":"your private license reference","attribution":"photographer credit"},
  "villa": {"file":"villa.webp","type":"synthetic","license":"your usage terms"}
}
```

Use only suitable photos with derivative rights. Files must be directly
inside illustrations/ and at most 5 MiB. The catalog labels them Illustrative,
stores a separate illustration association, and excludes them from public
export. No photography is bundled. Original PF photos remain metadata only.

For licensed JSON feeds the separate collect command accepts --mode live,
--authorized-url and optionally --bearer-env PF_TOKEN. Use import-shaped
JSON arrays or items and a same-path next link. Keep tokens outside Git.

## Separate private photo pilot for the existing five listings

From the extracted checkout on macOS run `bash Run-Photos.command`.
Use the same account and data directory as Run-Dubai. After setup and a
backup, downloads start automatically. There is no prompt. Finder opens
the existing data directory on successful completion. Use this command
only for photos you may download and resize privately.

The equivalent download command after installation is

```sh
root="$HOME/Library/Application Support/PF Buyer Experience/Dubai/data"
.venv-dubai/bin/python -m pf_ingest.photos --root "$root"
```

The downloader uses the exact saved 668×452 JPEG
URLs on static.shared.propertyfinder.ae. It accepts at most five PF listings
and four photos per listing, covers first. It skips floor plans and restricted
rows. No URL guessing, redirects, retries, hotlinking or detail requests.
Requests are sequential and at least 10 seconds apart. A full 20-request
run needs at least 190 seconds. 404/410 are recorded and skipped. Stop on
access denial or rate limiting and respect Retry-After.

Each success commits independently. Check images/original, images/optimized,
images/thumbnails, photo-report.json and logs/requests.jsonl. The original
is the saved preview rendition. Reruns skip complete local file sets.
The previous completeness.md remains a snapshot of the listing run.
Raw observations, listing timestamps and export rights stay unchanged.
No photos from this command are eligible for public export.

## Private Supabase sync

The Mac remains the source of truth. Sync reads a SQLite snapshot from
`~/Library/Application Support/PF Buyer Experience/Dubai/data/processed/listings.db`
and existing WebPs under `images/optimized`. It makes no source-site requests.
PostgreSQL and private Storage serve future mobile clients directly when the
Mac is off. The Supabase project needs to remain active. Check plan limits,
inactivity pausing and storage/egress allowances before the full run.

### Deploy once

1. Keep the Supabase GitHub working directory at `.`. The CLI configuration
   and ordered migrations live under `supabase/`. With production deployment
   enabled, merge to the configured production branch and check the integration
   logs and migration history for `20260701000000_buyer.sql`. A PR preview may
   use a different project. Check the target before uploading any real data.
2. Alternatively, with the Supabase CLI installed, run from the repository root
   `supabase login`, `supabase link --project-ref YOUR_PROJECT_REF`,
   `supabase db push --dry-run`, then `supabase db push`. Get the reference
   from Project Settings → General and use the database password if prompted.
   Never put the database password or CLI access token in frontend code.
   Use one deployment route. Confirm public.listings, public.listing_images
   and the private buyer-photos bucket exist. Enable the Data API for public.
   Review any existing broad Storage read policies in this project.
3. Under Authentication → Users, create a confirmed email/password test user.
   Copy the user UUID and run this in the project's SQL Editor, replacing
   the placeholder. Grant only trusted testers this flag. Sign in again
   after changing it so the JWT carries the updated app metadata.

```sql
update auth.users
set raw_app_meta_data = coalesce(raw_app_meta_data, '{}'::jsonb)
                        || '{"buyer":true}'::jsonb
where id = 'REPLACE_WITH_USER_UUID'::uuid;
```

### Local configuration and rights

From the checkout on the Mac, run `cp -n .env.example .env` and
`chmod 600 .env`. Edit the ignored file as plain KEY=value lines without
quotes, spaces around the equals sign or inline comments.

| Setting | Where to find it |
| --- | --- |
| SUPABASE_URL | Project Connect dialog → Project URL, https://PROJECT_REF.supabase.co |
| SUPABASE_PUBLISHABLE_KEY | Project Settings → API Keys → Publishable key (sb_publishable_) |
| SUPABASE_SECRET_KEY | Same page → Secret keys → create a dedicated sb_secret_ key for local sync. It bypasses RLS. |
| SYNC_READER_EMAIL and SYNC_READER_PASSWORD | Email and password you chose for the confirmed tester |

Only the first two settings belong in a future client. Never bundle this file,
test passwords, secret keys, reports or local data. Rotate any exposed secret.

The following approval and pilot steps apply only to Run-Sync.command for Dubai.
For Marina, use [one-click sync](#one-click-marina-sync).

Confirm permission for **private cloud storage and prototype display of the
listing data** before running a pilot or full sync. All selected listings,
including their source records and image metadata, are sent regardless of
public export licensing. Local download permission alone does not establish
cloud photo rights. The inventory step runs offline after dependency installation.

```sh
root="$HOME/Library/Application Support/PF Buyer Experience/Dubai/data"
bash Run-Sync.command --inventory
```

Read `$root/sync-report-inventory.json`. Each excluded entry contains the
local listing key, kind, position and optimized WebP SHA-256. Match those to
the SQLite images rows. Create `$root/sync-approvals.json` as a JSON object
mapping each permitted optimized digest to a nonempty permission reference.

```json
{"REPLACE_WITH_OPTIMIZED_SHA256":"Reference covering hosting and prototype use"}
```

Approval covers every occurrence of that exact file. Include only rights
you have verified, including any required credit. Explicit approval can
document permission for previously unknown usage. Restricted rows remain
excluded. An empty object permits no images. Originals and thumbnails stay
local. Illustrations retain placeholder metadata. Removing approval unlinks
the image on the next sync of that listing.

### Pilot, full sync and recovery

Use Python 3.11+ and close other ingestion runs. Double-click Run-Sync.command
or use Terminal from the repository root.

```sh
bash Run-Sync.command                     # first five local IDs in sorted order
# Or specify five listings using listings.id, not the portal listing_id
bash Run-Sync.command --ids ID1 ID2 ID3 ID4 ID5
# After a passing pilot on the same project
bash Run-Sync.command --full
```

The launcher installs the package in .venv-dubai and uses the existing
.running lock. Check `$root/sync-report-pilot.json` or `sync-report-full.json`.
A pilot passes when the reader retrieves all five listings with at least
one verified image each and at least one real photo overall. Missing fields,
missing files, excluded images and listings without real photos are reported
separately. Review these even on success. Full mode accepts incomplete
galleries, requires at least one verified property photo overall and checks every
selected listing. Compare selected and eligible counts with verified_listings
and verified_images. Zero counters may be omitted.

Rerun the same command after interruption. Confirm no launcher is active
before clearing a stale .running directory. Fingerprints skip unchanged
records. Each distinct WebP per listing uses
`buyer-photos/<hex UTF-8 listings.id>/<optimized SHA-256>.webp`.
A retry verifies an existing upload before reuse. A service-only RPC
atomically replaces each changed listing and gallery. A failed run may
have committed individual listings. Sync does not purge cloud listings
absent locally or delete unreferenced objects. Review those separately
in the dashboard, especially when permissions change. Verification reads
back all associated files even on unchanged runs and consumes egress.

To independently check retrieval with the Mac off, securely copy only the
report to another checkout with Python and the package installed
(`python3 -m pip install .` inside a virtual environment). Configure .env
with the project URL, publishable key and reader credentials only. Run

```sh
python3 -m pf_ingest.sync --verify /path/to/sync-report-pilot.json
```

This checks the report's verified subset through Auth, REST and Storage,
including byte checksums. Use a passing report for complete coverage.
Run automated tests with `python3 -m pip install '.[test]'` then
`python3 -m pytest -q`.

### Authenticated database client

Use supabase-js with the URL and publishable key. Have approved users sign
in individually via Supabase Auth. RLS hides records from other users.
Select explicit permitted columns because raw record, image_inventory,
source URL, license and fingerprint on listings are privileged. The full
SQLite record survives as JSONB, including attributes outside the typed
search columns. Source listing_id remains separate from the local primary key.

```js
const session = await supabase.auth.signInWithPassword({ email, password })
if (session.error) throw session.error
const listing = await supabase.from('listings')
  .select('id,listing_id,title,price_aed,community').eq('id', listingKey).single()
if (listing.error) throw listing.error
const { data: gallery, error } = await supabase.from('listing_images')
  .select('*').eq('listing_key', listingKey)
  .order('is_cover', { ascending: false }).order('position')
if (error) throw error
if (gallery.length) {
  const result = await supabase.storage.from('buyer-photos')
    .download(gallery[0].object_path)
  if (result.error) throw result.error
  // result.data is a WebP Blob. Display attribution and label placeholders.
}
```

## Invest inventory on macOS

Use Python 3.11+ in a fresh checkout alongside the configured Marina checkout.
Keep the original checkout and its private .env.

### One-command collection and direct upload

Double-click **Run-Invest-All.command** or run `bash Run-Invest-All.command` from
the new checkout. The launcher keeps the Mac awake while Python runs. Leave
the lid open. Supabase credentials stay on the Mac. The launcher checks project,
private bucket and buyer access before scraping. It uses the latest completed
Invest manifest when available. Otherwise it runs all four searches, checkpointing
parsed pages under Invest/data/invest-progress until the selection is saved.
Newest ranking needs the search results before the first upload.

The launcher processes ten selected listings at a time, syncing each group
directly to the existing project. Collection and photos share a ten-second
request clock. Existing records are skipped and rechecked through the buyer
reader. Run only one inventory writer at a time, since the existing publish RPC
is an upsert. No synthetic photos are generated.

Only run Invest sync with permission for private storage. The launchers upload without a separate prompt. Preserve provenance and explicit restrictions. Public redistribution requires separate rights.

After an interruption, relaunch the same command when access is permitted.
It reuses completed pages, cached photos and committed records. If a hard crash
left an Invest/data/.running directory, first confirm no launcher is active,
then remove the empty lock directory. To intentionally collect a new batch,
run Run-Invest.command first. Review invest-all-report.json for latest-run
inserts, uploads, exclusions, previously synced records, combined verified
totals, shortfalls and preservation checks. See completeness.md for coverage
and invest-photo-report.json for individual download outcomes.

### Separate commands

From the new repository folder,
run each command after the previous one completes successfully.

```bash
caffeinate -i bash Run-Invest.command
caffeinate -i bash Run-Invest-Photos.command
caffeinate -i bash Run-Invest-Sync.command
```

Keep the Mac awake with the lid open. Each launcher uses the same Invest lock,
opens Finder and stores private outputs in
`~/Library/Application Support/PF Buyer Experience/Invest/data`.
The first run is a full batch. No pilot or frontend changes are required.

| Dubai ready apartments for sale | AED inclusive | Jumeirah Village Circle | Arjan |
|---|---:|---:|---:|
| Studio (0) | 400,000–900,000 | 60 | 30 |
| 1 bedroom | 650,000–1,400,000 | 60 | 30 |

Use only with permission for private collection, including descriptions,
coordinates and photo metadata. The collector reads linked public sale category
pages at least 10 seconds apart, stops on access errors, applies filters locally,
deduplicates by source ID and ranks by listing date descending (unknown dates last).
Furnishing and amenities are unrestricted. No quota transfers. Each category
retains the 200-page ceiling. Check `truncated` in `invest-report.json` because
the newest matches are ranked only within scanned pages. The report lists IDs,
counts and shortfalls. A failed search leaves the previous completed manifest in
place. Check the timestamp before continuing. See `logs/requests.jsonl` for errors.

Photos use the latest completed manifest, up to three eligible real gallery
photos per listing at the same interval. Floor plan and placeholder records are
excluded by metadata. Image contents are not visually classified. Rerun the
photo launcher to reuse cached files. Review `completeness.md` and
`invest-photo-report.json` for available files, failures and optimized SHA-256s.

The sync skips existing IDs and leaves their galleries unchanged. Avoid
concurrent inventory writers. Restricted and unavailable photos may leave
gaps in new galleries. No synthetic images are substituted.

The existing private Supabase project, buyer-photos bucket, secret key and buyer
reader are required. The launcher reuses the configured .env lookup. No schema
or access changes are needed. Check `invest-sync-report.json` for uploaded and
reused objects, reader-verified records and checksums, photo exclusions, missing
fields and the before/after comparison of existing fingerprints and galleries.
Sync stops on errors. Earlier successful inserts remain in place.

### Invest recovery after a missing search page

Relaunch Run-Invest-All.command from the updated checkout. Keep the Invest
data directory in Application Support intact. Saved pages load locally.
If a linked page after page one returns HTTP 404 or 410, the collector ends
that search and ranks the listings already seen. It continues with remaining
groups, photos and sync. Check each truncated group in invest-report.json for
missing_page (URL, page, status), pages scanned, advertised_pages and shortfall.
First-page failures and access errors such as 403 or 429 still stop the run.
