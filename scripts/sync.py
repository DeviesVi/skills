#!/usr/bin/env python3
"""Cross-platform skill sync tool driven by skills.manifest.json.

Syncs matching skills from this repository into local agent skill directories
(e.g., Codex and Antigravity) filtered by operating system and target agent.
Uses only the Python 3 standard library.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path
from typing import Any

SUPPORTED_PLATFORMS = ("macos", "linux", "windows")
COPY_IGNORE = shutil.ignore_patterns(
    ".DS_Store",
    "Thumbs.db",
    "desktop.ini",
    "__pycache__",
    "*.pyc",
    "*.pyo",
)


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def detect_os() -> str:
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "macos"
    if sys_name == "windows":
        return "windows"
    if sys_name == "linux":
        return "linux"
    raise RuntimeError(f"Unsupported operating system: {platform.system()}")


def load_manifest(root: Path) -> dict[str, Any]:
    manifest_path = root / "skills.manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def parse_frontmatter_name(skill_md: Path) -> str | None:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---", text, flags=re.S)
    if not match:
        return None
    for line in match.group(1).splitlines():
        name_match = re.match(r"^\s*name\s*:\s*['\"]?([^'\"\s#]+)['\"]?\s*$", line)
        if name_match:
            return name_match.group(1)
    return None


def validate_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    targets = manifest.get("targets", {})
    if not isinstance(targets, dict) or not targets:
        errors.append("Manifest 'targets' must be a non-empty object.")

    skills = manifest.get("skills", [])
    if not isinstance(skills, list) or not skills:
        errors.append("Manifest 'skills' must be a non-empty list.")
        return errors

    seen_names: set[str] = set()
    for entry in skills:
        name = entry.get("name")
        rel_path = entry.get("path")
        platforms = entry.get("platforms", [])
        skill_targets = entry.get("targets", [])

        if not name or not isinstance(name, str):
            errors.append(f"Invalid skill name in entry: {entry}")
            continue
        if name in seen_names:
            errors.append(f"Duplicate skill name in manifest: {name}")
        seen_names.add(name)

        if not rel_path:
            errors.append(f"Skill '{name}' is missing 'path'.")
            continue
        skill_dir = root / rel_path
        skill_md = skill_dir / "SKILL.md"
        if not skill_dir.is_dir():
            errors.append(f"Skill '{name}' directory not found: {skill_dir}")
        elif not skill_md.is_file():
            errors.append(f"Skill '{name}' is missing SKILL.md: {skill_md}")
        else:
            fm_name = parse_frontmatter_name(skill_md)
            if fm_name != name:
                errors.append(
                    f"Skill '{name}' frontmatter name mismatch in {skill_md}: found {fm_name!r}"
                )

        bad_platforms = [p for p in platforms if p not in SUPPORTED_PLATFORMS]
        if not platforms or bad_platforms:
            errors.append(f"Skill '{name}' has invalid platforms: {platforms}")

        bad_targets = [t for t in skill_targets if t not in targets]
        if not skill_targets or bad_targets:
            errors.append(f"Skill '{name}' has invalid targets: {skill_targets}")

    return errors


def expand_target_path(raw: str) -> Path:
    if raw.startswith("~/") or raw.startswith("~\\") or raw == "~":
        suffix = raw[2:] if len(raw) > 2 else ""
        return Path.home() / Path(suffix.replace("\\", "/"))
    if raw.upper().startswith("%USERPROFILE%\\") or raw.upper().startswith("%USERPROFILE%/"):
        suffix = raw[len("%USERPROFILE%") + 1 :]
        return Path.home() / Path(suffix.replace("\\", "/"))
    return Path(os.path.expandvars(os.path.expanduser(raw)))


def resolve_destination(
    target_name: str,
    target_cfg: dict[str, Any],
    active_os: str,
    cli_destination: str | None,
) -> Path:
    if cli_destination:
        return expand_target_path(cli_destination).resolve()

    env_override = target_cfg.get("env_override")
    if env_override and os.environ.get(env_override):
        return expand_target_path(os.environ[env_override]).resolve()

    home_env_subdir = target_cfg.get("home_env_subdir")
    if (
        isinstance(home_env_subdir, list)
        and len(home_env_subdir) == 2
        and os.environ.get(home_env_subdir[0])
    ):
        base = expand_target_path(os.environ[home_env_subdir[0]])
        return (base / home_env_subdir[1]).resolve()

    default_paths = target_cfg.get("default_paths", {})
    raw_default = default_paths.get(active_os) or next(iter(default_paths.values()))
    return expand_target_path(raw_default).resolve()


def remove_existing(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def sync_one(source: Path, dest: Path, mode: str, dry_run: bool) -> None:
    if dry_run:
        return

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink() or dest.exists():
        remove_existing(dest)

    if mode == "copy":
        shutil.copytree(source, dest, ignore=COPY_IGNORE)
    elif mode == "link":
        try:
            dest.symlink_to(source.resolve(), target_is_directory=True)
        except OSError as exc:
            hint = ""
            if platform.system().lower() == "windows":
                hint = (
                    " (On Windows, creating symlinks requires Developer Mode or elevated "
                    "privileges; re-run with --mode copy instead.)"
                )
            raise OSError(f"Failed to symlink {dest} -> {source}: {exc}{hint}") from exc
    else:
        raise ValueError(f"Unsupported mode: {mode}")


def print_list(manifest: dict[str, Any], active_os: str, targets_cfg: dict[str, Any]) -> None:
    print(f"Detected OS: {active_os}")
    print("\nTargets:")
    for t_name, t_cfg in targets_cfg.items():
        resolved = resolve_destination(t_name, t_cfg, active_os, None)
        print(f"  - {t_name:<12} {resolved}  ({t_cfg.get('description', '')})")

    print("\nSkills:")
    header = f"  {'SKILL':<30} {'PLATFORMS':<22} {'TARGETS':<20} {'MATCHES OS'}"
    print(header)
    print("  " + "-" * (len(header) - 2))
    for entry in manifest["skills"]:
        platforms = ", ".join(entry["platforms"])
        targets = ", ".join(entry["targets"])
        matches = "yes" if active_os in entry["platforms"] else "no"
        print(f"  {entry['name']:<30} {platforms:<22} {targets:<20} {matches}")


def build_parser(target_names: list[str]) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sync skills from this repository into local Codex / Antigravity skill folders."
    )
    parser.add_argument(
        "--target",
        action="append",
        choices=["all", *target_names],
        help="Target agent(s) to sync (repeatable; default: all).",
    )
    parser.add_argument(
        "--os",
        dest="os_name",
        choices=["auto", *SUPPORTED_PLATFORMS],
        default="auto",
        help="Operating system filter (default: auto-detect).",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Sync only the named skill(s) (repeatable).",
    )
    parser.add_argument(
        "--all-platforms",
        action="store_true",
        help="Ignore platform filtering and sync skills regardless of OS tags.",
    )
    parser.add_argument(
        "--mode",
        choices=["copy", "link"],
        default="copy",
        help="Install mode: copy directories (default) or create symlinks (link).",
    )
    parser.add_argument(
        "--destination",
        help="Override destination directory (requires selecting a single --target).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned sync operations without writing any files.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all skills, target paths, and OS compatibility without syncing.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate skills.manifest.json and SKILL.md frontmatter, then exit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    manifest = load_manifest(root)
    targets_cfg: dict[str, Any] = manifest.get("targets", {})
    target_names = list(targets_cfg.keys())

    parser = build_parser(target_names)
    args = parser.parse_args(argv)

    errors = validate_manifest(root, manifest)
    if errors:
        print("Manifest validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if args.check:
        print(f"Manifest valid: {len(manifest['skills'])} skills, {len(targets_cfg)} targets.")
        return 0

    active_os = detect_os() if args.os_name == "auto" else args.os_name

    if args.list:
        print_list(manifest, active_os, targets_cfg)
        return 0

    requested_targets = args.target or ["all"]
    if "all" in requested_targets:
        selected_targets = target_names
    else:
        selected_targets = list(dict.fromkeys(requested_targets))

    if args.destination and len(selected_targets) != 1:
        parser.error("--destination requires a single --target (e.g., --target codex).")

    all_skill_names = {entry["name"] for entry in manifest["skills"]}
    if args.skills:
        unknown = [s for s in args.skills if s not in all_skill_names]
        if unknown:
            parser.error(f"Unknown skill(s): {', '.join(unknown)}")
        selected_skill_names = set(args.skills)
    else:
        selected_skill_names = all_skill_names

    prefix = "[DRY-RUN] " if args.dry_run else ""
    synced_count = 0
    skipped_count = 0

    print(
        f"{prefix}OS={active_os} | mode={args.mode} | targets={', '.join(selected_targets)}"
    )

    for t_name in selected_targets:
        dest_root = resolve_destination(
            t_name, targets_cfg[t_name], active_os, args.destination
        )
        print(f"\nTarget '{t_name}' -> {dest_root}")

        for entry in manifest["skills"]:
            name = entry["name"]
            if name not in selected_skill_names:
                continue

            if t_name not in entry["targets"]:
                print(f"  skip  {name:<30} (not configured for target '{t_name}')")
                skipped_count += 1
                continue

            if not args.all_platforms and active_os not in entry["platforms"]:
                supported = ", ".join(entry["platforms"])
                print(
                    f"  skip  {name:<30} (platforms: {supported}; use --all-platforms to force)"
                )
                skipped_count += 1
                continue

            source = (root / entry["path"]).resolve()
            dest = dest_root / name
            sync_one(source, dest, args.mode, args.dry_run)
            verb = "link" if args.mode == "link" else "copy"
            print(f"  {verb:<5} {name:<30} -> {dest}")
            synced_count += 1

    print(
        f"\n{prefix}Done. Synced: {synced_count}, Skipped: {skipped_count}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
