# Reading Log & Resumable Pass Bookkeeping

Use a reading log to record ownership judgments already made under the [screening workflow](workflow.md). A short ad-hoc list needs only an ordered note. Store all research rosters, logs, and checkpoints inside the **research workspace**—never inside the skill directory. Do not start or resume a pass while the user has paused it.

## Resumable Pass Protocol

1. **Freeze the roster**: Save `scope.md` (track, pool-construction method & natural blind spots, retrieval date and source self-reported date if different, ordering notes) and `universe.csv` in source order with every listing mapped to a stable `issuer` ID. If scope or roster changes later, preserve the previous edition intact and document the diff rather than overwriting history.
2. **Append one row per issuer**: Read the next issuer in order, write its evidence and decision, then move on. Use one listing per issuer in the log; keep sibling share classes linked via `universe.csv`. An untouched issuer has no log row.
3. **Record multi-listing rights gaps without duplicating reads**: When encountering a second listing of an already-read issuer (e.g., an ADR or H-share with a missing deposit agreement or different voting/dividend rights), do **not** add a duplicate business-reading row to the log. Record the per-listing rights gap in `universe.csv` (e.g., the `rights_notes` column) or the scope/checkpoint note for later verification during research.
4. **Track `missing` gaps and repairs cleanly**: When materials remain inaccessible after trying alternate official channels, or are wrong-entity/contradictory on identity, write a `missing` row naming the attempted sources, blocker, and concrete next source—leaving unsupported evidence fields empty. If a later attempt still fails, append a dated follow-up `missing` row documenting the new source tried. When evidence is finally found, append a dated resolution row (never erase the original gap row).
5. **Reconciling uncertain issuer merges**: If two rows start with temporary distinct issuer IDs (`TBD-...`) and are later proven to be the same issuer, freeze the prior edition and its logs as an archived segment and record the alias reconciliation note when cutting the updated roster edition.
6. **Checkpoint & pause handoff**: Record the roster path/version, chronological log files, last security attempted, open gaps, first untouched security, any interrupted document/page, and explicit `paused` or `active` status. On resume, finish any interrupted reading first; if still lacking evidence, record `missing` and proceed in order. A completed traversal can still have unresolved gaps—never report gaps as completed readings.

## CSV Schema & Conventions

- Encoding: UTF-8 (with or without BOM), LF line endings, ISO dates (`YYYY-MM-DD`).
- **`universe.csv`**: Required columns `security,issuer` in source order (optional columns such as `name`, `rights_notes`, `market`, `notes` are preserved). Use market-qualified codes that preserve leading zeros (e.g., `HK:00700` or `00700.HK`, `SH:600519`, `US:AAPL`).
- **Log files (`log-001.csv`, `log-002.csv`, ...)**: Must include all 12 standard headers:

```csv
security,issuer,name,read_on,source,asof,evidence,ownership,countercase,decision,reason,investigate
```

| Field | Requirement |
| --- | --- |
| `security`, `issuer` | Must strictly match `universe.csv`. |
| `name` | Human-readable company display name (required non-empty; may use a clear localized name such as Chinese short name even if `universe.csv` holds an English exchange short name). |
| `read_on` | Actual reading date (`YYYY-MM-DD`); must be non-decreasing across chronological logs. |
| `source` | Primary document and locator (page, section, or URL) read—or attempted sources for `missing`. |
| `asof` | Disclosure date (`YYYY-MM-DD`, `<= read_on`). When multiple disclosures support one reading, put the **latest cited disclosure date** in `asof` and record earlier disclosure dates inline in `source` or `evidence`. Leave empty for `missing`. |
| `evidence`, `ownership`, `countercase` | Required for `deepen`, `pass`, `uncertain`, `special`: observed transaction/operating fact, owner economics (payer/repeat/surplus), and strongest opposing explanation. **Must be empty for `missing`.** |
| `decision` | Written by the agent: `deepen`, `pass`, `uncertain`, `special`, or `missing`. |
| `reason`, `investigate` | Company-specific disposition reason and the concrete next check, reopening condition, or next source to try (`missing`). |

## Read-Only Progress Checker (`scripts/reading_log.py`)

Run the standalone checker from the **research workspace** directory containing `universe.csv`, pointing to the installed skill's `scripts/reading_log.py`. Pass zero logs (day-0 roster check) or one or more chronological log files from the same pass; add `--json` for structured output:

```sh
# macOS / Linux (Antigravity install path)
uv run python "$HOME/.gemini/config/skills/global-stock-value-analysis/scripts/reading_log.py" universe.csv log-001.csv log-002.csv

# macOS / Linux (Codex install path, optional --json)
uv run python "$HOME/.codex/skills/global-stock-value-analysis/scripts/reading_log.py" --json universe.csv log-001.csv
```

```powershell
# Windows PowerShell (Antigravity or Codex install path)
uv run python "$env:USERPROFILE\.gemini\config\skills\global-stock-value-analysis\scripts\reading_log.py" universe.csv log-001.csv log-002.csv
uv run python "$env:USERPROFILE\.codex\config\skills\global-stock-value-analysis\scripts\reading_log.py" universe.csv log-001.csv log-002.csv
```

The checker is strictly read-only and contains **no investment logic**. It validates schema, listing-to-issuer mapping, traversal continuity, chronological dates, and `missing`-row hygiene, and prints bookkeeping counts (`listings`, `issuers`, `attempted`, `read`, `gaps`, `untouched`, `first_untouched`, `last_attempted`, `open_gaps`). It cannot verify reading quality, validate a thesis, rank companies, or authorize deep work.

## Price-Free Operating Quality Pool Builder (`scripts/quality_pool.py`)

For Track 1 Option A (Targeted Discovery), `scripts/quality_pool.py` fetches **strictly accounting-only** 5-year disclosures (zero share prices, market cap, P/E, P/B, or dividend yield) across China A-shares (`cn`), US NYSE/Nasdaq via SEC EDGAR XBRL with targeted `companyfacts` repair (`us`), and Hong Kong Main Board (`hk`), applying the 4 non-financial guardrails plus the isolated bank branch.

Default `--mode broad` follows a **high-recall junk-filter** design (filters out obviously poor businesses while tolerating 1 outlier year so strong companies are not falsely excluded; occasional borderline entries are filtered out during Pass 1 reading). Pass `--mode strict` only when a tighter, every-single-year hurdle core pool is explicitly wanted:

```sh
# Default high-recall broad pool (recommended); run from the research round directory
uv run python "$HOME/.gemini/config/skills/global-stock-value-analysis/scripts/quality_pool.py" --end-year 2025 --out pool-full.csv --json

# Optional tighter every-single-year core pool, or single market without banks
uv run python "$HOME/.codex/skills/global-stock-value-analysis/scripts/quality_pool.py" --mode strict --market us --end-year 2025 --no-banks --out pool-us.csv --json
```

```powershell
# Windows PowerShell
uv run python "$env:USERPROFILE\.gemini\config\skills\global-stock-value-analysis\scripts\quality_pool.py" --end-year 2025 --out pool-full.csv --json
```

`quality_pool.py` is **strictly a Step 0 candidate-pool narrow-down tool**: it outputs neither prices nor rankings nor investment verdicts. Every company taken from its output into `universe.csv` must still undergo price-blind, primary-filing Pass 1 reading before advancing to Research.
