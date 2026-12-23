# RFC · Serving a repeatable buyer search

**Decision** · Ship the mobile prototype as one Next.js application with a verified catalog bundled at build time. Keep acquisition and enrichment outside the buyer request path. This gives every reviewer the same comparison set across both visits and keeps search usable during service outages.

## Data flow

```text
Authorised source → Python CLI → SQLite + processed images
                                      ↓ private sync
                          Supabase Postgres + Storage
                                      ↓ reviewed export
DLD aggregates ────────→ frontend/lib + public/photos
                                      ↓ build verification
Phone ← Next.js /api/homes ← snapshot + optional evidence RPC
  └──→ /api/clarify → optional OpenAI intent code
```

The export is an operator-controlled boundary. Running ingestion does not update the app. The browser can read every shipped listing and image. Restrict access at the hosting layer. Indexing directives offer no access control.

## Technology decisions

| Boundary | Choice and rationale | Cost and trigger to revisit |
|---|---|---|
| Application | Next.js 16 App Router, React 19 and TypeScript serve the shell and same-origin handlers. Vercel can deploy the frontend directory independently. | The buyer screen is a static HTML document inside an iframe. Vanilla JavaScript and CSS own interactions. Shared script order and focus management require browser tests. Move to typed components before multiple teams extend it. |
| Rendering | CSS controls phone framing and responsive sheets. PostCSS and Tailwind support the shell. Local matching over 288 rows avoids a network round trip per edit. | Browser cost grows with inventory. For portal scale, execute the same criteria on a paginated search service and verify order against fixtures. |
| Acquisition | Python 3.11+, Beautiful Soup and Pillow parse records and normalise media. SQLite transactions preserve progress on one operator machine. | One writer per catalog. Move checkpoints to a managed queue for concurrent imports. |
| Storage | Supabase Postgres 17 holds relational records behind row policies. Private Storage holds binaries. Deno functions expose scoped exports. | Snapshot freshness depends on review and redeploy. Live inventory would need withdrawals, change history and rights revocation. |
| Interpretation | Local rules resolve known constraints. A server route optionally maps unfamiliar phrasing to allowed priorities. | Fewer model calls and reproducible counts, with limited vocabulary. Evaluate paraphrases and unsupported requests before adding labels. |

## Contracts and failure handling

1. **Build.** Join galleryId to the ordered manifest. The verifier checks JPEG hashes, WebP preview presence, description and market coverage and builds same-origin recovery files. Block a mismatched release. Keep the previous verified deployment available for rollback.
2. **Read.** GET /api/homes interleaves communities and joins market data on community and bedroom count. Missing optional evidence yields empty evidence arrays. Never infer facts from generated copy. A failed catalog request must present retry.
3. **Interpret.** POST /api/clarify checks origin, content type and input length. It rejects common contact patterns and limits bursts per server instance. The server supplies model credentials. Missing configuration or an unusable response leaves manual controls available. Use shared quotas and privacy review before public traffic.
4. **Return.** Session state separates Buy and Invest. The demo assigns changes to eligible IDs in memory. A production service would instead compare versioned inventory against the last acknowledged search and deduplicate events by listing and revision.

## Release and rollback

Build from the lockfile, run the [UI and gallery checks](frontend/README.md) and [catalog tests](src/pf_ingest/README.md), then validate the signed-out journey on an authorised device. Disable optional enrichment by removing its server credentials and redeploying. Roll back the app and entire catalog together on identity or count drift. For a rights issue restrict access immediately and purge affected assets before restoring service.
