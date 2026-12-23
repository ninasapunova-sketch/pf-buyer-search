# Property Finder buyer AI

## Static catalog, live interpretation

The protected buyer Preview uses a fixed catalog of 288 homes. Its prices, photos and layouts come from the existing approved snapshot. The server joins those homes to a separate Supabase index by the SHA-256 digest of the listing storage folder. Never match by price or building name. Generated demo descriptions are excluded.

### What uses tokens

| Operation | Processing |
|---|---|
| Initial extraction | Supabase scans authorized descriptions for short source phrases and skips sentences with negation or speculative wording. |
| One-time enrichment | OpenAI classifies a deduplicated list of ambiguous phrases in one request. Only the phrases are sent. Each accepted label stays tied to the original quote. |
| Search and ranking | The browser handles recognized priorities and structured filters locally. Typing, result cards and sorting cost zero tokens. |
| Other wording | Ask AI can send a short unresolved request to the server. The search screen also supports explicit AI ranking. No inventory is sent for intent classification. |
| Per-home questions | Known topics use stored evidence locally. The prototype does not provide unrestricted generated answers. |

## Buyer experience

Press Enter or tap Show properties to submit the same search across all areas. Filters is optional. “A spacious 2 bdr with down to floor windows” means two bedrooms, a preference for floor-to-ceiling windows, and larger homes first within each match group. A marina view does not select the Dubai Marina location.

Typed description features are preferences. Tap Require to keep only listings that directly mention the feature. Suggestions under Narrow results show the remaining count and apply this rule immediately. Prefer restores the wider pool. The results summary shows the submitted text for the current search in memory. Removing a chip keeps the other interpreted terms.

Try “quiet near metro” and select Best match. Direct listing claims add 3 points, related details add 1 and a supported conflict subtracts 1. Missing evidence adds zero. Mandatory filters and existing uncertainty checks take priority. Largest area uses floor area to break relevance ties. Other explicit sorts such as lowest price override relevance.

Tap the evidence on a card to read short advertiser quotes. Only matching homes get an insight. Double glazing is related evidence and does not establish measured noise levels. The suggestion counts use direct claims among eligible homes. Counts exclude features that match none or all of the eligible homes.

## Guardrails and voice

* Keep answers brief and factual. Show what was found, identify related details and avoid questions about unavailable data.
* The model selects allowed codes only. It cannot add listings, edit prices, change required filters or invent snippets.
* Extraction uses an allowlist of phrases. No full description or contact field is sent to OpenAI. Runtime input checks reject common contact patterns and mask AED amounts. Do not enter personal information.
* Both OpenAI calls use store=false. This setting does not override provider abuse monitoring policies.
* Only the protected Preview should receive the server credentials. Production omits the evidence feed. Never include secrets in browser code or repository files.

## Operations

The one-time SQL setup is in `docs/buyer-index.sql.template`. Apply it once per authorised catalog. For a separate authorized installation, replace both digest placeholders privately with SHA-256 hex digests of independent random tokens. The database stores only digests. The raw tokens belong in the protected environment.

The server uses NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY and the server-only BUYER_EVIDENCE_KEY. Supabase denies direct client reads of buyer_search tables. The read RPC checks its scoped credential. A failed read preserves ordinary search. Inspect the buyer_index matched and total counts in Vercel logs. The browser may cache responses privately for two minutes.

OpenAI uses OPENAI_API_KEY and optional OPENAI_MODEL. A per-instance burst limit is not a global spend cap. The buyer_search log reports completion status and token counts without prompts. No background refresh runs.

For an authorized manual initial enrichment only, use Node 24 in frontend with the above configuration and BUYER_INDEX_ONCE. Run `node scripts/index-once.mjs --run`. The database accepts one claim. Completion invalidates the batch token. Subsequent calls return immediately. If the claim fails after submission, inspect buyer_search.run and provider usage before any operator-authorized retry. A failed write may still incur provider charges. Never schedule this script.

## Evaluation

From frontend run `node evals/lifestyle.mjs`, `node evals/clarify.mjs` and `node evals/index-once.mjs`. Tests use fixtures and mocked requests. Check that hard constraints remain intact, unrelated homes have no snippets, related evidence is labelled, unsafe output is rejected, and a second index invocation makes no model call.

The index is a snapshot. Refresh it deliberately if the inventory changes. Phrase matching can miss synonyms and contextual negation. Advertiser text is not an independent verification of a property.
