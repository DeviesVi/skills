#!/usr/bin/env python3
"""Inspect the latest Codex rate-limit usage and next reset time from local rollouts.

Reads recent JSONL session rollouts under $CODEX_HOME/sessions (default: ~/.codex/sessions)
using only the Python 3 standard library. Does not make any network or API requests and
does not read auth/secret files.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any


def codex_home_dir(override: str | None) -> Path:
    if override:
        return Path(override).expanduser()
    env_home = os.environ.get("CODEX_HOME")
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / ".codex"


def find_recent_rollouts(sessions_dir: Path, limit: int) -> list[Path]:
    if not sessions_dir.is_dir():
        return []
    candidates = list(sessions_dir.glob("*/*/*/rollout-*.jsonl"))
    candidates.extend(sessions_dir.glob("rollout-*.jsonl"))
    # Deduplicate while sorting by modification time descending.
    unique = {p.resolve(): p for p in candidates if p.is_file()}
    ordered = sorted(unique.values(), key=lambda p: p.stat().st_mtime, reverse=True)
    return ordered[:limit]


def parse_iso_timestamp(value: str | None) -> dt.datetime | None:
    if not value or not isinstance(value, str):
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.timezone.utc)
    return parsed


def format_duration(seconds: float) -> str:
    total = int(round(abs(seconds)))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)
    if days > 0:
        return f"{days}d {hours}h {minutes}m"
    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def format_window_label(window_minutes: int | float | None) -> str:
    if not window_minutes:
        return "unknown"
    mins = int(round(window_minutes))
    if mins % 1440 == 0:
        return f"{mins // 1440}d"
    if mins % 60 == 0:
        return f"{mins // 60}h"
    return f"{mins}m"


def analyze_window(window: dict[str, Any], now_utc: dt.datetime, local_tz: dt.tzinfo) -> dict[str, Any]:
    used_pct = float(window.get("used_percent", 0.0))
    window_min = window.get("window_minutes")
    resets_at_epoch = window.get("resets_at")

    result: dict[str, Any] = {
        "used_percent": round(used_pct, 1),
        "remaining_percent": round(max(0.0, 100.0 - used_pct), 1),
        "window_minutes": window_min,
        "window_label": format_window_label(window_min),
        "resets_at_epoch": resets_at_epoch,
        "resets_at_local": None,
        "seconds_to_reset": None,
        "time_to_reset": None,
        "already_reset": False,
        "elapsed_percent": None,
        "headroom_vs_pace": None,
        "pacing": "balanced",
    }

    if resets_at_epoch is None:
        if used_pct >= 80.0:
            result["pacing"] = "tight"
        else:
            result["pacing"] = "balanced"
        return result

    reset_utc = dt.datetime.fromtimestamp(float(resets_at_epoch), tz=dt.timezone.utc)
    reset_local = reset_utc.astimezone(local_tz)
    sec_left = (reset_utc - now_utc).total_seconds()

    result["resets_at_local"] = reset_local.strftime("%Y-%m-%d %H:%M %Z")
    result["seconds_to_reset"] = round(sec_left, 1)

    if sec_left <= 0:
        result["already_reset"] = True
        result["time_to_reset"] = f"reset {format_duration(sec_left)} ago"
        result["elapsed_percent"] = 0.0
        result["headroom_vs_pace"] = 0.0
        result["pacing"] = "reset"
        return result

    result["time_to_reset"] = format_duration(sec_left)
    hours_left = sec_left / 3600.0
    remaining_pct = max(0.0, 100.0 - used_pct)

    elapsed_pct: float | None = None
    headroom: float | None = None
    if window_min and float(window_min) > 0:
        window_sec = float(window_min) * 60.0
        elapsed_pct = max(0.0, min(100.0, 100.0 * (window_sec - sec_left) / window_sec))
        headroom = elapsed_pct - used_pct
        result["elapsed_percent"] = round(elapsed_pct, 1)
        result["headroom_vs_pace"] = round(headroom, 1)

    is_tight = (
        (used_pct >= 80.0 and hours_left > 4.0)
        or (used_pct >= 90.0 and hours_left > 1.0)
        or (
            headroom is not None
            and used_pct >= 50.0
            and headroom <= -15.0
            and hours_left >= 6.0
        )
    )

    if window_min and float(window_min) >= 2880.0:
        # Multi-day window (e.g., 7d): only count as surplus near the end of the window.
        is_surplus = (hours_left <= 24.0 and remaining_pct >= 40.0) or (
            hours_left <= 12.0 and remaining_pct >= 25.0
        )
    elif window_min and float(window_min) > 0 and elapsed_pct is not None:
        # Short window (e.g., 5h/24h): require late-window elapsed progress and ample remaining quota.
        is_surplus = (elapsed_pct >= 75.0 and remaining_pct >= 40.0) or (
            elapsed_pct >= 85.0 and remaining_pct >= 25.0
        )
    else:
        is_surplus = hours_left <= 12.0 and remaining_pct >= 40.0

    if is_tight:
        result["pacing"] = "tight"
    elif is_surplus:
        result["pacing"] = "surplus"
    else:
        result["pacing"] = "balanced"

    return result


def collect_latest_rate_limits(rollouts: list[Path]) -> dict[str, dict[str, Any]]:
    latest: dict[str, dict[str, Any]] = {}
    for path in rollouts:
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as handle:
                for line in handle:
                    if "rate_limits" not in line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = obj.get("payload")
                    rl = None
                    if isinstance(payload, dict):
                        rl = payload.get("rate_limits")
                    if rl is None:
                        rl = obj.get("rate_limits")
                    if not isinstance(rl, dict):
                        continue

                    limit_id = str(rl.get("limit_id") or "default")
                    ts_str = obj.get("timestamp")
                    ts_dt = parse_iso_timestamp(ts_str) or dt.datetime.fromtimestamp(
                        path.stat().st_mtime, tz=dt.timezone.utc
                    )

                    prev = latest.get(limit_id)
                    if prev is None or ts_dt > prev["timestamp_dt"]:
                        latest[limit_id] = {
                            "limit_id": limit_id,
                            "limit_name": rl.get("limit_name"),
                            "timestamp_dt": ts_dt,
                            "timestamp_iso": ts_dt.isoformat(),
                            "source_file": path.name,
                            "raw": rl,
                        }
        except OSError:
            continue
    return latest


def combine_limit_pacing(windows: dict[str, dict[str, Any]]) -> str:
    entries = list(windows.values())
    if not entries:
        return "unknown"
    if any(w["pacing"] == "tight" for w in entries):
        return "tight"
    surplus_windows = [w for w in entries if w["pacing"] == "surplus"]
    if surplus_windows:
        max_surplus_min = max(float(w.get("window_minutes") or 0) for w in surplus_windows)
        blocking = False
        for w in entries:
            if w["pacing"] in ("surplus", "reset"):
                continue
            w_min = float(w.get("window_minutes") or 0)
            # A shorter window (e.g., 5h) with ample remaining quota (>=40%) does not
            # block spending expiring surplus on a longer window (e.g., 7d), while a
            # longer balanced window still prevents a short window from claiming surplus.
            if (
                max_surplus_min > 0
                and 0 < w_min < max_surplus_min
                and w["remaining_percent"] >= 40.0
            ):
                continue
            blocking = True
            break
        if not blocking:
            return "surplus"
    # Freshly reset windows alone start at balanced (not surplus).
    return "balanced"


def combine_pacing(bands: list[str]) -> str:
    if "tight" in bands:
        return "tight"
    if "balanced" in bands:
        return "balanced"
    if "surplus" in bands:
        return "surplus"
    return "unknown"


def speed_guidance_for(pacing: str) -> str:
    if pacing == "surplus":
        return (
            "Expiring end-of-window surplus: keep default as baseline (and for "
            "concurrent/long-horizon/persistent/background/cluster-wait jobs); fast may be "
            "used selectively for <=1 active short-to-moderate focused worker before "
            "reset; ultrafast still requires explicit user request on supported models "
            "(e.g., gpt-6.2-sol)."
        )
    if pacing == "tight":
        return (
            "Tight quota relative to reset horizon: hard-lock all workers to default "
            "speed (no auto fast or ultrafast) and keep concurrency & effort lean."
        )
    if pacing == "balanced":
        return (
            "Default-first pacing: use default speed for nearly all launches (never "
            "auto-use fast on Astra models like gpt-6.3-astra, high+/persistent effort, "
            "concurrent/long-horizon/persistent/background/cluster-wait jobs, or merely "
            "because the lead is waiting). Allow auto fast only for <=1 quick 1-2 turn "
            "interactive luna/sol (low/medium) task; ultrafast only on explicit user request."
        )
    return (
        "No active quota snapshot: treat as balanced (default-first speed; "
        "auto fast only for <=1 quick 1-2 turn interactive luna/sol low/medium task)."
    )


def build_report(codex_home: Path, max_files: int) -> dict[str, Any]:
    now_utc = dt.datetime.now(dt.timezone.utc)
    local_tz = dt.datetime.now().astimezone().tzinfo or dt.timezone.utc
    sessions_dir = codex_home / "sessions"
    rollouts = find_recent_rollouts(sessions_dir, max_files)
    latest_map = collect_latest_rate_limits(rollouts)

    limits_out: list[dict[str, Any]] = []
    all_bands: list[str] = []

    for limit_id in sorted(latest_map.keys()):
        entry = latest_map[limit_id]
        raw = entry["raw"]
        age_sec = max(0.0, (now_utc - entry["timestamp_dt"]).total_seconds())
        windows: dict[str, Any] = {}
        for key in ("primary", "secondary"):
            win = raw.get(key)
            if isinstance(win, dict):
                analyzed = analyze_window(win, now_utc, local_tz)
                windows[key] = analyzed
        limit_pacing = combine_limit_pacing(windows)
        if limit_pacing != "unknown":
            all_bands.append(limit_pacing)

        limits_out.append(
            {
                "limit_id": limit_id,
                "limit_name": entry["limit_name"],
                "pacing": limit_pacing,
                "snapshot_at_local": entry["timestamp_dt"]
                .astimezone(local_tz)
                .strftime("%Y-%m-%d %H:%M %Z"),
                "snapshot_age": format_duration(age_sec),
                "snapshot_age_seconds": round(age_sec, 1),
                "source_file": entry["source_file"],
                "plan_type": raw.get("plan_type"),
                "credits": raw.get("credits"),
                "windows": windows,
            }
        )

    overall_pacing = combine_pacing(all_bands)
    return {
        "checked_at_local": now_utc.astimezone(local_tz).strftime("%Y-%m-%d %H:%M %Z"),
        "codex_home": str(codex_home),
        "found": bool(limits_out),
        "overall_pacing": overall_pacing,
        "guidance": speed_guidance_for(overall_pacing),
        "limits": limits_out,
    }


def print_human(report: dict[str, Any]) -> None:
    if not report["found"]:
        print(
            f"No Codex rate_limits snapshot found under {report['codex_home']}/sessions."
        )
        print(f"Pacing: {report['overall_pacing']} | {report['guidance']}")
        return

    print(
        f"Codex Quota Snapshot (checked {report['checked_at_local']}) | "
        f"overall_pacing={report['overall_pacing']}"
    )
    for lim in report["limits"]:
        plan = lim.get("plan_type") or "unknown"
        name = f" ({lim['limit_name']})" if lim.get("limit_name") else ""
        print(
            f"- {lim['limit_id']}{name} [plan={plan}, snapshot {lim['snapshot_age']} ago @ {lim['snapshot_at_local']}]:"
        )
        for wname, w in lim["windows"].items():
            if w["already_reset"]:
                print(
                    f"    {wname} ({w['window_label']}): window already reset ({w['time_to_reset']}); "
                    f"last recorded used={w['used_percent']}% -> pacing={w['pacing']} (fresh window)"
                )
            else:
                pace_part = (
                    f", elapsed={w['elapsed_percent']}%, headroom={w['headroom_vs_pace']:+.1f}%"
                    if w["elapsed_percent"] is not None
                    else ""
                )
                print(
                    f"    {wname} ({w['window_label']}): used={w['used_percent']}% "
                    f"(rem={w['remaining_percent']}%{pace_part}), "
                    f"resets={w['resets_at_local']} (in {w['time_to_reset']}) -> pacing={w['pacing']}"
                )
        credits = lim.get("credits")
        if isinstance(credits, dict) and credits.get("has_credits"):
            bal = credits.get("balance")
            unlim = credits.get("unlimited")
            print(f"    credits: balance={bal}, unlimited={unlim}")
    print(f"Guidance: {report['guidance']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex-home",
        help="Override Codex home directory (default: $CODEX_HOME or ~/.codex).",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=15,
        help="Maximum number of most-recent rollout files to scan (default: 15).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON.",
    )
    args = parser.parse_args(argv)

    report = build_report(codex_home_dir(args.codex_home), max(1, args.max_files))
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_human(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
