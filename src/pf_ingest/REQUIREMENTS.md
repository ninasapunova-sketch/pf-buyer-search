# Catalog acceptance

Follow the [scenario matrix](../../SCRAPER_REQUIREMENTS.md) for exact caps, commands and recovery.

- Keep unique sale records and their source provenance. Distinguish zero bedrooms from missing data. Never fill a missing fact from generated copy.
- Checkpoint successful pages and resume interrupted selections without duplication. Keep the last complete manifest when collection fails.
- Preserve image order and rights. Report selected, processed, uploaded and verified totals separately. Raw collection has no implicit redistribution rights.
- Verify fixture parsing, pagination failures, interrupted sync and permission exclusions with pytest before any live run.
