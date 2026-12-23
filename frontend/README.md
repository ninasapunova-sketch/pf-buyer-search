# Buyer app

[Requirements](REQUIREMENTS.md) · [AI behaviour](../docs/buyer-ai.md)

From this directory use Node 24 and run `npm ci`, then `npm run dev`. For a production check use `npm run build && npm start` instead. Both paths verify photos first. Keep the server running and run in a second terminal from this directory with Python 3.11+ in a virtual environment.

```sh
node check-gallery.mjs http://localhost:3000
python -m pip install playwright
python -m playwright install chromium
python check-mobile.py http://localhost:3000
python check-search.py http://localhost:3000
python check-recovery.py http://localhost:3000
```

The root and /inventory open the two-visit experience. The /demo route is a separate fixture. UI scripts live in public/buyer. Keep their order in index.html. The app/api handlers serve the feed, photos, health and optional interpretation.

For Vercel choose frontend as project root and Next.js defaults. Restrict access to intended reviewers. No environment variables are required for the snapshot. Set OPENAI_API_KEY and OPENAI_MODEL only on an authorised server deployment. Optional evidence also requires the two public settings in .env.example, server-only BUYER_EVIDENCE_KEY and an externally provisioned buyer_evidence RPC. The production Vercel feed skips that RPC.
