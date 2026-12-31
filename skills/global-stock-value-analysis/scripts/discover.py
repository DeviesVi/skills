"""Legacy replay only. Reproduce an archived queue, never select new candidates."""

import argparse
import csv
import re
import sys
from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path

from audit_screen import index, rows

ROUTES = ("compound", "workflow", "cycle", "growth", "cash", "assets", "change")
# Text matches generate hypotheses only. Supply comparable observations separately.
TASK = re.compile(
    r"proxy (?:distribution|communications?|vot\w+)|shareholder communications?|"
    r"post[- ]trade|claims processing|payroll processing|securities processing|"
    r"trade reconciliation|statutory reporting|交易后处理|股东通讯|代理投票|清算交收|合规申报|薪资核算|理赔处理",
    re.IGNORECASE,
)
REPEAT = re.compile(
    r"recurring|retention|renewal|switching|mandat(?:ed|ory)|multi[- ]year|"
    r"续约|留存|迁移成本|经常性|强制|多年合同",
    re.IGNORECASE,
)


def build(stocks, signals, limit, sample, seed):
    """Historical archives import this exact algorithm to verify their frozen draws."""
    if limit < 1 or sample < 0:
        raise ValueError("Specify positive depth and nonnegative sample")
    candidates = defaultdict(dict)
    info = defaultdict(list)

    def add(s, route, priority, fact, source, asof):
        if s not in stocks or route not in ROUTES or priority not in (1, 2, 3):
            raise ValueError(
                f"Unknown security, route or priority: {s} {route} {priority}"
            )
        if not (fact and source and asof):
            raise ValueError(f"{s}: missing dated observation or source")
        date.fromisoformat(asof)
        key = (stocks[s]["market"], route)
        candidates[key][s] = min(priority, candidates[key].get(s, 4))
        info[s].append((priority, route, fact, source, asof))

    for s, row in stocks.items():
        txt = row.get("product", "")
        if TASK.search(txt) and REPEAT.search(txt):
            add(s, "workflow", 1, txt, row.get("source"), row.get("asof"))
    for r in signals:
        add(
            r["security"],
            r["route"],
            int(r["priority"]),
            r["observation"],
            r["source"],
            r["asof"],
        )

    def lot(s, lane):
        return sha256(f"{seed}|{lane}|{stocks[s]['issuer']}".encode()).digest()

    picks = defaultdict(list)
    edge = defaultdict(list)
    overflow = defaultdict(list)
    for (market, route), scores in sorted(candidates.items()):
        seen = set()
        for s in sorted(scores, key=lambda x: (scores[x], lot(x, route), x)):
            issuer = stocks[s]["issuer"]
            if issuer in seen:
                continue
            seen.add(issuer)
            if len(seen) <= limit:
                picks[s].append(route)
            else:
                overflow[market, route].append(s)
    # Mark the same issuer picked elsewhere without conferring any price or quality verdict.
    selected = {stocks[s]["issuer"] for s in picks}
    for (_, route), keys in overflow.items():
        for s in keys:
            if stocks[s]["issuer"] not in selected:
                edge[s].append(route)
                break
    challenged = {stocks[s]["issuer"] for s in edge}
    random_rows = set()
    omitted = selected | challenged
    by_market = defaultdict(list)
    for s, r in stocks.items():
        if r["issuer"] not in omitted:
            by_market[r["market"]].append(s)
    for market, keys in by_market.items():
        seen = set()
        for s in sorted(keys, key=lambda x: (lot(x, "sample"), x)):
            if len(seen) >= sample:
                break
            if stocks[s]["issuer"] not in seen:
                seen.add(stocks[s]["issuer"])
                random_rows.add(s)
    for s, r in sorted(stocks.items()):
        status = (
            "fresh"
            if s in picks
            else "sibling"
            if r["issuer"] in selected
            else "edge"
            if s in edge
            else "sample"
            if s in random_rows
            else "reserve"
            if info[s]
            else "unmatched"
        )
        best = min(info[s]) if info[s] else ("", "", "", "", "")
        yield {
            "security": s,
            "issuer": r["issuer"],
            "market": r["market"],
            "queue": status,
            "routes": " ".join(sorted({v[1] for v in info[s]})),
            "picked": " ".join(picks[s]),
            "edge": " ".join(edge[s]),
            "priority": best[0],
            "observation": best[2],
            "source": best[3],
            "asof": best[4],
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("universe", type=Path)
    p.add_argument("signals", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--depth", type=int, required=True)
    p.add_argument("--sample", type=int, required=True)
    p.add_argument("--seed", required=True)
    args = p.parse_args()
    print(
        "Legacy replay only. For discovery read each issuer under references/screening.md.",
        file=sys.stderr,
    )
    try:
        universe = index(args.universe, "issuer", "market", "group")
        signals = rows(
            args.signals,
            ("security", "route", "priority", "observation", "source", "asof"),
        )
        result = list(build(universe, signals, args.depth, args.sample, args.seed))
        with args.output.open("x", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(result[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(result)
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
