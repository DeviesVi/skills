---
name: global-stock-value-analysis
description: Research business operations, human/incentive dynamics, and intrinsic value of listed equities across US, China A-share, HK, and global markets using public evidence. Contains two isolated submodules—(1) business-first stock screening, watchlist curation, and asset-recovery screens, and (2) single-stock or comparative research, operating due diligence, valuation, shareholder recovery, rating reconciliation, governance/risk review, and thesis-relevant news.
---

# Global Stock Value Analysis

Analyze listed equities as long-term ownership of living businesses. This skill is split into **two isolated submodules**—**Screening** and **Research**—so issuer discovery is never anchored by stock prices or valuation tools, while single-stock diligence and valuation stay focused.

## Submodule Routing & Context Isolation

Load **only** the submodule required for the current request. Reuse verified context rather than repeating work.

| Request type | Submodule to load | Strict boundary |
| --- | --- | --- |
| Stock discovery, issuer-by-issuer screening, watchlist curation/refresh, asset-recovery screen | [Screening workflow](references/screening/workflow.md) (and [reading log](references/screening/reading-log.md) for long/resumable lists) | **Isolation rule:** During a first-pass durable-business read—and during optional price-blind watchlist curation—do **not** load `references/research/` valuation, quote, or scoring files (curating an operating watchlist may use [investment philosophy](references/research/investment-philosophy.md) strictly as a price-free ownership lens). Hand off to Research only after the declared scope's decisions are frozen, or when the user explicitly requests an early single-stock exception or an explicit asset-recovery screen. |
| Single-stock analysis, deep dive, operating due diligence, valuation, shareholder recovery, rating reconciliation, news/events, risk/governance review, peer comparison | [Research workflow](references/research/workflow.md) plus only the needed specialist reference(s) below | Keep screening traversal state and paused lists untouched. Do not auto-count an ad-hoc single-stock report toward an active screening pass. |

Direct specialist references inside the **Research** submodule (load alongside [research workflow](references/research/workflow.md) only when relevant):
- **Operating due diligence & operating-to-cash checks**: [operating research](references/research/operating-research.md)
- **Valuation rules, P/E percentile, risk checks, comparison rubric**: [framework](references/research/framework.md)
- **Buffett / Munger / Duan gates & moat durability**: [investment philosophy](references/research/investment-philosophy.md)
- **Asset-backed or finite-life shareholder recovery**: [shareholder recovery](references/research/shareholder-recovery.md)
- **Fresh quotes, filings, P/E percentile data, third-party rating reconciliation**: [market data](references/research/market-data.md)
- **Recent news, earnings reactions, catalysts**: [news and events](references/research/news-events.md)
- **Substantive report formats**: [report templates](references/research/report-template.md)

## Cross-Skill Bridge: Human & Counterparty Dynamics

Keep sibling skill [business-human-dynamics](../business-human-dynamics/SKILL.md) standalone and load it whenever real human incentives, role tensions (e.g., aggressive founder vs. compliance-minded CFO), buyer/decider/user splits, executive rhetoric/timing, governance checks, or institutional counterparty constraints materially move the thesis (including multi-actor simulation for high-controversy turning points). Always translate those findings back into moat durability, owner earnings / minority cash leakage, counterparty mispricing attribution, or a pass decision—never leave them as isolated commentary.

## Shared Evidence & Communication Invariants

Apply these rules across both submodules:
- **Primary, dated provenance**: Ground material business facts in primary filings and official company, exchange, customer, supplier, or regulator disclosures; verify timestamps for current prices and events. Never treat search snippets, downloads, or repeated media reprints as verified primary reading, and never fabricate missing data.
- **Facts vs. estimates vs. judgment**: Separate observed facts, calculations/estimates, and analytical judgment clearly. Reconcile material conflicts instead of averaging them away, and state honest limits ("too hard" / missing evidence) when decisive inputs cannot be verified.
- **Plain-spoken owner voice**: Make a clear, falsifiable call using self-explanatory labels across prose, headings, and records—no opaque code-like slugs (such as `tier1_core` or `tier2_bench`), polite "both-sides" hedging, internal jargon, or valuation nicknames.
- **Scope, length, and pause respect**: Match requested depth and length without skipping material verification. Never place trades or modify accounts. An explicit screening pause survives maintenance of this skill, its tools, or the research workspace.
