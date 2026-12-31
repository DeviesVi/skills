# Value Investing Framework

Use the parts relevant to the question and business. This is a set of analytical checks, not a requirement to calculate every metric or include every item in the answer. Use the optional scoring rubric only to compare already investigated businesses, never to decide which businesses to read or research.

## Research Checklist

Ground the business and financial checks in [operating research](operating-research.md). For material drivers, investigate products, customers, delivery capacity, competition, and reinvestment through relevant public sources. Ratios describe outcomes; explain the operating causes and test whether they can persist.

Business quality:
- understandable business model and revenue drivers
- circle of competence: whether the analyst can understand the business, accounting, and industry well enough to estimate value
- durable competitive advantage or switching cost
- identified moat source: intangible assets, switching costs, network effects, cost advantage, or efficient scale
- industry structure and pricing power
- customer concentration and supplier dependence
- regulatory, geopolitical, and technology disruption risk
- business model quality in Duan Yongping terms: whether the company can consistently earn good money without heroic assumptions

Financial quality:
- revenue and earnings growth over 3-10 years
- gross, operating, and net margin trend
- ROE, ROIC, ROA, and reinvestment runway
- operating cash flow, free cash flow conversion, and owner earnings after maintenance capex
- leverage, interest coverage, liquidity, and debt maturity
- dilution, share count trend, buybacks, dividends
- management quality and capital allocation record
- management culture, incentives, integrity, and treatment of minority shareholders

Valuation:
- P/E, forward P/E, P/B, P/S, EV/EBITDA, EV/EBIT, FCF yield
- historical range versus current multiple
- current P/E percentile versus the selected 5/10/20-year history, with the selected horizon and reason stated
- peer comparison using similar business models and growth profiles
- DCF for cash-generative businesses
- DDM for stable dividend businesses
- asset-based valuation for financials, real estate, or holding companies when appropriate
- scenario analysis using bear/base/bull assumptions

Risk and red flags:
- earnings growth without cash flow support
- rising receivables/inventory faster than sales
- large related-party transactions
- frequent accounting changes or restatements
- weak audit/governance signals or sudden "brake-layer" exits (unexplained CFO, chief accounting officer, general counsel, CRO, or auditor departures)
- structural principal-agent misalignment: KPI formulas rewarding revenue/scale without ROIC or cash-flow discipline, chronic buybacks merely offsetting SBC dilution, high controlling-shareholder pledge ratios, repeated discounted refinancing/resets, or persistent cash hoarding with weak minority payouts
- high refinancing need during tight credit conditions
- aggressive capitalized costs or non-GAAP adjustments
- too much reliance on leverage, refinancing, short-term price momentum, or multiple expansion
- thesis requires the analyst to understand a technology, policy, accounting treatment, or industry dynamic that is outside the circle of competence

## Scoring Rubric

Apply the [screening workflow](../screening/workflow.md) before comparing researched candidates. A composite score can obscure an outstanding business at a demanding price. Preserve separate judgments and keep unexamined inputs unknown.

