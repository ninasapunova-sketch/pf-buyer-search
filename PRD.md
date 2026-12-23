# Dubai Buy | One search across two visits

**Product owner** Nina Sapunova · [Decision brief](ONE-PAGER.md) · [Implementation boundaries](RFC.md)

## Decision and scope

Prioritise return sessions among mobile buyers comparing ready apartments in Dubai. Give a buyer with a fixed budget and flexible space needs one editable search. On the next visit show what changed against that search. Protect the quality of enquiries. Invest uses the same interaction model with different evidence.

A buyer who sees no meaningful changes should be able to leave quickly. Never manufacture urgency. Demonstrate time passing with clearly labelled controls. Exclude production alerts, real leads, rental and valuation journeys, account sync, forecasts and live collection from the demo.

### Build order and decisions

| Order | Deliverable | Exit condition |
|---|---|---|
| P0.1 | Freeze the feed and implement one filter function | Validate §5. The same applied criteria yield identical ordered IDs on every surface. |
| P0.2 | Build welcome, search, results and details without credentials | Pass the first visit in §§1–4. The complete manual route works when the AI endpoint is unavailable. |
| P0.3 | Add saved criteria, activity and Day 2 | Match §6 from both direct entry and a real first visit. Reset removes all seeded and user decisions. |
| P0.4 | Apply Invest calculations and disclosure | Reconcile one card per cohort with the underlying market file. Changing intent restores Buy intact. |
| P1 | Enrich interpretation and listing evidence | Fail closed on absent evidence. Verify usability without model access before enabling optional services. |

### State contract

Keep one record per intent. Track applied criteria, pending draft, saved search, last search, saved IDs, hidden groups, viewed IDs and reviewed updates separately. The same home can be saved without saving a search. Apply commits the draft once. Cancel discards it. Undo restores the previous applied criteria. An explicit edit supersedes a conflicting suggestion. Never silently relax a hard limit for a preference.

On first transition to Day 2 use the saved search, otherwise the last applied search, otherwise an editable example. Reopening Day 2 retains the return baseline. Keep simulation separate from source facts. A zero result is valid and editable. A failed request offers Retry. Only Reset should intentionally clear both intents within a visit.

## 1. What a buyer should see

A visitor starts Day 1 from a short introduction, chooses Buy or Invest, searches by area or describes a need, and can evaluate a property without losing the search. Day 2 answers “What changed since I last looked?” using the same criteria and decisions. The entire journey must work in one browser session without an account.

The product hypothesis is that a buyer who can see meaningful changes to a shortlist will return within seven days, without a decline in genuine enquiries. The initial audience is Dubai residents buying a ready home for themselves, often with a move-in deadline. A ready building can contain a tenanted apartment. Keep those facts separate.

**First review criterion.** In a five-second test, someone unfamiliar with the prototype should be able to point to where they would search by area, recognise that they can describe a need in ordinary language and see a home they could open. On a 390 × 844 screen aim for the complete first card and roughly half of the next.

## 2. One build, two explicitly different experiences

| Entry | Content and controls | State |
| --- | --- | --- |
| Shared link at / or /inventory | Welcome opens once per page load. Use animated Scout sparkles with a reduced-motion fallback, one value sentence, a Day 1 and Day 2 explanation, Start exploring and Preview Day 2. Lead with “A search that gets to know you.” | Start in Buy. Keep independent history per intent for the visit. Reset clears it and returns to Welcome. |
| Controls | Separate the dark Demo, Day 1, Day 2 and Reset strip above the product on both desktop and mobile. Offer Welcome, Day 1, Day 2 and Reset without adding demo buttons to product navigation. | Support a direct Day 2 example. Keep Rent visible but show a sale-only notice and Go to Buy action instead of rental inventory. Transactions and New projects have explanatory screens. The separate /demo route may use fixtures. |

Use the bundled PF logo and Scout artwork. Keep search in the first product row. Use the viewport rules below for layout.

### Viewport and visual contract

