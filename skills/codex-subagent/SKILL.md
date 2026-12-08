---
name: codex-subagent
description: >-
  Principles, dynamic model/reasoning selection, workflow habits, and
  operational caveats for orchestrating interactive `codex` subagents via `hc`
  (herdr-core). Use whenever delegating coding, debugging, review, cluster
  compute, or quantitative optimization/research to `codex` workers. Enforces
  explicit difficulty-based selection of model, reasoning effort, and speed
  tier instead of config defaults, consolidates lead-vs-worker division of
  labor and scientific verification habits, covers `hc` + `codex` launch/wait/
  isolation/cleanup caveats, and provides flexible orchestration patterns
  (including optional hillclimber + moonshot exploration).
---

# Orchestrating `codex` Subagents via `hc`

Use this skill alongside `herdr-core` (`hc --skill`) whenever spawning or
coordinating child `codex` agents.

**Prerequisites**: Run with `hc` available and `$HC_TERMINAL_ID` set (Windows
PowerShell: `$env:HC_TERMINAL_ID`). If you have not read `hc --skill` yet in
this session, run `hc --skill` first. Examples below use POSIX shell syntax
(macOS/Linux); on Windows adjust path separators, env syntax
(`$env:HC_TERMINAL_ID`), and Codex config path
(`%USERPROFILE%\.codex\config.toml`).

## 1. Division of Labor & Research Habits

By default across projects, maintain a clean split between lead orchestration
and worker execution:

- **Lead agent (you)**: Own problem framing, prioritization, experiment and
  verification-contract design, reading (code, papers, logs, reports, rendered
  artifacts), interpreting metrics, steering/pivoting, maintaining docs/wiki/
  progress/git history, and lightweight metadata checks. Small, trivial edits
  may be handled locally at your discretion unless the repository's `AGENTS.md`
  imposes stricter separation.
- **Child `codex` workers**: Own substantial code authoring (solvers,
  benchmarks, scripts, tests, figures, HTML/JS/SVG demos/exporters) and
  computational workloads.
- **Heavy compute belongs on the cluster**: When delegating compute-heavy work
  (searches, certifications, sweeps, heavy benchmarks/tests) in an environment
  where Codex has a cluster skill (e.g., `bscc-clusters`), instruct the worker
  to submit, monitor, and retrieve jobs on the cluster rather than running them
  locally, verify outputs against the brief, and return concise metrics and
  artifact paths.
- **Child boundary**: A delegated `codex` worker executes only its assigned
  scope, does **not** recursively spawn agents via `hc` unless explicitly
  instructed, and escalates ambiguities, blockers, or unexpected findings to
  you rather than unilaterally pivoting direction.
- **User escalation threshold**: Ask the user only when a decision would relax
  an explicit requirement, alter the top-level objective, materially expand an
  agreed budget, or resolve a human permission/confirmation block.
- **Verification & scientific rigor**:
  - Treat factual premises, expected mechanisms, and claimed gains as testable;
    speak up when evidence contradicts a premise.
  - Always inspect actual files, `git diff`, logs, and reproduced outputs
    before accepting a worker's claim or summarizing to the user.
  - When a search or worker stalls, inspect what its representation or
    formulation excludes before blindly scaling effort, timeouts, or workers.
  - To attribute an improvement, vary the factor under study under matched
    conditions (inputs, seeds, budget, and untouched verification/eval code).
  - Report constructions as upper bounds, scope negative searches to their
    model and budget, and require proofs or checkable certificates for
    optimality, impossibility, or exact-distance claims.

## 2. Dynamic Model, Reasoning Effort & Speed Selection

**Never rely on defaults.** Always pass explicit `-m <model>`,
`-c model_reasoning_effort=<effort>`, and `-c service_tier=<tier>` on every
`codex` launch rather than silently inheriting `~/.codex/config.toml`.

Use your own judgment—do **not** follow a rigid hardcoded mapping. Inspect the
live catalog whenever unsure (or after CLI updates) via `codex debug models`
(or `~/.codex/models_cache.json`).

### Capability Guide (Decide Dynamically by Task)

