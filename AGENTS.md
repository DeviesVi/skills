# Repository Preferences

- For Python work in this repository or these skills, use `uv` for Python installation, virtual environments, dependency resolution, script execution, and package management.
- Do not use `pyenv` or system-installed Python for project workflows unless the user explicitly asks for an exception.
- Prefer commands such as `uv run`, `uv sync`, `uv add`, and `uv lock` over direct `python`, `pip`, or manually managed virtual environments.
- Keep standalone helper scripts cross-platform (macOS, Linux, Windows) using `pathlib` and explicit UTF-8 / LF handling when possible, and declare platform (`macos`, `linux`, `windows`) and target agent (`codex`, `antigravity`) support in `skills.manifest.json`.
- After adding or modifying skills or `skills.manifest.json`, validate with `uv run python scripts/sync.py --check` and inspect plans with `--dry-run`.