- **Desktop** at 700 px wide and 560 px high or larger uses a single centred iPhone 14–sized viewport, 390 × 844 CSS px, with a rounded near-black 10 px rim, soft shadow and cool light-grey surround. Scale both axes together to fit the window, up to full size. Preserve hit targets and clip dialogs, sticky bars and bottom navigation inside the screen.
- **Phones** fill the available dynamic viewport with no decorative bezel or double status bar. Respect safe areas. Only filters, carousels and comparisons scroll horizontally. Test 360, 390 and 430 px widths, a short laptop window and a tall monitor.
- **Hierarchy** from top to bottom is search and bell, a single horizontal chip row, result count and sort, then a single column of homes. Show Map and Ask AI together above the slim translucent bottom bar. Properties is active in PF red. Follow with New projects, Activity and Account. When homes are hidden, show Hidden with a count beside the result total and provide the same group manager in Activity. Activity opens saved homes. Mark unavailable actions clearly. As results scroll, move the Map and Ask AI group from centre to right and replace the Sort pill with a small sort control beside the bell. Reverse at the top.
- **Density** target a 44 px search pill, 30–34 px visible filter chips and comfortable touch areas. Use light surfaces, restrained elevation, consistent icon weight and space before dropdown chevrons. Preserve spacing between rows. Keep card text and controls accessible under the floating navigation by providing enough bottom scroll space.

## 3. Make AI discoverable within familiar search

| Control | Required behaviour |
| --- | --- |
| Intent | Inside the left end of the field, use compact, aligned type and a chevron. Menu order is Rent, Buy, Invest. Default Buy. Switching restores each intent’s criteria and clears pending proposals. Typed rental searches show the same notice and action. |
| Search | One field supports area, community, building and free text. The bell at top right opens notifications. Favourites remain on cards and in Activity. |
| AI cue | Use the Scout sparkle with balanced space on each side, a fine animated gradient outline and soft header light, purple at left and orange at right. Persist the light, sparkle and outline after selection, scrolling, editing, clearing and returning. A location changes only the field text. Keep the field white and the visual treatment light. No competing AI panel. |
| Prompt | Start with “Search in your own words”. Mix area-led examples such as “Marina spacious 2 bdr” and “JLT near the metro” with human needs. Invest uses rental yield, budget and price per m² language. Never submit rotating text as a query. |
| Filters | Provide the filter icon with an active count in the field **and** All filters at the end of the scrollable row. Both open the same editor. Provide Price, Bedrooms, Property type, Completion, Category, My preferences and Clear filters when relevant. Keep the field and row consistent on Day 2 and after Clear. |

### The Day 1 contract · Search and refinement

**Primary action.** Show the matching count and open results directly for a recognised complete query. Enter follows the primary action. Offer Filters alongside for optional review. Keep incomplete text editable. Never navigate while the buyer types.


#### Screen 1 · Search

- Keep the field focused at the top under **Search**, with a thin gradient edge, sparkle, clear-text control and a separate close button. Placeholder “Search an area or describe a home”. Below it, use a slim Rent / Buy / Invest selector synced to the current intent. The home screen keeps the compact inline selector. Taps must never produce a red focus border. Keep a visible keyboard-only cue.
- Keep the search field, intent row and primary action anchored. Only the middle content scrolls. Keep the CTA above the keyboard and within the safe area. Typing and clearing must preserve the caret. Close discards the draft.
- Empty input shows **Properties near me** and a tappable sentence example. Request location only on an explicit tap. If denied or unavailable, keep manual area entry. The prototype checks proximity to Dubai Marina only, with a 4 km approximation.
- Prioritise matching area, community and building names for a prefix. Selecting a suggestion adds a removable coral chip and leaves the field ready for another area or need. Deduplicate aliases. An exact area with no property constraints shows **What matters to you?** with optional examples and **＋ Add area**. Never require an answer. Keyboard Search on an exact location shows matches. The full AI card, including its example text, icon and padding, focuses the existing field. Recompute suggestions on each edit. Complete a partial phrase or append a new phrase to the editable text, retain focus and selected areas, update the count and omit already expressed preferences.
- If the user specifies a need before a location, ask **“Which area or community should we search?”** and show the preference as a removable purple chip. **Choose area · N properties** keeps that preference and focuses **Search area or community**. After this prompt the buyer may select one or more areas or explicitly choose **Filters for all areas · N properties**. Do not infer the buyer’s location from the currently visible listings.
- Unknown text such as “Drgt” stays editable. Show a specific no-area message with spelling guidance. Never return an empty location error for a recognised preference. A known location outside coverage gets a clear inventory message instead of a spelling error.