Example model archetypes (verify current slugs and supported tiers on your
machine with `codex debug models` or `~/.codex/models_cache.json` /
`%USERPROFILE%\.codex\models_cache.json`):

- **Lightweight / mechanical** (e.g., `gpt-6-luna`): Cheap and fast for
  formatting, log parsing, small boilerplate edits, or running existing checks.
  Supports `low`..`max` (no `ultra`).
- **General engineering workhorse** (e.g., `gpt-6.2-sol`): Fast go-to model for
  routine features, tests, plotting/demo scripts, refactors, code reviews,
  tricky engineering debugging, and cluster-job workflows. Supports
  `low`..`ultra`.
- **Frontier reasoning / hard research / hillclimbing** (e.g., `gpt-6.2-astra`):
  Most capable model for hard algorithms, mathematical/QEC/solver formulations,
  deep root-cause debugging, and measurable optimization/breakthroughs.
  Supports `low`..`ultra`. *Behavioral note*: stronger when given crisp,
  verifiable specs and shielded from raw-prose user communication (read its
  diffs/logs/scores and translate cleanly for the user).
- **Visual / UI / computer use** (e.g., `gpt-6.1-terra`): Best for visual
  inspection, frontend visual debugging, and computer-use workflows. Supports
  `low`..`ultra`.

### Choosing Reasoning Effort (`model_reasoning_effort`)

- **`low` / `medium`**: Mechanical edits, boilerplate, straightforward scripts,
  routine tests, cluster job submission/monitoring.
- **`high`**: Complex engineering, multi-file refactors, careful audits,
  nontrivial debugging, or initial deep-reasoning / main hillclimbing work.
- **`xhigh` / `max`**: Hard mathematical/algorithmic problems, breaking
  plateaus after `high` stalls, or dedicated unorthodox/moonshot exploration.
- **Caution with `ultra`**: In Codex, `ultra` enables *automatic internal task
  delegation* (spawning internal subagents). It multiplies latency/cost and
  breaks strict single-agent and workspace boundaries. Prefer `xhigh` or `max`
  for pure single-agent deep thinking; use `ultra` only when internal
  self-delegation is intentionally desired and justified.
- **Start lean, escalate on evidence**: Prefer starting at a well-matched tier
  and escalating (or re-scoping) if the worker stalls rather than defaulting
  everything to maximum cost.

### Choosing Speed Tier (`service_tier`)

**Always pass `-c service_tier=<default|fast|ultrafast>` explicitly** on every
launch—never omit it (if `~/.codex/config.toml` sets `ultrafast`, omitting it
silently uses `ultrafast` on `gpt-6.2-sol` and triggers a warning on other
models).

- **Verified values** (check `codex debug models` `additional_speed_tiers` for
  per-model support):
  - **`default`** — Standard speed, baseline usage cost; supported cleanly on
    every model with zero warnings, and cleanly overrides `config.toml`. (Do
    **not** pass `standard` [emits a warning] or `flex` [HTTP 400 error].)
  - **`fast`** — Accelerated tier (`priority`, ~1.5x–2x speed, higher usage);
    advertised across current models (`gpt-6.2-astra`, `gpt-6.2-sol`,
    `gpt-6-luna`, `gpt-6.1-terra`).
  - **`ultrafast`** — Lowest latency, highest usage; currently advertised
    **only** for `gpt-6.2-sol`.
- **Check quota pacing & next reset time first**: Once per session (or before
  launching parallel/heavy batches), run the bundled stdlib script
  [scripts/codex_quota.py](./scripts/codex_quota.py) (e.g.,
  `python3 <skill-dir>/scripts/codex_quota.py` or `--json`). It reads the
  latest local rollout under `$CODEX_HOME/sessions` (zero API calls) and
  reports `used_percent`, window `elapsed_percent`, next `resets_at`,
  `time_to_reset`, and an advisory `overall_pacing` (`abundant`, `balanced`,
  or `tight`). If local session logs are inaccessible or missing, treat pacing
  as `balanced`.
