# Keeping your place in a long list

A log records decisions the agent has already made from [reading each business](screening.md). A short assignment needs only an ordered note. Keep research data in the research workspace. Do not start or resume work when the user has paused it.

## A resumable pass

1. Save the scope, dated list and its original order. Preserve every security and its issuer mapping. If the user changes scope or the roster changes, keep the old edition intact and reconcile the difference. Reuse the same order on resume. Never erase prior decisions to fit new evidence.
2. Read the next issuer, write the evidence and ownership decision, then proceed. Append one row per issuer, using one of its listings. Keep other listings linked in the inventory. An unread issuer has no row. A missing source gets a gap row with the attempted location and concrete next action. Track later resolutions separately with the date, new source and previous judgment.
3. Save a checkpoint with the inventory path and version, the ordered logs, last issuer attempted, first untouched issuer, gaps, any interrupted reading and the phase. Keep paused or active status explicit. When resuming, finish the interrupted reading first. If it lacks evidence, record the gap and continue in order. A completed traversal can still have unresolved gaps. Never report gaps as businesses read.
4. Preserve a snapshot of initial judgments before opening earlier conclusions or moving into deeper research. Keep subsequent evidence, reversals, price tests and listing rights in dated, linked records. Where a user asked for an early single-company exception, keep the remaining traversal position unchanged.

## Optional CSV bookkeeping

Inventory needs `security,issuer` in source order. Use UTF-8 and ISO dates. Reading log header:

```csv
security,issuer,name,read_on,source,asof,evidence,ownership,countercase,decision,reason,investigate
```

- `read_on` is the reading date. `source` identifies the document and page, section or URL. `asof` is the disclosure date. `evidence` describes an observed transaction or a decisive operating fact. Preserve other source dates inline when needed.
- `ownership` explains the payer, next purchase and economic beneficiary. `countercase` is the strongest opposing explanation or risk. `decision` is written by the agent as `deepen`, `pass`, `uncertain`, `missing` or `special`. Record why in `reason` and the concrete next check or reopening condition in `investigate`. For `missing`, record where you looked, the blocker and the next source. Leave unsupported fields empty.
- The optional read-only checker accepts one or more logs from a single pass, in traversal order. It checks identities, continuity, fields and dates and counts attempts, readings, gaps and untouched issuers. It cannot verify that someone read a document, validate a thesis, change a decision, select a company or authorize deep work.

```sh
uv run python scripts/reading_log.py universe.csv batch-01.csv batch-02.csv
```

## Historical replay

Older archives import `discover.py` and `audit_screen.py` to reproduce frozen rule-based samples. Keep those scripts solely for explicit historical replay. Do not use their signals, priorities, quotas, draws, controls or coverage status for a new pass, a restart, a shortlist or evidence of reading. Old ledgers can be reconciled after the new decisions are written.