#### Screen 2 · Filters

Dismiss the keyboard. Show Back, Filters and Close. Keep selected locations, Add area and recognised criteria visible above the price range, multi-select bedrooms, property type and expandable controls for size, timing, kitchen, sort and unverified needs. Allow a return to free text with the current draft. Back preserves the edits. Reset restores broad defaults for the selected intent. Close cancels. The persistent bottom action is **Show N properties**. Invalid bounds must be explained and cannot be submitted.

#### Screen 3 · Results

Commit once. Use the same location names, active chips, result count, sort and history across the field, structured filters and Ask AI. An unsupported area such as JLT alone returns zero with an explanation. A combined Dubai Marina and JLT search keeps both chips, counts Marina listings once and discloses the coverage gap. Do not relabel Marina listings as JLT. Real photographs have no “Listing photo” badge. Keep the fallback disclosure.

#### Decision rules for any input

1. Keep the committed search separate from the editable draft. Resolve the transaction intent, a set of places, hard constraints, ranked preferences and unverified details independently. Run recognition over the latest input against the draft. Never assign a flow by matching one complete phrase.
2. Normalise common spelling variants, case, punctuation, room numbers, AED amounts and aliases. Resolve longer place names before shorter ones. “JLT” and “Jumeirah Lake Towers” are one community. “Dubai Marina” must not also select Dubai. Include building names from the current inventory.
3. Treat **Buy** as intent, **Apartment** as a property requirement and **I like open kitchens** as a preference. “Must have” strengthens the requirement. Retain an unverifiable wish for follow-up. Keep explicit criteria through subsequent turns and let buyers remove each chip independently. A new unrelated term never resets the whole draft.
4. Derive the next state from the combined draft and typed text. Resolve ambiguous inputs before applying. An unfinished place prefix opens suggestions. Needs without scope prompt for an area. A place alone invites optional detail. A place with a preference opens results on submission regardless of entry order or whether the preference came from typing or a suggestion.
5. Locations combine with OR. Independent hard filters combine with AND. Deduplicate by stable listing ID. Evaluate the same inventory, selected intent and hidden homes for preview and results. A preference alone may change order but never the total. Count actual data, including zero, with correct singular/plural. Never encode fixture totals in the UI.
6. Show a count on actionable results buttons. Before scope selection show the available all-area total. For an incomplete prefix request area selection. Once a scope is selected, count just that scope. Counts update after each edit, removal, intent change and reset. The final count must equal the number of result cards. A partial input or unknown text cannot quietly run an unrelated search.

#### Acceptance examples

| Input | Before submission | Filters and next action |
| --- | --- | --- |
| Dubai Marina | Offer optional details and Add area. | Preserve selected areas. Leave type open. |
| I like open kitchens | Show Open kitchen preferred and explicitly request area or community. | After area selection show the counted results action. Keep Filters optional. Test the reverse order and completing “Open kit” then appending “Near metro”. |
| I want an apartment in JLT | Show JLT and Apartment. Skip the optional question. | Prefill both. Show zero and the coverage explanation for this snapshot. |
| I want to buy in JLT | Resolve Buy and JLT. Offer the same optional details as a place selection. | Type remains open. The buyer may add Dubai Marina or continue with JLT. |

Test paraphrases and changed word order beyond the four inputs. On the December snapshot, “three bedrooms under AED 2,300,000 in Dubai Marina”, “Dubai Marina 3br apartment up to 2.3m” and “3-bed flat in Dubai Marina 2.3 million” each return 27 homes in an unmodified Buy session. Recalculate expected counts when data changes. Verify 2 and 3 together return 108, removing 2 gives 33 and Rent opens the sale-only notice. Test closing without applying, editing an area after choosing a preference, going back from Filters, keyboard-only input and the shortest supported viewport.

### Ask AI inside results

Ask AI opens a contextual sheet with the current search, the conversation and suggestions. Use the same local interpretation rules. Show exploratory proposals with before and after terms, counts of additions and removals, Apply and Cancel. Ranking changes say “Same homes, new order”. Cancel preserves the previous search. A manual edit invalidates stale proposals. No external model or agent contact is required.

### Results controls

