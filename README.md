# Dubai buyer search

A buyer can ask for a three-bedroom home, decide when a large two-bedroom would work, then return to see which matching homes changed.

[Product case](ONE-PAGER.md) · [PRD](PRD.md) · [Architecture RFC](RFC.md)

## Run locally

Use Node.js 24 with npm. From the repository root run

```sh
cd frontend
npm ci
npm run dev
```

Open [localhost:3000](http://localhost:3000). On a phone on the same trusted network use the Network URL printed by Next.js. No account, API keys or data collection required.

1. Start Day 1. Search for “3 beds in Dubai Marina up to AED 2.3M”. Check the criteria, open a home and save it.
2. Select Day 2. Inspect a price drop, then return to all results. Reset clears the visit.
3. Switch to Invest. Compare a home's asking price with recorded sales and change the rent assumption to see its effect on gross yield.

## What the demo shows

**Observed** · A fixed sample of 288 sale listings with linked photographs across Dubai Marina, JVC and Arjan. Market comparisons use Dubai Land Department aggregates. Availability and asking prices can change.

**Computed** · Filters, ranking, comparisons and yield scenarios run on the snapshot. Optional OpenAI interpretation needs server configuration. Ordinary search works locally.

**Simulated** · Generated descriptions, agents, badges, contact actions, example history, illustrative pins and overnight updates. Day 2 compresses time within the session. No agent receives a message. The separate /demo route uses fixtures.

| Component | Setup | Requirements |
|---|---|---|
| Buyer interface and API | [Frontend](frontend/README.md) | [Interactions](frontend/REQUIREMENTS.md) |
| Catalog and photo processing | [Ingestion](src/pf_ingest/README.md) | [Scenarios](src/pf_ingest/REQUIREMENTS.md) |
| Private data services | [Supabase](supabase/README.md) | [Data controls](supabase/REQUIREMENTS.md) |

Keep distribution restricted to reviewers. Confirm image and data rights before wider publication.
