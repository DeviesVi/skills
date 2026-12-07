# Codex Subagent Prompt Templates & Checklists

Adapt these templates freely to fit the task, chosen model/effort, and
orchestration pattern. Replace bracketed placeholders before sending.

---

## 1. Standard Engineering / Compute Worker Brief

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
  hc send $HC_TERMINAL_ID "<done|blocked> | <concise changes & verified metrics> | log: <log/report file path>"
```

---

## 2. Read-Only Code Review / Audit Worker Brief (`-s read-only`)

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
  hc send $HC_TERMINAL_ID "<verdict> | <top findings summary> | log: <findings file path>"
```

---

## 3. Eval Soundness Audit Checklist (For Measurable Optimization)

Verify before spawning hillclimbing workers:

- [ ] **Exact metric**: Unambiguous scalar (or explicit Pareto/lexicographic rule) with clear direction (higher vs. lower is better).
- [ ] **Alignment**: Optimizing the metric genuinely advances the real goal (no proxy mismatch).
- [ ] **Leakage & memorization**: Dev/train inputs are separated from held-out eval inputs; workers cannot inspect or hardcode hidden answers.
- [ ] **Determinism & variance**: Seeds, tolerances, and sample counts are fixed; repeated baseline runs agree within known bounds.
- [ ] **Iteration speed**: Eval runs fast enough to iterate (or uses a faithful fast proxy paired with periodic full-eval verification).
- [ ] **Immutability**: Eval harness, scorer, and reference datasets are designated read-only for workers; verify `git diff` on eval paths on every review.
- [ ] **Verified baseline**: Baseline command executed cleanly with exact baseline score and runtime recorded.

---

## 4. Main Hillclimber Prompt Template (Measurable Metric)

```text
Role: Main hillclimber in isolated worktree [worktree path] on branch [branch name].

Objective & Metric:
- Optimize: [exact metric name and formula] ([higher / lower] is better).
- Verified baseline: [baseline score] (runtime: [baseline runtime]).
- Target: [target score or improvement goal].
- Eval command: `[exact command]`

Hard Constraints:
- Do NOT modify eval, benchmark, or scoring files: [eval file paths].
- Respect hard limits: [runtime, memory, exactness, allowed libraries/data].
- Do not spawn subagents.
- Never claim an improvement without running the eval cleanly and verifying constraints.

Operating Loop:
1. Form a concrete hypothesis, implement one clean change, run the eval, and record exact baseline vs. new score + runtime in [main-log.md path].
2. Keep reproducible gains (commit clean checkpoints); revert or branch away from regressions.
3. After each meaningful milestone (or if stalled after 2–3 hypotheses), report concisely via:
   hc send $HC_TERMINAL_ID "main | best=<score> (delta=<diff>) | latest=<1-line summary> | log: <main-log.md path>"
```

---

## 5. Optional Moonshot Explorer Prompt Template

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
- Document every hypothesis, mechanism, failure mode, and verified score in [moonshot-log.md path].
- Report after testing each major hypothesis or finding a breakthrough via:
  hc send $HC_TERMINAL_ID "moonshot | best=<score> | idea=<1-line mechanism> | verdict=<breakthrough|promising|ruled-out> | log: <moonshot-log.md path>"
```

---

## 6. Live Steering & Cross-Pollination (`hc send`)

### Cross-Pollinating a Discovery Between Workers

```text
Cross-pollination update from [other worker]:
- Verified finding: [mechanism + verified score/delta]
- Key insight / diff summary: [what changed and why it worked]
- Reference file/commit: [path or commit hash]

Action: Evaluate integrating this mechanism into your current best line, verify against `[eval command]`, log the result in [log path], and report via `hc send $HC_TERMINAL_ID`.
```

### Redirecting Drift, Stalls, or Escalation

```text
Steering update:
- Pause the current line ([brief reason: plateau / constraint drift / noisy gain]).
- Pivot to: [specific new direction, representation check, or constraint reminder].
- Verify protected/eval files are untouched (`git status`), run `[verification command]`, record findings in [log path], and report via `hc send $HC_TERMINAL_ID`.
```

When escalating a stalled worker to a stronger model or higher reasoning effort:
inspect its log and `git diff` first so the new worker starts with a concise
handoff of the verified baseline and already-ruled-out paths.