Keep one row for the result count, Save search bookmark and Sort. Fill the bookmark when saved. Store the search in Activity independently of subsequent edits. Offer Undo briefly after a change. Clear filters resets the search. Show My preferences once in the horizontal filter strip with a sparkle and move it to the front when active.

Anchor translucent rounded menus to intent, property type, bedrooms, completion, category and sort. Mark selections with checks. Show inventory counts beside applicable choices, including zero. Price opens a sheet with a histogram based on the remaining criteria, two sliders, editable AED bounds, Clear all and a counted primary action. Keep the full editor available from both filter entry points. A second tap closes the same menu. Anchor its tip to the visible part of the chip, recalculate on horizontal movement and remeasure after changing Bedrooms. Style keyboard focus on the visible pill.

### Filter and interpretation rules

- **Completion status** stays visible in the scrollable filter row and Filters even with Ready-only inventory. Default to both. Show counts for Any, Off-plan and Ready under the other active constraints. Accept the same choices in free text. Allow zero-result searches and offer switching to Ready without losing other criteria. Completion is independent of occupancy.
- **Multi-select stays open.** In the Bedrooms shortcut and All filters, allow 2, 3 or both in any order. Highlight each selection and update the count while editing. Clear all resets the shortcut group. Dismissing the shortcut commits the selection. In the full editor Any resets the group, Show homes commits once and Close discards the draft. A single-choice sort may close immediately.
- Model price bounds, bedrooms, building, area, completion, timing, kitchen preference, exclusions, sort and unresolved needs in one search object per intent. A conditional bedroom rule is distinct from selecting both bedroom counts. Preserve unrelated constraints when changing one field.
- Numeric hard filters require a known value. Unknown occupancy and layout belong under Needs confirmation when relevant. Show what needs checking. Prefer open kitchens ranks open, unknown, then closed among otherwise equivalent matches. A must-have excludes confirmed conflicts. Never infer attributes from an illustration.
- Keep the active search, saved snapshot, seen listings, saves, hides, gallery positions and review status distinct. Use stable listing IDs. Neither price nor display rank identifies a listing.

| Buyer input | Expected outcome |
| --- | --- |
| “3 beds in Dubai Marina up to AED 2.3M” | Prefill three bedrooms and an inclusive cap. Show the matching count before results. Equivalent manual filters yield identical IDs and order. |
| “I could compromise if it’s spacious” | Ask what size works for a two-bed. “Over 140 m²” keeps three-beds and adds two-beds strictly above 140. Compare unrounded areas. |
| “Move in by March” | In the worked scenario show 31 March 2027 as an editable deadline. A lease through June fails. Unknown dates stay unresolved. |
| “Walk to the beach” | Keep the request visible. If walking data is missing, ask for confirmation from the agent. Never invent a walking time. |
| “What if I increase my budget by 10%?” | Preview AED 2.30M to AED 2.53M against the same inventory. Leave other rules untouched. |
| “Better value” or “Compare my favourites” | Clarify lower total price versus more space per dirham, or compare saved homes. Let the buyer choose another home if fewer than two are saved. |

## 4. Listing cards and decisions

- A rounded white card starts with a large edge-to-edge gallery, approximately 3:2. Use three swipeable images when available, active dots, desktop arrows and keyboard controls. Keep individual carousel positions through re-renders. Opening detail shows the same home, cover and order.
- Put a compact, translucent sample agent badge at upper left and a contextual Ask AI sparkle at upper right. Stack occasional Verified and publication age at lower left. Make the simulated status explicit in the demo. Store an opening timestamp by stable ID, then replace age with Last viewed and elapsed time. Scrolling past a card is not a view. Never repeat bedrooms on the photo.
- Below the gallery show AED price, Hide listing beside the heart, building, community, property type, beds, baths and m². Reserve unit price for investment analysis. Keep Call and WhatsApp. With no expressed property criteria the card stays quiet. Otherwise give concise separate lines for confirmed matches and unknowns, using a checkmark with green and an information icon with amber. For example, “Kitchen layout isn’t listed”. Tap the reason or sparkle to ask about that unit.
- A heart updates Activity. For Hide, offer reasons drawn from the listing plus free text and a single-listing action. Preview the number and exact rule before expanding to similar homes. Never infer an unsupported attribute. Keep each hide action and its approved expansion in a distinct collapsed group with a reason and count. Offer Undo, Restore group and individual restore. Closing the dialog must preserve every group independently. Clearing search filters preserves hidden decisions.
- Compare aligned price, area, bedrooms, kitchen, occupancy and open questions. Provide an editable agent question. Label all contact actions as previews and never send a message, place a call or report a successful enquiry.

