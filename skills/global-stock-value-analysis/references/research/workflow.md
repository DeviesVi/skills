# Company Research & Valuation Workflow

Use this submodule for single-stock analysis, deep dives, operating due diligence, valuation, deep-value / shareholder recovery, third-party rating reconciliation, company news, risk/governance reviews, peer comparisons, and Pass 2 investigation of companies selected under the [screening workflow](../screening/workflow.md).

## Scope & Task Routing

Infer the security, market, language, and research depth from the request. For a broad single-stock request, investigate underlying operations and deliver a Stock Note; a concise presentation is never permission to skip material verification. Ask only when unresolved ambiguity would materially change the security or conclusion; otherwise state a reasonable assumption and proceed. Honor narrow follow-ups and length requests without restarting a full report.

| Task | Default output | Load when needed |
| --- | --- | --- |
| Broad single-stock analysis | Stock Note | [Operating research](operating-research.md), [report templates](report-template.md), relevant [framework](framework.md) checks |
| Deep dive / full investment memo | Full Investment Memo | Operating research, report templates, framework, [investment philosophy](investment-philosophy.md), and sibling [business-human-dynamics](../../../business-human-dynamics/SKILL.md) when human/incentive/counterparty forces are material |
| Operating due diligence (products, capacity, customers, supply chain, moat) | Operating Research Memo or focused answer | Operating research and report templates |
| Fair value or feasibility | Valuation-Focused Note or focused answer | Framework valuation rules + operating research to test material forecast drivers |
| Asset-backed / finite-life shareholder recovery | Focused recovery assessment | [Shareholder recovery](shareholder-recovery.md) and [operating cash checks](operating-research.md#connect-operations-to-earnings-and-shareholder-cash) |
| Why a rating or valuation differs | Reconcile the rating and test the disputed assumption | [Third-party ratings](market-data.md#third-party-ratings-and-valuation-reports) |
| Company news, earnings, catalysts | News-Aware Value Memo | Report templates and [news and events](news-events.md) |
| Downside, accounting, governance, risk review | Risk Review | Report templates, framework risk checks, and sibling `business-human-dynamics` for role/incentive/agency stress tests |
| Peer comparison | Comparison Output | Report templates, operating research, and comparable framework metrics |
| Focused follow-up, single metric, or explicit short answer | Direct answer | Only the reference needed for that question |

- **When entering from a screening handoff**: Start by attacking the recorded **hardest claim to prove** and **strongest countercase** from the first-pass reading log before opening quotes or valuation models. Verify any flagged share-class/ADR rights gaps separately.

## Hypothesis-Driven Research & Evidence Discipline

1. Form 2–4 falsifiable hypotheses about the **crux** that actually decides this investment (operating engine, competitive durability, human/capital-allocation risk, and what today's price implies).
2. Retrieve independent evidence streams in parallel when tools permit: primary filings and [market data](market-data.md), operating evidence from products/customers/suppliers/competitors/regulators/projects ([operating research](operating-research.md)), and ownership/incentive/governance disclosures.
3. Explicitly hunt for **counterevidence** and later updates to past plans. Stop when decisive questions are supported or cleanly bounded and further retrieval will mostly echo existing origins.

Core evidence checks:
- **Primary & fresh**: Use filings and official company/exchange/regulator releases for material business facts, and reliable market-data sources for prices. Verify quote timestamp, currency, latest reported period and filing date, and post-report announcements before making a current judgment; record retrieval time and timezone for price-sensitive answers. Respect information cutoffs for historical as-of analysis.
- **Provenance & status**: Trace decision-critical claims to their original source; test management assertions against independent operating evidence; distinguish repeated media coverage of one release from independent corroboration. Label entity/project scope, dates, units, and status (observed result, management guidance, third-party estimate, analyst calculation, or assumption).
- **Honest bounds**: Reconcile material conflicts instead of averaging them away. Disclose access/disclosure limits clearly without claiming exhaustive coverage. Never substitute remembered prices, invented ratios, or arbitrary forecasts for unavailable data.

## Investment Judgment & Valuation

- **Test the strongest case against your initial view.** Judge business quality and value at today's price separately. Before concluding, test the assumption most likely to reverse the valuation against financial or operating evidence. Explain what the price requires and whether the business can deliver it.
- **Investigate weak earnings in capital-intensive nonfinancial businesses.** Even for a broad stock note, retrieve comparable annual and interim cash flows and [test cash from existing capacity](operating-research.md#connect-operations-to-earnings-and-shareholder-cash) without expansion or a price rebound. Reconcile conflicting signals from earnings and cash before taking a view.
- **Match the horizon to the evidence.** Keep durable ownership as the default lens. Use through-cycle owner earnings for ongoing operations where appropriate. For realizable assets or a bounded operating life, estimate [shareholder recovery](shareholder-recovery.md). A finite equipment life alone does not establish a wind-down. Name the economic basis of the conclusion directly.
- **Integrate operating reality, human dynamics, and philosophy gates.** Connect Buffett/Munger/Duan lenses ([investment philosophy](investment-philosophy.md)) to observable evidence—circle of competence, durable moat, organizational/incentive alignment and revealed behavior under stress, owner earnings, inversion risk, and margin of safety. Compose with sibling [business-human-dynamics](../../../business-human-dynamics/SKILL.md) whenever role tensions, agency misalignment, rhetoric/timing anomalies, or counterparty constraints are decisive. Mark a stock **"too hard"** cleanly when decisive variables cannot be bounded with public evidence.
- **Valuation discipline.** Use normalized earnings for cyclical or one-off-heavy results; distinguish reported figures, management adjustments, and consensus. When P/E is meaningful, include a defensible 5-, 10-, or 20-year P/E percentile and explain the horizon choice; state earnings basis and material one-off adjustments, or use a better anchor when P/E history is inapplicable. Normalize currencies, reporting periods, accounting bases, share classes, and ADR ratios across markets.
- **Bridge drivers to cash & test implied expectations.** Build material forecasts from researched operating drivers through margins, reinvestment, financing, and ownership into cash attributable to common shareholders. Conditional tables and reverse valuations state *requirements*, not achievability—test required demand, capacity, pricing, reinvestment, and capital-return behavior before treating any case as plausible. Separate single-year peaks/troughs from sustainable levels, and avoid arbitrary probabilities or midpoint "base cases."
- **Explain the counterparty.** A low multiple alone is not a margin of safety. Before calling a stock cheap or expensive, examine *who is on the other side of the price* (institutional career/redemption constraints vs. informed insiders/industry exiting structural decay) and ensure cash leakage or governance risk is reflected in owner earnings, valuation discount, or a pass decision.

## Deliver The Answer

Finish with a clear, evidence-weighted view identifying the **1–3 decisive crux variables**, key uncertainties, and what would change the judgment. Missing optional inputs lower confidence in the affected claim rather than stalling the entire note.

Use [report templates](report-template.md) as adaptive coverage guides for substantive reports (foreground what moves the thesis; compress or omit low-signal sections rather than padding). Keep **facts, calculations/estimates, and analytical judgment** clearly separated; cite sources beside material claims with dates, units, and financial periods. Before finishing, verify the numbers driving the conclusion, material counterevidence, data freshness, and unresolved gaps—and if critical inputs remain unverified, explicitly limit the conclusion instead of manufacturing false precision.
