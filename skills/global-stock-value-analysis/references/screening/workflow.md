# Screening & Business Discovery Workflow

Use this submodule for stock discovery, issuer-by-issuer business reading, watchlist refreshes, and explicit asset-recovery screens. Keep durable-business screening isolated from valuation tools: do **not** load `references/research/` valuation, quote, or scoring files during a first-pass business read.

## Step 0: Choose the Track & Build the Candidate Pool

Every screening task belongs to one of **two tracks** based on the investment objective:

### Track 1: Durable Business Screening (Default — Business First, Price Blind)

**Core rule: Pool building can be fast; judging businesses can never cut corners.**

Decide how to construct the candidate pool (`universe.csv`) for this pass, and record the exact pool source, retrieval date, source self-reported date (if different), ordering, and **natural blind spots** in `scope.md`:

- **Option A — Targeted Discovery (fastest path to high-quality leads)**: Narrow a broad market to roughly 10–40 high-probability issuers *without touching stock prices or valuation multiples*, then read every issuer in the pool blindly:
  1. **Multi-year operating quality pre-focus (price-free, high-recall junk filter)**: Filter strictly on multi-year operating results with **zero** share price, market cap, P/E, P/B, or dividend-yield inputs. **Core principle: pre-screening exists to remove obviously poor businesses first, not to render final verdicts.** Allowing a few mediocre or cyclical firms to slip into the candidate pool is completely acceptable because Pass 1 primary-filing reading will filter them out; over-tightening thresholds risks falsely dropping great businesses and shrinking the pool too far. Prefer **capital-structure-neutral guardrails** that tolerate a single outlier year (`4 of 5 years` + 5-year average/cumulative checks by default; use a strict every-single-year hurdle only when a smaller core pool is explicitly wanted):
     - *Debt service instead of total-liability ratio*: Use long-term debt / operating income (`≤ 4.5x` broad / `≤ 3.5x` strict) or net finance expense / operating profit (`≤ 15%` broad / `≤ 10%` strict) rather than capping total liabilities/assets, which mistakenly drops negative-working-capital and heavy-buyback compounders (e.g., Apple, Mastercard, Moody's, Home Depot).
     - *Asset-return floor + negative-equity carve-out*: Pair a forgiving asset-level floor (`5Y avg operating profit / assets ≥ 6%` with 4/5 years `≥ 5%` broad, or `≥ 8%` every year strict—blocks low-ROA financials without killing Costco, Midea's IPO-cash year, Tencent's single dip year, or goodwill-heavy acquirers) with `5Y avg ROE ≥ 12%` (4/5 `≥ 10%` broad; `≥ 15%` every year strict) **OR** `(equity ≤ 0 AND operating profit / assets ≥ 12%–15%)` (catches buyback-inverted equity like McDonald's while blocking distressed firms).
     - *Split cash generation from growth reinvestment*: Filter out chronic cash burners and paper-profit traps (`4/5 years OCF > 0`, `5Y OCF / NI ≥ 70%`, and `5Y cumulative FCF > 0` or high-reinvestment carve-out `5Y OCF / NI ≥ 100%` AND `5Y avg operating profit / assets ≥ 12%`) while distinguishing light-cap FCF, high-reinvestment compounders (e.g., Alphabet, Copart, Old Dominion, Texas Instruments), and steady reinvestors so one-off CapEx expansion years are not falsely eliminated.
     - *Dedicated bank branch (isolated from industrial rules)*: Never loosen industrial ratios to fit banks. Screen banks separately on multi-year `ROA` (`5Y avg ≥ 0.85%`, capped `≤ 4.5%` to block non-bank tech), `ROE` (`5Y avg ≥ 10%` broad / `≥ 12%` every year strict), solid equity/assets (`6.5%–18%`), and 5-year net non-dilutive `BPS` compounding (allowing a single macro/AOCI bond-mark dip year such as 2022 in broad mode so leaders like JPMorgan are not dropped)—verifying NPL ratio, provision coverage, CET1, and deposit cost in Pass 1 filings.
     - The optional stdlib helper `scripts/quality_pool.py` (see [reading log & tools](reading-log.md#price-free-operating-quality-pool-builder-scriptsquality_poolpy)) automates this CN/US/HK pre-focus with zero price fields (`--mode broad` by default, `--mode strict` optional). Always log exact mode, cutoffs, and remaining blind spots (early reinvestment phases, heavy M&A goodwill, 20-F IFRS filers, and cyclical-peak profitability) in `scope.md`.
  2. **Business-model prototype or value-chain mapping**: Start from a proven durable archetype (toll booths, mandatory testing/certification/compliance, high-switching-cost workflows, proprietary consumables, local monopolies) or one understood company, and pull its global direct competitors and bottleneck ecosystem suppliers.
  3. **High-density external or event leads**: Spin-offs, temporary industry dislocations, key customers/suppliers uncovered in filings, or respected long-term holdings. Disclose prior exposure honestly; someone else's ownership is a lead, never evidence.
- **Option B — Full-Order Blind Slice (systematic circle-of-competence expansion)**: Take a bounded, finishable structural slice of a dated official exchange or index roster (e.g., an index constituent list, exchange tier, industry cohort, or explicit contiguous code/alphabetical range) and read every issuer in exact source order with **zero pre-filtering** (no ratios, losses, keywords, vector similarity, scores, quotas, or random draws). Disclose source-order bias (e.g., ticker/IPO-date or alphabetical ordering) so unread segments are never mistaken for covered. This catches hidden businesses that quality pre-focuses miss.
- **Overlay when refreshing an existing watchlist**: No separate workflow is needed—apply 3 extra checks on top of Track 1:
  1. Account for **every** prior issuer explicitly (including delistings, suspensions, ticker changes, and prior deferrals).
  2. Separate **operating changes since the prior date** from **price changes** (a price move alone never alters a business verdict).
  3. Hold prior favorites to the exact same primary-evidence bar as unfamiliar issuers.

#### Strict Track 1 Boundaries

- **Keep OUT of Pass 1**: Share prices, market cap, valuation multiples (P/E, P/B, EV/EBITDA, dividend yield), stock charts, financial ranking tables, prior ratings/favorites, and automated labels. If supplied in the prompt, set them aside, disclose prior exposure, and never claim a blind test on familiar names.
- **Allowed INSIDE Pass 1**: Filing-level **business economics** inside the issuer's primary report—segment revenue/profit mix, unit economics, gross/operating structure, working-capital and maintenance-capex intensity, customer/supplier concentration, and observed capital-allocation actions (cash retention, M&A, dilution, payouts). Use these facts directly to answer Question 3 ("what stays with the owner?").
- **Zero automated verdicts**: Code/data tools may gather the declared roster, apply a user-requested *price-free* operating pre-focus (for Option A, with exact cutoffs and blind spots logged in `scope.md`), reconcile identities, fetch/display documents, and check the reading log. Never let scripts, keyword matches, vector similarity, scores, or quotas decide `deepen`/`pass`/`uncertain`/`special`, skip issuers inside the frozen pool, rank businesses, or replace reading primary filings.
- **Clean listing mapping**: Keep every security on its own row (`security` with market prefix/suffix preserving leading zeros) mapped to a stable `issuer` ID. Read a multi-listed business **once** on its first appearance; record per-listing share-class/ADR rights gaps and uncertain identity flags in `universe.csv`'s `rights_notes` column rather than duplicating rows in the log or guessing merges.

### Track 2: Asset & Cash Recovery Screening (Finite-Life / Asset-Backed Track)

Use this track only when the user **explicitly** asks for an asset-backed / finite-life recovery screen or a specific numerical query/filter where comparing verifiable assets or remaining operating cash against common market cap is required to surface leads:
- Keep completely separate from Track 1's price-blind passes (separate folder/ledger; never mix into a paused Track 1 pass).
- Record the exact universe, snapshot date, selection criteria, and coverage/data gaps.
- Hand off leads directly to [shareholder recovery](../research/shareholder-recovery.md) for net-proceeds or remaining-cash modeling, minority-cash governance checks, and downside stress-testing. A low P/B or trailing cash yield is never a verdict by itself.

## Step 1: Read One Issuer, Then Write Its Judgment

Work through the frozen pool in order, including unfamiliar and unattractive issuers. A batch is a contiguous place to pause, with no quota for how many companies advance. Resume from the recorded position—never from an old ranking.

### Calibrating Pass 1 Depth vs. Pass 2 Diligence

- **Primary source standard**: Open an issuer-specific primary disclosure (latest annual/interim report business overview, MD&A, segment notes, official product/contract/regulatory filings) and read the relevant passages in context. Verify identity, disclosure date, and the economic engine that actually drives earnings. Downloading files, reading search snippets, or writing a research question does **not** count as reading.
- **Alternate access before `missing`**: If a direct PDF/IR URL fails (e.g., HTTP 403 or timeout), try an alternate official channel (exchange filing portal, company IR page, or browser/PDF fetch) before recording `missing`.
- **Keep Pass 1 as owner triage**: Read enough primary context to support a grounded disposition without turning every clearly unattractive business into a multi-hour Pass 2 audit. A clean rejection (`pass`) can take one or two concrete sentences grounded in a primary passage. Reserve heavy third-party triangulation (customer tenders, competitor/supplier interviews, plant-by-plant capex schedules, executive stress-history audits) for Pass 2 ([operating research](../research/operating-research.md)), unless a concise primary document already supplies the decisive fact.

### Four Owner Questions

Reconstruct a real transaction in plain language, calibrated to the business model:

1. **What am I buying?** Name the material product/service, end user, selector, and payer. What problem or loss makes spending worthwhile, and how does the company charge? For a multi-segment group, identify the real economic engine and what other divisions consume.
2. **Why would the next order, customer, or unit of capital stay here?** Trace actual renewal, replacement, reorder, or retention mechanics against credible alternatives (switching vendors, doing it in-house, or doing nothing). Distinguish repeat category demand from attachment to *this* supplier. Ask what happens on a price increase or new procurement cycle.
3. **What stays with the owner?** Use filing-level business economics to judge competitive pressure, buyer/channel power, maintenance/working-capital/reinvestment burden needed to stand still or grow, and observable capital-allocation or governance behavior under pressure. Mark unknown culture or management behavior as unknown.
4. **Would I want to own this if trading stopped for years—and what is the strongest countercase?** Name the strongest reason against the initial impression and the concrete, verifiable fact that would reverse it. Separate temporary trouble from a structurally poor bargain.

Adapt Questions 2–3 when the business is not a standard B2B repeat-order supplier:
- *B2B workflow / industrial consumables*: switching friction, re-qualification time, buyer vs. user split, compatible-substitute risk.
- *Consumer / retail / brands*: habit and pricing power vs. promo-driven volume, channel inventory, mature-store economics.
- *Capital-intensive / cyclical / resources*: cost-curve position, reserve or asset life, sustaining capex through the cycle, capital discipline.
- *Financials / insurers*: funding-cost edge, underwriting/credit discipline, regulatory capital, tail-risk incentives.
- *Holdings / regulated healthcare / asset-heavy / run-off*: parent access to subsidiary cash, approval/reimbursement exclusivity, or finite-life / realizable-asset basis (`special`).

### Quality Bar & Common Evidence Traps

- A favored business (`deepen`) requires positive primary evidence of a persistent advantage, a plausible route to owner surplus, a credible failure mode, and a specific next check. Distinguish observed facts from inference. If the reasoning still fits any competitor after swapping the company name, revisit the source or mark `uncertain`.
- **Evidence traps to reject**: A listing venue mentioned in a financing notice, "non-recurring" in an accounting footnote, an unlaunched subscription pilot with no signed terms, a generic fee phrase misread as renewal/lock-in, same-batch retesting misread as cross-batch customer retention, cyclical peak margins mistaken for a moat, or a vendor profile describing a different entity. Always verify the full sentence and actual transaction.

## Step 2: Record the Decision Before Moving On

The agent writes every judgment before touching the next issuer. Use an ordered note for short lists or the [reading log](reading-log.md) for long/resumable passes. No minimum number of selections—an empty shortlist is completely valid.

| Decision | Criteria and consequence |
| --- | --- |
| `deepen` | Primary evidence suggests the issuer can keep customers and leave surplus for owners. Name the **single hardest claim** to test next. |
| `pass` | A concrete structural obstacle makes long-term ownership unattractive. Name what would have to change. A weak quarter alone is insufficient. |
| `uncertain` | The business is partly understood, but one decisive claim remains unverified, outside circle of competence, or primary filings contain conflicting/ambiguous figures (retain both locators rather than marking `missing`). Name the exact missing or conflicting fact. |
| `missing` | Primary materials remain inaccessible after trying alternate official channels, or are contradictory on entity identity/unrelated to the issuer. Record the attempted sources, blocker, and concrete next source. Keep separate from completed readings; leave unsupported evidence fields empty. |
| `special` | A separate, identifiable asset recovery, liquidation, finite right, or corporate event warrants attention. Name the mechanism, beneficiary, and realization obstacle. Keep out of the durable-business list. |

## Step 3: Freeze, Reconcile, Curate Watchlist (Optional), and Hand Off to Research

- **Freeze before deep work**: Save dated first-pass decisions, sources, and gaps for the declared pool before opening old rankings, current prices, or deep research. If paused or interrupted, save the exact checkpoint and stop; explaining the method or maintaining files does **not** resume a paused pass. Honor an explicit user request to investigate a named company or a completed subset earlier without altering the remaining traversal position.
- **Compare & reconcile without numerical ranking**: Compare written cases on the same ownership questions and highlight the most consequential differences. Reconcile prior notes, delistings, changed listings, omissions, and surprising exclusions—always preserving the original judgment and appending the dated evidence behind any revision. A prior favorite must meet the same standard as any newcomer.

### Optional Pass 1.5: Price-Blind Watchlist Curation

When a completed Pass 1 leaves too many `deepen` issuers for immediate single-stock deep dives—or when the user asks to distill a long-term operating watchlist before evaluating prices—add a **price-blind** curation pass using the owner-quality lens in [investment philosophy](../research/investment-philosophy.md) (still zero share prices, multiples, charts, or valuation files):

- **Re-verify from primary filings, not summaries alone**: Review every `deepen` issuer in the frozen pool (deduplicating cross-listed entities while preserving sibling listing codes and share-class/ADR rights notes). For high-conviction or disputed names, verify latest annual and interim primary filings directly before placing them; on large pools, combining specialist passes with an independent red-team challenge helps surface overlooked leaders and strip out brand bias.
- **Separate active tracking into three readable tiers** (use clear, self-explanatory labels across prose, tables, and watchlist CSVs—avoid opaque code-like slugs such as `tier1_core`, `tier2_bench`, `tier2_risk_watch`, or `excluded_*`):
  1. **Core Watchlist**: Understandable, repeatable customer demand, durable moat, reliable owner-earnings conversion after sustaining reinvestment, and acceptable capital/governance discipline—businesses you would be comfortable owning if the market closed for years. Top priority for Pass 2 operating verification.
  2. **Candidate Watchlist**: Credible retention or franchise strength, but one concrete unresolved proof (e.g., post-incentive margins, debt-funded buybacks, channel inventory, or M&A discipline) blocks Core status. Record the exact falsifiable evidence needed to promote or drop it.
  3. **Explicit-Risk Leaders**: High-barrier industry leaders carrying an explicit structural overhang—heavy CapEx arms races, technology transitions, policy/geopolitical restrictions, cyclical swings, customer concentration, or control/governance constraints. Do **not** blindly discard strong franchises for having visible risk, and **never** mix them into light-capital Core Watchlist compounders. Every entry must explicitly record:
     - the moat and **specific structural risk**,
     - **3 falsifiable leading operating red flags** observable in periodic filings or operations before headline earnings break, and
     - the **operating boundary separating panic mispricing from thesis failure ("falling knife")**—market panic only triggers a fresh operating check; simultaneous deterioration across multiple red flags, permanent customer defection, sustained reinvestment outstripping owner cash, or minority-cash impairment disqualifies dip-buying.
- **Keep outside the three active tiers**:
  - **Deferred**: Businesses leaving active tracking, labeled plainly by the single primary gate that failed (e.g., `Deferred: Fragile Moat`, `Deferred: Concentration or Policy`, `Deferred: Cyclical or Heavy CapEx`, `Deferred: Governance or Capital`, `Deferred: Outside Circle`) plus the concrete operating evidence that would reopen them.
  - **Special Situations**: Keep `special` finite-life, asset-recovery, or corporate-event cases in a separate appendix with event/expiration checkpoints—never blend them into the durable-business tiers.
- **Watchlist governance**: Mark all curated entries `Pending Deep Dive` until they pass Pass 2 operating diligence; a price drop alone never promotes a company across tiers—only verified operating, capital-allocation, or governance evidence does. Preserve historical snapshots and record dated revision reasons.

### Handoff Contract to Research

- **Handoff contract to the Research submodule**: For each advancing issuer, pass forward:
  1. The written business thesis and primary locator(s),
  2. The **hardest claim to falsify** (the first hypothesis for [operating research](../research/operating-research.md)),
  3. The strongest countercase (plus the explicit structural risk, 3 leading red flags, and panic-vs-thesis-failure boundary for Explicit-Risk Leaders), and
  4. Any unresolved share-class rights or disclosure gaps.
- Once handed off to [research workflow](../research/workflow.md), attack the hardest claim first using company and independent customer/competitor/supplier/regulator evidence (plus sibling [business-human-dynamics](../../../business-human-dynamics/SKILL.md) when incentives or governance are decisive). Estimate sustainable owner earnings—or [shareholder recovery](../research/shareholder-recovery.md) for `special` cases—and **only then** open current [market data](../research/market-data.md) to test implied expectations and downside. Keep great but expensive businesses visible on the watchlist.

## Screening Output

Present screening results honestly to the real depth achieved:
- Lead with businesses advancing to deeper work (`deepen`), explaining why each could remain worth owning through a difficult year—or state cleanly that none qualified. Include a concrete operating fact with locator, the strongest reason the thesis could fail, and the decisive next check.
- List `special` situations, `uncertain` items, `pass` summaries (with concrete structural reasons and reopening conditions), and `missing` data gaps in separate groups. Never count `missing` gaps as completed readings or eliminations.
- State the exact track, pool-construction method and blind spots, snapshot/source dates, total listings, unique issuers, read count, gap count, and untouched count (with exact resume point for partial batches).
- Keep initial business verdicts free of price calls. If the user also requested price/valuation work after business selection (or in a Track 2 recovery screen / watchlist refresh), present subsequent operating verification and valuation conclusions in a separate section with dates, assumptions, counterevidence, margin of safety, and what would change the view.
