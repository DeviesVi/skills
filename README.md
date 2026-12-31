# Personal Agent Skills

This repository collects reusable skills for **Codex** and **Antigravity** across **macOS**, **Linux**, and **Windows**. Every skill lives under `skills/<name>/` and is registered in [skills.manifest.json](skills.manifest.json) with explicit platform (`platforms`) and agent (`targets`) metadata so sync scripts install only compatible skills on each machine.

## Skill Matrix

| Skill | Platforms | Targets | What it does |
| --- | --- | --- | --- |
| [`arxiv2md`](skills/arxiv2md/SKILL.md) | macOS, Linux, Windows | Codex, Antigravity | Converts arXiv papers into clean Markdown via the online arxiv2md.org REST API plus a stdlib Python cleanup pass. |
| [`global-stock-value-analysis`](skills/global-stock-value-analysis/SKILL.md) | macOS, Linux, Windows | Codex, Antigravity | Two isolated submodules for US, mainland China, HK, and global equities: business-first stock screening/watchlist refresh, and deep operating research, shareholder recovery, and valuation. |
| [`business-human-dynamics`](skills/business-human-dynamics/SKILL.md) | macOS, Linux, Windows | Codex, Antigravity | Analyzes companies, organizations, markets, and financial products through real human incentives, role tensions, counterparty behavior, and optional multi-actor debate. |
| [`codex-subagent`](skills/codex-subagent/SKILL.md) | macOS, Linux | Antigravity | Delegate work through a Codex integration or CLI, select model and effort, manage sessions and verify results. |

## Repository Layout

```text
.
├── skills.manifest.json              # Platform & target agent metadata for every skill
├── skills/
│   ├── arxiv2md/
│   │   ├── SKILL.md
│   │   ├── LICENSE
│   │   └── scripts/
│   ├── business-human-dynamics/
│   │   ├── SKILL.md
│   │   ├── agents/
│   │   └── references/
│   ├── codex-subagent/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   └── scripts/
│   └── global-stock-value-analysis/
│       ├── SKILL.md
│       ├── agents/
│       ├── scripts/
│       └── references/
│           ├── screening/
│           └── research/
├── scripts/
│   ├── sync.py                       # Cross-platform stdlib Python 3 sync tool
│   ├── sync.sh                       # Thin macOS / Linux wrapper
│   ├── sync.ps1                      # Thin Windows PowerShell wrapper
│   └── sync-to-codex.ps1             # Backward-compatible Windows Codex wrapper
├── AGENTS.md
└── README.md
```

Each folder under `skills/<name>/` is self-contained and follows standard `SKILL.md` frontmatter conventions.

## Install Or Sync

`scripts/sync.py` auto-detects the current OS, validates `skills.manifest.json`, and syncs only matching skills for the selected target(s). Unrelated skills already present in the destination directory are left untouched.

### Default Destination Paths

| Target | macOS / Linux | Windows | Environment Override |
| --- | --- | --- | --- |
| `codex` | `~/.codex/skills` *(or `$CODEX_HOME/skills`)* | `%USERPROFILE%\.codex\skills` | `CODEX_SKILLS_DIR` |
| `antigravity` | `~/.gemini/config/skills` | `%USERPROFILE%\.gemini\config\skills` | `ANTIGRAVITY_SKILLS_DIR` |

### macOS / Linux

```bash
# Inspect skill compatibility and resolved destination paths
./scripts/sync.sh --list

# Preview what will be synced on this OS
./scripts/sync.sh --dry-run

# Sync all matching skills to both Codex and Antigravity (copy mode by default)
./scripts/sync.sh

# Sync a specific target or skill, or use symlinks to avoid repo/install drift
./scripts/sync.sh --target antigravity --skill codex-subagent
./scripts/sync.sh --target codex --mode link
```

### Windows (PowerShell)

```powershell
# Inspect skill compatibility and resolved destination paths
.\scripts\sync.ps1 --list

# Preview what will be synced on Windows
.\scripts\sync.ps1 --dry-run

# Sync all Windows-compatible skills to Codex and Antigravity
.\scripts\sync.ps1

# Backward-compatible Codex-only wrapper (with optional custom destination)
.\scripts\sync-to-codex.ps1
.\scripts\sync-to-codex.ps1 -Destination "D:\path\to\.codex\skills"
```

### Useful `sync.py` Options

Run via `./scripts/sync.sh`, `.\scripts\sync.ps1`, `uv run python scripts/sync.py`, or `python3 scripts/sync.py`:

- `--target codex | antigravity | all`: Select target agent(s) (repeatable; default `all`).
- `--skill <name>`: Sync only specific skill(s) (repeatable).
- `--os auto | macos | linux | windows`: Override OS detection (useful for previewing another OS's sync plan with `--dry-run`).
- `--all-platforms`: Bypass platform filtering to force-install a skill tagged for another OS.
- `--mode copy | link`: Copy folders (default, safe across all platforms) or create symlinks (`link` avoids drift on macOS/Linux; on Windows requires Developer Mode or elevated privileges).
- `--destination <dir>`: Override the destination folder (requires a single `--target`).
- `--dry-run`: Print planned operations without modifying disk.
- `--check`: Validate `skills.manifest.json` and `SKILL.md` frontmatter names, then exit.

Restart Codex or open a new Antigravity session after copying new skills so they are discovered.

## Adding A New Skill

1. Create a self-contained folder under `skills/<skill-name>/` with a `SKILL.md` whose YAML frontmatter `name` matches the folder name.
2. Register the skill in [skills.manifest.json](skills.manifest.json) with accurate `platforms` (`macos`, `linux`, `windows`) and `targets` (`codex`, `antigravity`).
3. Keep scripts stdlib-only or `uv`-compatible and document both POSIX and PowerShell invocations if the skill targets multiple OSes.
4. Validate with `./scripts/sync.sh --check` (or `.\scripts\sync.ps1 --check`) and update the skill matrix above.

## Notes

- `codex-subagent` targets `antigravity` only so child `codex` workers do not read an orchestration skill intended for the upstream lead agent.
- `arxiv2md` is intentionally trimmed to the skill instructions, stdlib cleanup script, and license. It uses the public arxiv2md.org API rather than vendoring the upstream service project.
- `global-stock-value-analysis` uses a thin router with two isolated submodules: [screening](skills/global-stock-value-analysis/references/screening/workflow.md) (with [reading-log bookkeeping](skills/global-stock-value-analysis/references/screening/reading-log.md), standalone `scripts/reading_log.py`, and price-free pool builder `scripts/quality_pool.py`) keeps discovery free of valuation anchoring, while [research](skills/global-stock-value-analysis/references/research/workflow.md) handles operating diligence, shareholder recovery, valuation, news, and risk reviews.
- `business-human-dynamics` is standalone and works across listed companies, organizations, funds/financial products, and commercial events, with an optional multi-actor debate mode for disputed turning points.

## License

Unless a skill folder contains its own license file, the contents are published under the repository license. The `skills/arxiv2md` folder includes its own MIT license.
