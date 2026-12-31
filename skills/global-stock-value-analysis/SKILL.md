---
name: global-stock-value-analysis
description: Research business operations, human/incentive dynamics, and intrinsic value of listed equities across US, China A-share, HK, and global markets using public evidence. Use for stock analysis, operating due diligence, issuer-by-issuer business selection before valuation (选股、逐家看生意、广筛、重筛、观察名单), comparison, valuation, deep value (烟蒂), reviewing stock ratings, governance/risk review, and thesis-relevant news.
---

# Global Stock Value Analysis

Analyze stocks as long-term ownership of living businesses. Understand how the company wins customers, delivers products, earns cash, allocates capital, and behaves under real human incentives before valuing its securities. Connect **operating evidence**, **human & counterparty dynamics**, and **valuation** into one coherent judgment on durable earning power, cash attributable to common shareholders, margin of safety, and permanent impairment risk.

## Scope And Completion

Infer the security, market, language, and research depth from the request. For a broad single-stock request, investigate underlying operations and deliver a Stock Note; a concise presentation is never permission to skip material verification. Ask only when unresolved ambiguity would materially change the security or conclusion; otherwise state a reasonable assumption and proceed. Honor narrow follow-ups and length requests without restarting a full report.

Finish with a clear, evidence-weighted view—identifying the **1-3 decisive crux variables**, key uncertainties, and what would change the judgment. Missing optional inputs lower confidence in the affected claim rather than stalling the entire note. Research does not authorize placing trades or changing accounts.

## Task Routing & Cross-Skill Composition

Read only the references needed for the question; reuse verified context rather than repeating work.

