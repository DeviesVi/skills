# Finding businesses and checking omissions

Use for discovery, watchlist refreshes and repeat screens. A company-specific follow-up can go directly to its evidence. Respect a defined universe, explicit filters and as-of dates. A purely quantitative request can finish with verified filter results. For [recovery screens](shareholder-recovery.md#mixed-cases-and-screens), use a realizable recovery mechanism and impediments to payment in place of a compounding thesis.

## Establish the comparison set

- Save the starting list independently of the results. Describe its sources and biases. Start with listings, indices, relevant suppliers or peers where accessible. For a curated sample, name major blind spots and look beyond familiar holdings. Keep exclusions with reasons, dates and missing data. Use stable issuer keys across listings, distinct security keys for prices and currencies, and separate share classes where rights differ.
- For repeat work, look for relevant watchlists, earlier research, price deferrals and unresolved leads in the available conversation or supplied workspace. Reconcile each with the new scope, including omissions, renames and delistings. Carry forward the earlier thesis, decisive question or valuation trigger, and what changed or remains unverified. Distinguish earlier research from a prior quote list. If history is unavailable, say so. Keep out-of-scope names separate. Historical interest confers no ranking preference.
- Run a fresh discovery pass before comparing it with prior picks. Record whether each name surfaced independently or only via reconciliation. Look for at least one credible alternative to the emerging shortlist.

## Discover before narrowing

1. Map how customers buy, who chooses, who pays and who bears failure costs. Search across industry labels for recurring economic mechanisms. Examples include mandatory workflows with costly migration, installed equipment with repeat consumables, route density, a trusted specification, scale purchasing shared with customers, or a distribution network with productive partners. Ask who keeps the savings and what could let another party take them. Include local analogues and less visible suppliers.
2. Give every in-scope issuer a first pass appropriate to the mandate. A product description can generate a hypothesis. Pair the proposed mechanism with a discriminating check such as renewal economics after repricing, same-store returns after expansion, incremental capital per new customer or cash retained after replacement spending. Mark inference and shared group assumptions. A ticker, sector label or multiple alone counts only as inventory. Preserve missing or inconclusive rows.
3. Build the research queue from those operating leads **and** independent price or change signals. Describe the actual selection rule and tie-breaks before final ranking. Include durable but optically expensive candidates, temporarily depressed cash generators, and possible traps as relevant. Follow the best leads across requested markets and material mechanisms. Investigate sparse groups before closing. Avoid forced winners, mechanical sector quotas and a hidden list of preferred symbols.
4. Check the decisive claim against a dated operating fact and a credible failure mode. Compare a substitute or overlooked peer on the same economics. For stronger conclusions apply [operating research](operating-research.md) and [investment philosophy](investment-philosophy.md), including incentives and capital allocation. Test the strongest adverse evidence. If resources limit depth, identify the untouched remainder and what could change priority. Do not claim those companies failed.

## Reach two decisions

- **Would I want the business?** Identify who repeatedly pays, why alternatives lose, the cash cost to defend the position, and what would break the case. Distinguish an attractive business awaiting price from an unverified lead.
- **What would I pay?** Follow [market data](market-data.md) and [valuation discipline](framework.md#valuation-discipline). Relate normalized distributable cash to today's price and test implied growth against the same operating evidence. Account for acquisitions needed for growth and avoid counting buybacks twice. Show the assumption or price that would change the decision. A price signal without these checks stays provisional. Evidence about one listing can inform business quality for another, but price conclusions need their own basis.
- Report durable ownership candidates separately from current price opportunities. The latter can be empty. For a refresh, explain additions, removals, unresolved prior names and material changes. Provide a reusable, dated decision record for large screens. Keep research data in the user's working area, outside the installed skill.

## Audit before reporting

Reconcile the input to all stages and exclusions. Show both issuer and security counts when they differ. Inspect thin or untouched markets and business groups, including ones with a single familiar pick. Challenge the cutoff with a plausible omitted company, an unfamiliar peer, and a prior deferral when available. Test whether a different price would change only the valuation judgment if operations were unchanged. Check that research depth follows evidence rather than membership in the output list. Repair avoidable gaps, then label unresolved gaps clearly in the [output](report-template.md#screening-output).

For tabular runs, use the included read-only [checker](../scripts/audit_screen.py) or equivalent reconciliation. Run from the skill directory with UTF-8 CSVs. Extra columns can carry display names, dates, links, prices and narrative detail.

```sh
uv run python scripts/audit_screen.py universe.csv decisions.csv --prior prior.csv
```

- Universe headers are `security,issuer,market,group`. Keep one row per security. The group is a discovery lens.
- Decisions contain `security,stage,reason`. Use `excluded` for a scope exclusion, `inventory` for untouched, `lead` for a hypothesis, `checked` for operating evidence, or `valued` for tested pricing. Each lead or deeper row supplies `mechanism,test`. Checked and valued rows add `evidence,quality`. Valued rows add `price_view,valuation_basis`. Use substantive evidence and dated references. Keep provisional pricing in a separate field. Record the actual reason for each disposition.
- Optional prior CSV has an `issuer` column. Record a `prior_update` on a corresponding decision, including excluded rows for previous names outside scope. Match aliases before running.
- Nonzero exit indicates missing or inconsistent records. Investigate warnings about untouched coverage even on success. The checker tests bookkeeping only. Read the evidence and challenge the decisions separately.