### Browsing and refinement

Open focused Ask AI from the entire recommendation panel. Preserve individual suggestion actions. Show **Enhance your search** after a few cards, periodically in long lists and at the very end. Compute candidates from the active merged search. Skip duplicates and zero-result changes. Show the resulting count before applying. For two bedrooms, offer adding three without changing budget. Where occupancy is evidenced, offer excluding tenanted listings. Unknown occupancy stays unknown.

My preferences is a sparkle chip promoted to the front when active. Lead with Current and Proposed summaries, a plain-language field and a preview action. Visually group exceptions such as larger two-bedroom alternatives with AI. Follow with structured controls and a pinned counted action. Relative dates include end of month, one month, three months and six months. Present unresolved free text as questions for the agent. Explain that questions do not exclude homes.

### Property and map

Use a full-screen detail view with a swipeable gallery, Back, Save and Ask AI, then price and fact panel, brief personalised bullets, an expandable generated description and structured details. Cover both fit and limitations. State where original details are unavailable. Keep sample agent, Call and WhatsApp fixed above the safe area. Preserve the list position and never make real contact.

Use attributed static map snapshots for Dubai Marina, JVC and Arjan. Let users switch between matching communities and scope pins and map questions to the selected area. Label grouped pins illustrative, let each open its matching listings, and return to List with the same filters. Offer one-tap questions on opening map chat. Preserve map aspect ratio at every width. Map chat handles area context, transit, waterfront access and current asking prices. Avoid precise walking claims. Keep the floating chat free of technical demo instructions.

## 5. Data and image contract

Use 288 ready apartments. Marina has 75 two-bedroom and 33 three-bedroom homes. JVC has 60 studios and 60 one-bedroom homes. Arjan has 30 of each. Studio is zero. Unknown is a separate value.

Resolve every gallery by galleryId and positions 0–2. Check 864 slots against 859 distinct JPEG digests. Preserve legitimate repeats and the cover position through sorting, filtering and reloads. Use the same asset on cards and detail. If delivery fails, recover the matching bytes or show an unavailable state. Never borrow another home's images. Confirm rights before adding or redistributing assets.

The shared link must work in a fresh signed-out browser. Keep credentials, raw records, original paths and private storage permissions server-side. Scope access to the preview. Use robots.txt, noindex metadata and X-Robots-Tag. These deter indexing but do not make a shared link private. On a feed error offer Retry. Never switch silently to sample inventory.

Keep source descriptions intact. Store generated text in Supabase buyer_demo_copy keyed to listings.id. Only approved fields reach the browser through a keyed snapshot. Validate prices, area, rooms and building for each row. Regenerate when listing facts change. Treat explicit source mentions of kitchen and occupancy as listing claims. Unknown data never becomes a positive match by inference.

## 6. Return visit and investment journey

Restore the header and criteria according to the state contract. A saved search remains separately accessible. Direct entry uses an editable Marina example. Prioritise a light gradient card with a small sparkle, concise title, current criteria, three equal-width counters with aligned numbers above labels, a Review N updates button with See all updates for history and a My preferences shortcut alongside the existing filter chip. Use “Since your last visit” for any elapsed interval.

Simulate changes on eligible IDs without changing source data. For up to nine matches distribute New, Price drops and Updated events. Clearly distinguish simulation. Use only one counter row. Leave saved homes in Activity and place an All results link underneath. Never promote a single arbitrary listing in the overview. Use sample viewing times only for unchanged homes, and prioritise actual visits. Keep the card under 208 CSS pixels on a standard phone. Provide All results on the overview. Opening or marking a home reviewed updates unread counts. Empty searches must have a route back to edit.

### Invest

Use DLD sales for the same community and bedroom count. Compare median AED/m² from 1 January through 19 December in 2025 and 2026. Require at least ten usable sales in each period. Exclude lease-to-own transactions. Calculate the percentage change before rounding. Show both medians, sample sizes and dates in detail. Keep declines separate from positive matches. Support price growth in sorting, search, Ask AI and return visits. Changes in the mix of sales affect this measure. Never describe it as an individual property return or forecast.

