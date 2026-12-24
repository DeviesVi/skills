# Codex Subagent Prompt Templates & Checklists

Adapt these templates freely to fit the task, chosen model/effort, and
orchestration pattern. Replace bracketed placeholders (including substituting
your concrete `<lead-terminal-id>` from the lead's `$HC_TERMINAL_ID`) and omit
irrelevant lines before sending. Pass multi-line briefs directly as a
single-quoted literal (`'...'`) to `hc run` / `hc send`—avoid `brief=$(cat <<'TASK' ...)`
or shell variable expansions so shell expressions stay inert, no temp file is
needed, and `hc` commands remain prefix-matchable for permission allowlists.
Avoid bare `'` inside single-quoted prompts (use `"..."`, `do not`, or `'\''`;
only fall back to a brief file if the prompt is very large or quote-heavy).

---

## 1. End-to-End Frontier / Astra Task Brief (`gpt-6.3-astra`, incl. `persistent`)

Use for hard, cohesive problems where one session owns investigation through
verified delivery. Keep project conventions and output requirements; omit
generic style boilerplate and mandatory experiment diaries.

```sh
# Direct launch (preferred when passing -m / -c flags at startup):
hc run --bg \
  --name <worker-name> \
  --cwd "<working-dir>" \
  --label "task=<id>" --label "role=astra" -- \
  codex --no-daemon \
  -m gpt-6.3-astra \
  -c model_reasoning_effort=<xhigh|max|persistent> \
  -c service_tier=default \
  'Deliver [outcome] for [audience or use case] in [workspace / branch].
The original request is: [original request and essential context].
Preserve [hard constraints / invariants / protected files]. You may change [permitted scope].

Required outcome & acceptance checks:
- Prove it works with [exact acceptance checks or review criteria].
- Stretch goal: An exceptional result would also [major improvement], unless [evidence that would rule it out]. (A first passing result may still leave the hardest problem unsolved.)

Execution guidance:
- Identify the hardest assumption or most promising bold idea and test it early.
- Challenge my proposed approach if you see a stronger one; follow the evidence through implementation and verification, preserving the best verified result.
- Before finishing, try to break the result on [realistic failure case / adversarial input] and fix material gaps within scope.
- [For all-input guarantees: explain why the change preserves the invariant and test adversarial cases—passing a sample alone does not prove equivalence.]
- [For creative/design work: optimize for the audience above against these concrete criteria: <criteria>.]

Limits & boundaries:
- Work within [time, compute, or cost limits; for timed runs, include a handoff deadline leaving time for verification].
- Do not spawn subagents (no recursive `hc` agent launches).
- Flag decisions that require me, continue unaffected work, and ask before changing the requested deliverable.
- Return the artifact, decisive evidence, and any unresolved limitation.
- Report via: hc send <lead-terminal-id> "<done|blocked> | <concise outcome & decisive evidence> | <artifact/log paths>"'

# Or, if sending into an already-idle session, pass the same single-quoted
# multi-line literal directly to: hc send --if idle <worker-name> '...'
```

---

## 2. Standard Scoped Engineering / Compute Worker Brief

Use for tightly bounded implementation, scripts, tests, demos, or cluster jobs
(e.g., `gpt-6-luna` or `gpt-6.2-sol`).

```text
Role: Implementation / compute worker on [branch or worktree path].

Objective:
- [Concrete goal and acceptance criteria]

Scope & Constraints:
- Only modify: [exact files or directories]
- Do not modify: [protected files, eval harnesses, unrelated modules]
- Do not spawn subagents (no recursive `hc` agent launches).
- [If heavy compute is needed: run heavy jobs on the cluster via Codex's cluster skill rather than locally.]

Verification Contract:
- Run: [exact test / benchmark / verification commands]
- Verify: [expected invariants, exit codes, output schemas, or tolerances]

Deliverables & Reporting:
- Write full logs, metrics, and long analysis to: [log/report file path]
- Keep code comments, outputs, and docs in [required language].
- When done or concretely blocked (or if unexpected findings affect scope), report via:
  hc send <lead-terminal-id> "<done|blocked> | <concise changes & verified metrics> | log: <log/report file path>"
```

---

## 3. Read-Only Code Review / Audit Worker Brief (`-s read-only`)

```text
Role: Read-only auditor / reviewer.

Scope:
- Inspect only: [files, commit range, or diff command]
- Focus on: [correctness invariants, edge cases, eval integrity, performance regressions, etc.]

Constraints:
- Strictly read-only (do not edit files or run mutating commands).
- Do not spawn subagents.
- Back every finding with exact file paths, line numbers, and concrete evidence or counterexamples.

Deliverables & Reporting:
- Write detailed findings (grouped by severity: Blocker / Major / Minor / Open Questions) to: [findings file path]
- Report when done or blocked via:
  hc send <lead-terminal-id> "<verdict> | <top findings summary> | log: <findings file path>"
```

---

## 4. Eval Soundness Audit Checklist (For Measurable Optimization)

Verify before spawning hillclimbing workers:

- [ ] **Exact metric**: Unambiguous scalar (or explicit Pareto/lexicographic rule) with clear direction (higher vs. lower is better).
- [ ] **Alignment**: Optimizing the metric genuinely advances the real goal (no proxy mismatch).
- [ ] **Leakage & memorization**: Dev/train inputs are separated from held-out eval inputs; workers cannot inspect or hardcode hidden answers.
- [ ] **Determinism & variance**: Seeds, tolerances, and sample counts are fixed; repeated baseline runs agree within known bounds.
- [ ] **Iteration speed**: Eval runs fast enough to iterate (or uses a faithful fast proxy paired with periodic full-eval verification).
- [ ] **Immutability**: Eval harness, scorer, and reference datasets are designated read-only for workers; verify `git diff` on eval paths on every review.
- [ ] **Verified baseline**: Baseline command executed cleanly with exact baseline score and runtime recorded.

---

## 5. Main Hillclimber Prompt Template (Measurable Metric)

```text
Role: Main hillclimber in isolated worktree [worktree path] on branch [branch name].

Objective & Metric:
- Optimize: [exact metric name and formula] ([higher / lower] is better).
- Verified baseline: [baseline score and conditions] (runtime: [baseline runtime]).
- Target / stretch goal: [target score or practical limit to move].
- Eval command: `[exact command and inputs]`

Hard Constraints:
- Do NOT modify eval, benchmark, scoring files, fixtures, or held-out data: [eval file paths].
- Respect hard limits: [runtime, memory, exactness, allowed libraries/data, stop condition / handoff deadline].
- Do not spawn subagents.
- Never claim an improvement without running the eval cleanly under comparable conditions (repeating noisy measurements).
- For an all-input guarantee, explain why the change preserves the invariant and test adversarial cases; passing a sample alone does not prove equivalence.

Operating Loop:
1. Ask what change could move the practical limit; test that bold idea early against the simplest credible alternative.
2. If local tuning stalls, reconsider the algorithm, representation, or problem formulation rather than tweaking parameters blindly.
3. Preserve the strongest reproducible candidate (commit clean checkpoints); revert or branch away from regressions. Use a fast proxy for exploration if useful, then verify winners on the full workload.
4. Record absolute results, deltas, trade-offs, and reproduction commands in [main-log.md path] (keep concise).
5. After each meaningful milestone (or if stalled after 2–3 hypotheses), report concisely via:
   hc send <lead-terminal-id> "main | best=<score> (delta=<diff>) | latest=<1-line summary> | log: <main-log.md path>"
```

---

## 6. Optional Moonshot Explorer Prompt Template

```text
Role: Dedicated moonshot explorer in isolated worktree [worktree path] on branch [branch name].

Objective & Metric:
- Same metric and constraints as main: optimize [exact metric] ([higher / lower] is better), baseline [baseline score], eval command `[exact command]`.
- Do NOT modify eval/scoring files: [eval file paths].
- Do not spawn subagents.

Moonshot Mandate (Think Out of the Box):
- Do NOT spend turns on tiny local tweaks—focus on step-change mechanisms.
- Challenge the current architecture, representation, formulation, or algorithm. Prototype 2–3 genuinely unorthodox, high-upside hypotheses.
- Test each hypothesis cleanly against the eval (or a crisp diagnostic proving why it works or fails). Structural negative results are also valuable.

Deliverables & Reporting:
- Document each hypothesis, mechanism, failure mode, and verified score in [moonshot-log.md path].
- Report after testing each major hypothesis or finding a breakthrough via:
  hc send <lead-terminal-id> "moonshot | best=<score> | idea=<1-line mechanism> | verdict=<breakthrough|promising|ruled-out> | log: <moonshot-log.md path>"
```

---

## 7. Live Steering & Cross-Pollination (`hc send`)

Prefer `hc send --if idle <worker> ...` when the worker is waiting for follow-up,
or `hc send <worker> ...` to inject decisive evidence mid-run.

### Bottleneck / Counterexample Steering (Same Session)

```text
Counterexample / bottleneck update:
- [Concrete failing case or measured bottleneck, e.g., "The current change helps small inputs, but the full run still spends 80% of its time rebuilding the index."]
- Check that measurement / failure case. Can we [structural question or alternative]?
- Keep the current best available and compare on the same workload, including [adversarial / invalidation cases]. Continue toward the original goal within the remaining budget, and report via `hc send <lead-terminal-id>`.
```

### Cross-Pollinating a Discovery Between Workers

```text
Cross-pollination update from [other worker]:
- Verified finding: [mechanism + verified score/delta]
- Key insight / diff summary: [what changed and why it worked]
- Reference file/commit: [path or commit hash]

Action: Evaluate integrating this mechanism into your current best line, verify against `[eval command]`, log the result in [log path], and report via `hc send <lead-terminal-id>`.
```

### Redirecting Drift, Stalls, or Escalation

```text
Steering update:
- Pause the current line ([brief reason: plateau / constraint drift / noisy gain]).
- Pivot to: [specific new direction, representation check, or constraint reminder].
- Verify protected/eval files are untouched (`git status`), run `[verification command]`, record findings in [log path], and report via `hc send <lead-terminal-id>`.
```

For monitoring runs, specify the source, condition to watch for, permitted
response, and deadline or terminal event. When escalating a stalled worker to a
stronger model or higher reasoning effort, inspect its log and `git diff` first
so the new worker starts with a concise handoff of the verified baseline and
already-ruled-out paths.
