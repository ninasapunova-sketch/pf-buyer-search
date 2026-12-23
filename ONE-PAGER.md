# A search worth returning to

Property Finder · Dubai Buy | Nina Sapunova | [Download the one-page PDF](https://github.com/ninasapunova-sketch/pf-buyer-search/blob/main/ONE-PAGER.pdf)

This proposal focuses on Dubai property seekers with **purchase intent**, covering both **home buyers and investors**. The goal is to **grow buyer sessions through improved short-term retention** while protecting enquiry conversion and lead quality.

## Why start with ready homes?

In Q3 2026, off-plan homes accounted for **71% of Dubai’s 35,438 residential sales**. Yet ready homes generated **72% of Property Finder’s 569,220 sales enquiries** and attracted 3.3 times as many enquiries per listing. I’d start with ready homes and target **active evaluators** who compare alternatives across visits. PF can estimate this group’s size from repeat searches, shortlist activity and preference changes.

Sources · [REIDIN, Q3 2026](https://reidin.com/wp-content/uploads/2026/10/Dubai_Real_Estate_Market_Insights_Q3_2026.pdf#page=15) · [Property Finder, Q3 2026](https://www.propertyfinder.ae/blog/dubai-property-market/) · [DLD Open Data](https://dubailand.gov.ae/en/open-data/real-estate-data/) · [Product discovery and benchmarking](https://drive.google.com/drive/folders/1FaZPOPeO6gzdsqSeZ-Bd91ytYAtLk1ya)

## What deserves a second look?

*“I want three bedrooms in Dubai Marina for up to AED 2.3M. I’d consider two if the apartment is larger than 140 m².”*

In my live PF search, selecting both bedroom counts returned **441 listings**. Applying the size filter to both left **69**. Separate searches found 41 three-bedroom listings and 44 large two-bedroom listings. The combined filter missed **16 of 85 matches**, all three-bedroom homes.

**Day 1.** Bring Scout into familiar search. Let buyers confirm the size exception, save one search and explain why they ruled out a home. The OpenAI API helps interpret requests. Buyers control which preferences apply.

**Day 2.** Show what changed since the last visit. In the simulation, a Marina Pinnacle apartment drops from AED 2.30M to AED 2.24M. The buyer can revisit that home and decide whether to book a viewing without repeating both searches. PF can use corrections to improve ranking and recurring questions to identify missing listing details.

**The hypothesis is that the more progress a buyer makes on Property Finder, the more valuable their next visit becomes.**

## Who benefits?

- **Home Buyers** can find homes within budget, spot opportunities they might otherwise miss, and understand what makes a property worth considering.
- **Property Investors** can compare gross rental yields and recent sales to assess whether now is the right time to buy.
- **Sellers** could benefit from greater visibility among returning buyers, generating more relevant enquiries and opportunities for viewings.
- **Owners** can use buyer demand insights to make more informed pricing decisions with their broker and reduce time on market.
- **Renters** could find suitable rental properties with less effort in a future rental version (outside the current prototype scope).

## How I’d test and scale

**Target a 5% lift in Buy sessions per buyer on days 1–7.** Randomly split 1% of eligible Dubai mobile buyers between current and proposed search. Keep inventory and notifications equal. Include buyers who never return.

A **5% increase in sessions** translates into 50,000 additional sessions per million eligible return sessions. Test whether agent renewals and upgrades cover additional AI and delivery costs before full rollout.

If the uplift reaches 5% and is statistically significant, progressively expand exposure to 10%, then 50%. Validate commercial impact before full rollout and expansion into other markets. Check that more buyers return. Protect seven-day enquiry conversion and enquiries per 1,000 buyers. Where measurable, track the share of enquiries that lead to two-way conversations. Pause if extra visits mainly reflect repeated query corrections.

## Prototype scope & limitations

| Coverage | What reviewers see |
| --- | --- |
| UX Scope | Day 1 & Day 2 experience for **Buy & Invest** Intents. |
| Real content sample | 288 ready apartments - a subset of real listings: Dubai Marina (108 2-3 BDR), JVC (120 studios and 1 BDR) and Arjan (60 studios and 1 BDR). |
| Real Investment data sample | Sampled for target areas (Dubai Marina, JVC, Arjan). Real asking prices, DLD sales from 2025–26 and rental registrations from June–December 2026. Gross yield excludes vacancy and ownership costs. |
| Real AI API Calls | The OpenAI API helps interpret natural-language requests and translate them into editable search preferences. Filtering and ranking operate directly on the available inventory. |
| Other synthetic data | Generated descriptions and simulated agents, badges, map pins, viewing history and overnight updates. No enquiries leave the app. |

**Try the prototype:** Complete a search on Day 1, refine your preferences, save or hide properties, then switch to Day 2 to experience the return journey.