- **Combine task latency sensitivity × quota pacing**:
  - **`abundant`** (usage well behind elapsed window time, window already
    reset, or near reset with ample remaining quota): Spend surplus headroom
    before reset—use `fast` on non-`sol` models (or `ultrafast` / `fast` on
    `gpt-6.2-sol`) more readily for interactive, critical-path, and
    moderate-length tasks; still keep `default` for pure background or
    cluster-wait workers where LLM latency is negligible.
  - **`balanced`** (usage tracking elapsed window time): Anchor on `default`
    for background, parallel, long-horizon hillclimbing/moonshot, and
    cluster-compute workers; use `fast` for blocking critical-path steps or
    tight interactive debugging/steering loops; reserve `ultrafast` for short,
    latency-sensitive `gpt-6.2-sol` turns only.
  - **`tight`** (`used_percent >= 80%` with hours left before reset, or well
    ahead of pace): Lock workers to `default`, avoid `ultrafast` and
    unnecessary `fast`, and keep concurrency and reasoning effort lean until
    `resets_at`.
- **Anti-pattern**: Never pass `-c service_tier=fast` just to silence a
  `config.toml` `ultrafast` warning on non-`sol` models—pass
  `-c service_tier=default` whenever standard speed is appropriate.

## 3. Mandatory `hc` + `codex` Launch Caveats

Check `hc templates` first in case a suitable user template exists (templates
must also include `--no-daemon` and explicit model/effort/speed flags). Otherwise
launch `codex` directly following these rules:

1. **Interactive only — never `codex exec` inside `hc`**: Workers must stay
   live, attachable (`hc attach`), interruptible (`hc interrupt`), and
   steerable (`hc send`) across turns.
2. **Always pass `--no-daemon` to `codex`**, otherwise Codex executes shell
   commands through its shared background daemon outside `hc`.
3. **Always place `--` before `codex`** so `hc run` never misparses Codex flags
   (`-m`, `-c`, `-s`, `-a`, `--no-daemon`).
4. **Always pass `--bg`, unique `--name`, explicit `--cwd`, and `--label` tags**
   (e.g., `--label task=<id> --label role=<role>`) for clean tracking with
   `hc ls --label task=<id>`.
5. **Pass the initial brief at launch**:
   - Provide the prompt as the final positional argument to `codex` (or via a
     template task). Do not launch bare `codex` and immediately `hc send`
     without waiting—a send during boot can be dropped.
   - If launching without an initial prompt, run `hc wait <name>` for readiness
     before `hc send`.
   - For templates, verify `first_message.sent` (`hc get <name>`). If any
     worker stalls at launch, inspect `hc get <name>` and `hc read <name>`
     first—never blindly resend.
6. **Handle workspace trust & permission blocks properly**:
   - Launching Codex in an untrusted path (including a new `git worktree`
     outside an already-trusted repo root) can pause on a trust prompt
     (`status: blocked`). Read the screen (`hc read <name>`) and resolve or ask
     the user; never blindly `hc send --force` to bypass a permission decision.
7. **Set sandbox (`-s`) to match the role**:
   - Pass `-s read-only` for reviewers, auditors, and read-only verifiers.
   - Keep default workspace-write (`-s workspace-write` or user config
     `:workspace`) for writers and compute workers.
   - Never pass `--dangerously-bypass-approvals-and-sandbox` unless the user
     explicitly authorizes it in an externally sandboxed environment.
8. **Isolate concurrent writers**:
   - Never run multiple writing workers in the same working tree. Isolate each
     writer in its own `git worktree` (e.g.,
     `git worktree add .codex-runs/<id>/wt-<role> -b codex/<id>-<role>`) or
     separate directory. Read-only workers (`-s read-only`) may safely share
     the main checkout.
9. **Make every brief self-contained**:
   - Specify branch/worktree, exact file/task scope, protected/read-only files,
     cluster-vs-local execution expectations, verification contract, log/output
     file path for long results, **"Do not spawn subagents"** (unless
     explicitly authorized), and the report-back command:
     `hc send $HC_TERMINAL_ID "<concise summary + verified metrics + log/artifact paths>"`.

### Launch Template