Use this optional 0-5 rubric only to compare already investigated businesses. Keep ownership and price conclusions visible separately. Do not use it to decide which businesses get researched. For explicit asset-recovery or deep-value screens (Track 2 in the [screening workflow](../screening/workflow.md)), compare candidates by [shareholder recovery](shareholder-recovery.md#mixed-cases-and-screens), timing and downside, or sustainable shareholder cash yield for ongoing operations. Report unresolved claims separately. Keep governance and solvency checks.

| Category | Weight | What 5 means |
| --- | ---: | --- |
| Business quality | 25% | durable moat, strong industry position, low fragility |
| Financial quality | 25% | high ROIC/ROE, strong cash conversion, clean balance sheet |
| Growth durability | 15% | long runway with credible reinvestment opportunities |
| Valuation | 20% | attractive versus normalized fundamentals and peers |
| Risk control | 15% | few red flags, resilient downside, good governance |

Final score = weighted average. Do not let a cheap valuation override severe financial or governance risk without explicitly flagging it.

Apply a hard cap when needed:
- If circle of competence is "too hard", cap the final score at 3 unless the user only wants exploratory research.
- If governance, accounting quality, or structural incentive alignment against minority shareholders is poor and lacks credible checks, cap the final score at 3 even when valuation is statistically cheap.
- If leverage creates plausible permanent impairment, cap the final score at 3.5 unless downside protection is exceptional.

## Valuation Discipline

Use normalized fundamentals when current earnings are cyclical, temporarily depressed, or temporarily inflated.

Derive material forecast inputs from the researched operating model. Show the bridge from demand, volume, pricing, mix, utilization or customer retention to margins, reinvestment, and cash attributable to shareholders. Label guidance, third-party forecasts, analyst calculations, and unsupported inputs separately. Link to the evidence rather than choosing round-number profit or cash-flow scenarios as if they were forecasts.

When using a reverse valuation or sensitivity table, investigate whether its requirements can be achieved. Numerical plausibility is not a supported base case. Separate a temporary capital-spending trough or depreciation benefit from cash that can persist through replacement cycles. Use the [cash-flow and feasibility checks](operating-research.md#connect-operations-to-earnings-and-shareholder-cash) when ownership, asset renewal, or financing materially affects value.

**Counterparty & cash-leakage check**: Before declaring a stock cheap or expensive, ask *who is on the other side of today's price and why* (e.g., institutional redemption/benchmark-hugging constraints vs. informed insiders or industry participants exiting structural decay). Where persistent agency costs exist (real SBC dilution, empire-building reinvestment, trapped/unreturned cash), reflect them explicitly in owner earnings, governance discount, or hurdle rate (compose with sibling [business-human-dynamics](../../../business-human-dynamics/SKILL.md) when human/counterparty forces are a primary valuation driver).

Common methods:
- DCF: best for companies with visible cash generation.
- Owner earnings: useful for mature companies with recurring maintenance capex.
- Relative valuation: useful as a cross-check, not the sole conclusion.
- P/E percentile: useful for judging where today's market multiple sits versus the company's own history, but only after checking whether earnings are positive, representative, and comparable.
- Sum-of-the-parts: useful for conglomerates, platforms with separable segments, or holding companies.
- Book value or tangible book value: useful for banks, insurers, and asset-heavy financials.

Always state the valuation anchor:
- earnings power
- free cash flow
- book value
- dividends
- asset value
- strategic optionality

## P/E Percentile Discipline

When P/E is economically meaningful, include 5-year, 10-year, or 20-year P/E percentile data in the valuation section. Select one primary horizon and explain the reason. Add other horizons only when they materially change the interpretation.

Horizon selection:
- Use 5 years for newly listed companies, businesses whose model or accounting base changed materially, firms after major restructuring/M&A, or sectors where older history is not comparable.
- Use 10 years as the default for established companies with at least one normal business cycle and reasonably comparable earnings data.
- Use 20 years for mature, long-listed businesses where multiple cycles are relevant and the business mix/accounting regime remains comparable enough.

Interpretation rules:
- Low percentile means statistically cheap versus the company's own history, not automatically undervalued.
- High percentile means statistically expensive versus history, not automatically a sell if growth, margins, or capital returns structurally improved.
- Exclude material one-off or non-operating distortions before calculating or interpreting the percentile. Typical examples include tax provisions or tax benefits, impairments, litigation costs, restructuring charges/gains, government subsidies, asset disposal gains/losses, and accounting-policy changes.
- When using an adjusted or normalized P/E percentile, tell the user what was adjusted and whether the adjustment is sourced, estimated, or approximate.
- For cyclical, loss-making, financial, commodity, or one-off-heavy companies, downweight P/E percentile and prefer normalized earnings, book value, EV/EBITDA, or asset-based methods as appropriate.
- If percentile data is unavailable, stale, or computed from inconsistent sources, label it unavailable and avoid substituting an unsupported guess.

## Thesis Update Rules

When new information appears, ask:
- Does it change normalized revenue, margin, reinvestment runway, or terminal value?
- Does it change balance-sheet risk or probability of dilution?
- Does it reveal management quality or governance problems?
- Does it change the competitive advantage or industry structure?
- Does it create a time-bound catalyst without changing intrinsic value?

If the answer is no, classify the item as sentiment/noise or a monitoring item.

Before finalizing, invert the thesis:
- What has to go wrong for intrinsic value to be materially lower?
- Is that failure mode already visible in operations, incentives, accounting, or industry structure?
- Would a long-term owner still want the whole business at this price?
