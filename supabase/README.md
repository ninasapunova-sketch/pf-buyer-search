# Private catalog services

[Requirements](REQUIREMENTS.md) · [Deployment and roles](../OPERATIONS.md#private-supabase-sync)

Optional for the app. With Docker and the Supabase CLI installed, run `supabase start` from the repository root against an isolated local project. Check `supabase status`. Apply migrations in filename order to a fresh database. Use `supabase stop` when finished.

The migrations create the catalog and generated copy table. Standalone SQL files are operator queries. Review their source relations and load authorised market data before running them. The local migrations alone do not supply DLD data or the optional evidence RPC (see [setup](../docs/buyer-ai.md#operations)).

The two Deno export functions use the server's Supabase service role. Set FEED_KEY_SHA256 to the lowercase SHA-256 digest of a new high-entropy feed secret in the function environment. Only an authorised server supplies the matching x-feed-key header. Keep platform authentication enabled. The app reads the reviewed export without calling these functions.