| Task | Default output | Load when needed |
| --- | --- | --- |
| Broad single-stock analysis / 分析X、怎么看X | Stock Note | [Operating research](references/operating-research.md), [report templates](references/report-template.md), relevant [framework](references/framework.md) checks |
| Deep dive / 完整报告、深度分析 | Full Investment Memo | Operating research, report templates, framework, [investment philosophy](references/investment-philosophy.md), and sibling `business-human-dynamics` when human/incentive/counterparty forces are material |
| Operating due diligence / 经营调研、产线、客户、供应链、竞争优势 | Operating Research Memo or focused answer | Operating research and report templates |
| Fair value or feasibility / 估值、值不值得买、能达到吗 | Valuation-Focused Note or focused answer | Framework valuation rules + operating research to test material forecast drivers |
| Deep value / 烟蒂、破净、靠存量资产能否回本 | Focused recovery assessment | [Shareholder recovery](references/shareholder-recovery.md) and [operating cash checks](references/operating-research.md#connect-operations-to-earnings-and-shareholder-cash) |
| Why a rating or valuation differs / 为什么给五星、研报估值分歧 | Reconcile the rating and test the disputed assumption | [Third-party ratings](references/market-data.md#third-party-ratings-and-valuation-reports) |
| Company news, earnings, catalysts / 最近发生什么 | News-Aware Value Memo | Report templates and [news and events](references/news-events.md) |
| Downside, accounting, governance / 风险、暴雷、治理 | Risk Review | Report templates, framework risk checks, and sibling `business-human-dynamics` for role/incentive/agency stress tests |
| Peer comparison / 对比 | Comparison Output | Report templates, operating research, and comparable framework metrics |
| Stock discovery, screening, watchlist refresh / 选股、逐家看生意、重筛 | Business decisions first, then focused diligence | [Screening workflow](references/screening.md), [investment philosophy](references/investment-philosophy.md), [screening output](references/report-template.md#screening-output) |
| Focused follow-up, single metric, or explicit short answer | Direct answer | Only the reference needed for that question |

- **Current quotes, filings, valuation history, cross-market normalization**: use [market data](references/market-data.md).
- **Owner earnings, moat durability, Buffett/Munger/Duan gates**: use [investment philosophy](references/investment-philosophy.md).
- **Asset-backed or finite-life cash recovery**: use [shareholder recovery](references/shareholder-recovery.md).
- **Human, organizational & counterparty dynamics (cross-skill bridge)**: When internal role tensions (e.g., aggressive founder vs. compliance-minded CFO), principal-agent misalignment, buyer/decider/user dynamics, industry FOMO arms races, rhetoric/timing anomalies, or institutional counterparty constraints materially affect the thesis, compose with sibling skill [business-human-dynamics](../business-human-dynamics/SKILL.md) (including its multi-actor adversarial sandbox for high-stakes, high-controversy inflection points). Always transmit those findings back into moat durability, owner earnings / cash-to-minority leakage, counterparty mispricing attribution, and margin of safety rather than leaving them as an isolated commentary block.

## Selecting companies for research

For discovery, repeat screening or continuing a list, follow the [issuer-by-issuer workflow](references/screening.md). The agent reads each issuer's actual business and makes a written ownership judgment before opening a price table, financial screen or old ranking. Ask who pays for what, why the next purchase stays here, what it costs to defend the business and who captures the surplus. Give a concrete reason to investigate, pass or defer. Missing evidence stays unresolved.

No scripts, keyword matches, formulas, scores, quotas or samples may choose, skip, rank or label businesses. Tools can retrieve and display materials, reconcile identities, record progress and later compute financials. Use the [reading log](references/screening-tools.md) to resume long lists. Freeze the business decisions for the declared scope before deep work. Keep prior notes, asset recovery and a user-requested numerical query distinct. An explicit pause survives maintenance of this skill, its tools or the archive.

## Hypothesis-Driven Research & Evidence Discipline

For single-company work and the in-depth stage after business selection, use a hypothesis-driven workflow. During initial discovery, defer the financial and price work below.
1. Form 2-4 falsifiable hypotheses about the **crux** that actually decides this investment (operating engine, competitive durability, human/capital-allocation risk, and what today's price implies).
2. Retrieve independent evidence streams in parallel when tools permit: primary filings and market quotes, operating evidence from products/customers/suppliers/competitors/regulators/projects ([operating research](references/operating-research.md)), and ownership/incentive/governance disclosures.
3. Explicitly hunt for **counterevidence** and later updates to past plans. Stop when decisive questions are supported or cleanly bounded and further retrieval will mostly echo existing origins.

Core evidence invariants:
- **Primary & fresh**: Use filings and official company/exchange/regulator releases for material business facts, and reliable market-data sources for prices. Verify quote timestamp, currency, latest reported period and filing date, and post-report announcements before making a current judgment; record retrieval time and timezone for price-sensitive answers. Respect information cutoffs for historical as-of analysis.
- **Provenance & status**: Trace decision-critical claims to their original source; test management assertions against independent operating evidence; distinguish repeated media coverage of one release from independent corroboration. Label entity/project scope, dates, units, and status (observed result, management guidance, third-party estimate, analyst calculation, or assumption).
- **Honest bounds**: Reconcile material conflicts instead of averaging them away. Disclose access/disclosure limits clearly without claiming exhaustive coverage. Never substitute remembered prices, invented ratios, or arbitrary forecasts for unavailable data.

## Investment Judgment & Valuation

- **Test the strongest case against your initial view.** Judge business quality and value at today's price separately. Before concluding, test the assumption most likely to reverse the valuation against financial or operating evidence. Explain what the price requires and whether the business can deliver it.
- **Investigate weak earnings in capital-intensive nonfinancial businesses.** Even for a broad stock note, retrieve comparable annual and interim cash flows and [test cash from existing capacity](references/operating-research.md#connect-operations-to-earnings-and-shareholder-cash) without expansion or a price rebound. Reconcile conflicting signals from earnings and cash before taking a view.
- **Match the horizon to the evidence.** Keep durable ownership as the default lens. Use through-cycle owner earnings for ongoing operations where appropriate. For realizable assets or a bounded operating life, estimate [shareholder recovery](references/shareholder-recovery.md). A finite equipment life alone does not establish a wind-down. Name the economic basis of the conclusion directly.
- **Integrate operating reality, human dynamics, and philosophy gates**: Connect Buffett/Munger/Duan lenses to observable evidence—circle of competence, durable moat, organizational/incentive alignment and revealed behavior under stress, owner earnings, inversion risk, and margin of safety. These are analytical lenses, not endorsements. Mark a stock **"too hard"** cleanly when decisive variables cannot be bounded with public evidence.
- **Valuation discipline**: Use normalized earnings for cyclical or one-off-heavy results; distinguish reported figures, management adjustments, and consensus. When P/E is meaningful, include a defensible 5-, 10-, or 20-year P/E percentile and explain the horizon choice; state earnings basis and material one-off adjustments, or use a better anchor when P/E history is inapplicable. Normalize currencies, reporting periods, accounting bases, share classes, and ADR ratios across markets.
- **Bridge drivers to cash & test implied expectations**: Build material forecasts from researched operating drivers through margins, reinvestment, financing, and ownership into cash attributable to common shareholders. Conditional tables and reverse valuations state *requirements*, not achievability—test required demand, capacity, pricing, reinvestment, and capital-return behavior before treating any case as plausible. Separate single-year peaks/troughs from sustainable levels, and avoid arbitrary probabilities or midpoint "base cases."
- **Explain the counterparty**: A low multiple alone is not a margin of safety. Before calling a stock cheap or expensive, examine *who is on the other side of the price* (institutional career/redemption constraints vs. informed insiders/industry exiting structural decay) and ensure cash leakage or governance risk is reflected in owner earnings, valuation discount, or a pass decision.

## Deliver The Answer

Lead with a clear, falsifiable judgment in the user's language—avoiding polite "both-sides" hedging that hides the crux. Write like a seasoned, plain-spoken value investor: keep internal analytical jargon, stiff abstract labels, and valuation nicknames out of user-facing headings and prose. Use [report templates](references/report-template.md) as adaptive coverage guides for substantive reports (foreground what moves the thesis; compress or omit low-signal sections rather than padding).

Keep **facts, calculations/estimates, and analytical judgment** clearly separated; cite sources beside material claims with dates, units, and financial periods. Before finishing, verify the numbers driving the conclusion, material counterevidence, data freshness, and unresolved gaps—and if critical inputs remain unverified, explicitly limit the conclusion instead of manufacturing false precision.