Keep separate Buy and Invest filters, activity and return state. Carry Invest through area examples, prompts, listing explanations, AI chat, detail, comparison and Day 2. Compare asking price per square metre with the DLD median sale price per square metre in the same community and bedroom group. Show median total sale price separately. Show fees, tenancy, vacancy and financing as diligence questions.

Let the visitor model annual rent and a minimum gross yield. Compute 100 × assumed annual rent / asking price. Default to the median annual rent for the same area and bedroom count. Use supabase/demo_market.sql and export aggregates only. Show sample sizes and dates for sales and rents. Allow a common manual rent override and restore medians when cleared. Rank Highest yield by unrounded estimates. A request for rental yield without a threshold uses a visible example threshold of 6%. Label all scenarios and distinguish them from rental contracts, predictions and net returns. Use the same values for counts and cards. Return to the exact criteria on Day 2.

## 7. Release gates

| Test | Pass condition |
| --- | --- |
| First glance | At 390 × 844 the bell, inline Buy, AI cue, scrollable filters, count, first home and part of the next home are visible. The layout is consistent after Clear and on return. |
| Viewports | Check 360, 390 and 430 px phones plus 1280 × 720 and 1440 × 960 desktops. Verify actual taps on the scaled frame, horizontal swipes, keyboard entry, safe areas and reduced motion. |
| Search parity | Compare classic-only, language-only and mixed flows. Change the cap to AED 2.2M manually after the size exception. Confirm Ask AI retains both. Test 140 versus 140.1 m², cancellation and Undo. |
| Intent and filters | Check Rent → Go to Buy, then Invest → Buy. Check labels, data source and state isolation. Choose both bedroom counts, then remove 2 without closing the editor. Verify counts against data. |
| Mapping | Run the gallery check against the served API. Require all 288 ordered triples and 859 distinct verified originals. |
| Recovery | Test slow images, missing bytes and a failed feed. Retry must preserve the buyer’s criteria. |
| Return | Verify direct entry, personalised return, empty inventory, category drill-down, all updates, Invest scenarios, review status and reset. Confirm that simulated changes never touch live data. |
| Handoff | Open the visitor URL on a signed-out phone. Confirm the disclosure, both days and reset without developer credentials. |

Run the [frontend checks](frontend/README.md). Treat the table as release criteria. Record failures separately from automated coverage.



## 8. How to evaluate

**Comprehension gate.** Recruit eight Dubai buyers actively looking for a home. Alternate which experience they see first. Use equivalent inventory and a budget plus a conditional space requirement. At least six must find a valid home, explain an unknown fact and identify a relevant change without coaching. Investigate every false claim before field testing.

**Field experiment.** Use the 1% allocation in the [one-pager](ONE-PAGER.md). Log assignment before rendering. Exclude staff and bots before assignment. Retain zero-return users. Count unique qualifying session IDs per assigned buyer across local calendar days 1–7 after assignment in Asia/Dubai. Require an intentional search, detail open or update review. Exclude background opens. Split sessions after 30 minutes idle.

**Proposed decision rule.** Precompute sample size from historical buyer-level variance for 80% power at a 5% relative lift and two-sided 5% significance. Power the enquiry guardrail separately and use the larger sample. Run at least two full weekly cycles and mature all cohorts seven days. Expand only if estimated lift is at least 5%, its 95% confidence interval excludes zero and the lower confidence bound for enquiry conversion difference exceeds −0.2 percentage points. Count buyers with at least one valid, deduplicated agent enquiry within seven days divided by all assigned buyers. Exclude simulated and spam contacts. A small pilot may be inconclusive. Extend recruitment before interpreting it.

**Diagnosis.** Instrument assignment, search applied, suggestion accepted or corrected, detail opened, search saved, update reviewed and enquiry confirmed. Use pseudonymous buyer and session IDs, timestamp, arm, intent, criteria categories and result count. Exclude free text. Inspect day-one and day-seven return share, zero results, enquiry validity and latency. If sessions rise alongside repeated corrections and flat update engagement, investigate friction before expanding. These events require production instrumentation.