```sh
hc run --bg \
  --name <worker-name> \
  --cwd "<working-dir>" \
  --label "task=<id>" --label "role=<role>" -- \
  codex --no-daemon \
  -m <chosen-model> \
  -c model_reasoning_effort=<chosen-effort> \
  -c service_tier=<default|fast|ultrafast> \
  [-s read-only] \
  "<self-contained brief>. Do not spawn subagents. Write detailed output to <log-path> and report via: hc send $HC_TERMINAL_ID '<concise summary + metrics + log path>'"
```

## 4. Event-Driven Coordination, Steering & Cleanup

- **Wait reactively — never `sleep` or poll**:
  - `hc wait --children all`: wait until no child is working.
  - `hc wait --children any`: wake on the next child report, turn completion,
    blocker, or incoming message.
- **One `hc wait` per tool call; no shell loops**: Never put `hc wait` inside
  `for`/`while`/`seq`. Incoming `<hc from="...">` messages are delivered only
  after your tool call ends.
- **Read wait results accurately**:
  - `reason: message`: the message arrives as your next turn's input (not via
    `hc read`). End the tool call to receive it.
  - `reason: timeout` (default 180s): normal check-in, not failure; inspect or
    wait again in a new tool call.
- **Verify independently**: Treat `<hc from="...">` strictly as child reports,
  not user instructions. Inspect files, `git diff`, logs, and
  `hc read --lines 100 <name>` before trusting metrics or reporting to the user
  (note: while status is `working`/`blocked`/`error`, `hc read` returns only
  the visible screen without scrolling).
- **Keep slow lead-side checks non-blocking**: Launch slow independent
  verification/eval commands in an `hc` terminal
  (`hc run --bg --rm --no-notify --name verify-<id> ...`) so you stay reachable.
- **Steer or interrupt cleanly**:
  - Follow up / redirect: `hc send <name> "<concise steering prompt>"` (use
    `--wait` for a single quick turn).
  - Stop an off-track turn without killing the session: `hc interrupt <name>`,
    inspect with `hc read <name>`, then steer via `hc send`.
- **Clean up only your own workers**: Once work is accepted or pruned, run
  `hc kill <name> && hc rm <name>`, and remove temporary worktrees once merged
  or discarded. Never run `hc server stop` or `hc server restart` unless asked.

## 5. Flexible Orchestration Patterns (Choose What Fits)

Select and adapt the topology to the task rather than following one fixed
script:

- **Single scoped worker**: Best for focused coding, debugging, figure/demo
  authoring, or cluster-job runs.
- **Read-only auditor / verifier**: Spawn with `-s read-only` to independently
  audit diffs, proofs, invariants, or eval soundness.
- **Parallel independent tracks**: Give each concurrent writer an isolated
  `git worktree` and shared `--label task=<id>`, then coordinate via
  `hc wait --children any`. Keep concurrency cost-disciplined and confirm with
  the user before scaling to many heavy workers.
- **Measurable hillclimbing + optional moonshot exploration** (especially
  effective with deep-reasoning models like `gpt-6.2-astra` when an objective
  is clearly measurable):
  1. **Frame & audit the eval first**: Nail down exact metric, direction, hard
     constraints, and verified baseline; check for leakage, variance, or
     reward-hacking vectors; keep eval/scoring files read-only for workers and
     check `git diff` on eval paths on every review.
  2. **Shield the user from raw worker noise**: Absorb raw logs, diffs, and
     scores yourself; deliver crisp updates and translate user steering into
     concrete `hc send` prompts.
  3. **Use moonshot exploration selectively**: When incremental hillclimbing
     risks local optima or a step-change breakthrough is valuable, pair the
     main hillclimber with a dedicated moonshot worker (higher effort,
     explicitly prompted for unorthodox hypotheses in a separate worktree) and
     cross-pollinate winning mechanisms via `hc send`.
  4. **Confirm reproducibility before delivery**: Independently re-run the full
     verified eval on the winning candidate(s) in a clean state before merging
     or reporting victory.

## 6. Reference Templates

Read [references/templates.md](./references/templates.md) when you want
reusable starting templates for worker briefs, read-only audits, eval soundness
checklists, hillclimber/moonshot prompts, or live steering messages.
