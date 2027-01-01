#!/usr/bin/env python3
"""Price-free multi-year operating quality pool builder for Track 1 Option A discovery.

Fetches ONLY accounting/operating disclosures across China A-shares (SH/SZ/BJ), US
(NYSE/Nasdaq via SEC EDGAR XBRL), and Hong Kong Main Board equities—with strictly ZERO
share prices, market cap, P/E, P/B, or dividend-yield fields.

Design principle:
  Pre-screening is a high-recall filter to remove obviously weak businesses first, NOT
  a perfectionist verdict engine. Default `broad` mode tolerates a single outlier year
  (e.g., IPO cash dilution, one-off CapEx buildout, or 2022 bank AOCI bond dip) so good
  businesses are not falsely excluded; occasional borderline entries are expected and
  filtered out during Pass 1 primary-filing reading. Use `--mode strict` only when a
  smaller, every-single-year hurdle core pool is explicitly desired.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import time
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date
from pathlib import Path

UA = {"User-Agent": "global-stock-value-analysis-screening research@example.com"}

POOL_FIELDS = (
    "market",
    "security",
    "issuer",
    "name",
    "industry",
    "cash_tier",
    "avg_op_roa_pct",
    "min_op_roa_pct",
    "avg_roe_pct",
    "ocf_to_ni",
    "fcf_to_ni",
    "debt_burden",
    "notes",
)


def fetch_bytes(url: str, timeout: int = 20, retries: int = 3) -> bytes:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:
            last_err = exc
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed fetching {url}: {last_err}")


def fetch_json(url: str, timeout: int = 20) -> dict:
    return json.loads(fetch_bytes(url, timeout=timeout).decode("utf-8"))


def fetch_eastmoney_all(
    base_url: str, report_name: str, columns: str, flt: str, source: str, client: str
) -> list[dict]:
    rows: list[dict] = []
    page = 1
    page_size = 500
    while True:
        params = urllib.parse.urlencode(
            {
                "reportName": report_name,
                "columns": columns,
                "filter": flt,
                "pageNumber": page,
                "pageSize": page_size,
                "source": source,
                "client": client,
            }
        )
        data = fetch_json(f"{base_url}?{params}")
        res = data.get("result") or {}
        batch = res.get("data") or []
        rows.extend(batch)
        pages = int(res.get("pages") or 1)
        if page >= pages or not batch:
            break
        page += 1
    return rows


def evaluate_nonfin_series(
    yearly_records: list[dict],
    *,
    debt_ok: bool,
    mode: str = "broad",
) -> dict | None:
    """Pure 4-guardrail evaluator for non-financial operating quality (price-free).

    Each yearly record must contain:
      ni, op, ocf, capex (>=0), assets, eq (None or float), roe_pct (optional override).

    Modes:
      - 'broad' (default): High-recall junk filter; tolerates 1 outlier year across the
        window (4/5 years passing floors, 5Y averages & cumulative cash conversion) so
        quality businesses with one-off CapEx/IPO/macro dips are not falsely dropped.
      - 'strict': Every single year must clear every floor (5/5 strict core pool).

    Returns summary dict with descriptive cash_tier or None.
    """
    if mode not in ("broad", "strict"):
        raise ValueError(f"Unsupported mode: {mode}")
    if not debt_ok or not yearly_records:
        return None

    n = len(yearly_records)
    req_yrs = n if mode == "strict" else max(1, n - 1)

    parsed: list[dict] = []
    for rec in yearly_records:
        ni = rec.get("ni")
        op = rec.get("op")
        ocf = rec.get("ocf")
        capex = rec.get("capex")
        assets = rec.get("assets")
        eq = rec.get("eq")
        roe_override = rec.get("roe_pct")
        if any(v is None for v in (ni, op, ocf, capex, assets)):
            return None
        assets_f = float(assets)
        if assets_f <= 0:
            return None
        ni_f, op_f, ocf_f, capex_f = (
            float(ni),
            float(op),
            float(ocf),
            abs(float(capex)),
        )
        fcf_f = ocf_f - capex_f
        op_roa = (op_f / assets_f) * 100.0
        eq_f = float(eq) if eq is not None else None
        roe_f = None
        if eq_f is not None and eq_f > 0:
            roe_f = float(roe_override) if roe_override is not None else (ni_f / eq_f) * 100.0
        parsed.append(
            {
                "ni": ni_f,
                "op": op_f,
                "ocf": ocf_f,
                "fcf": fcf_f,
                "op_roa": op_roa,
                "eq": eq_f,
                "roe": roe_f,
            }
        )

    tot_ni = sum(r["ni"] for r in parsed)
    tot_op = sum(r["op"] for r in parsed)
    tot_ocf = sum(r["ocf"] for r in parsed)
    tot_fcf = sum(r["fcf"] for r in parsed)
    op_roas = [r["op_roa"] for r in parsed]
    pos_roes = [r["roe"] for r in parsed if r["roe"] is not None]
    avg_op_roa = sum(op_roas) / n
    min_op_roa = min(op_roas)
    avg_roe = (sum(pos_roes) / len(pos_roes)) if pos_roes else None
    neg_eq_flag = any(r["eq"] is None or r["eq"] <= 0 for r in parsed)

    if tot_ni <= 0 or tot_op <= 0 or tot_ocf <= 0:
        return None
    if parsed[-1]["ni"] <= 0 or parsed[-1]["op"] <= 0:
        return None

    if mode == "strict":
        if any(
            r["ni"] <= 0 or r["op"] <= 0 or r["ocf"] <= 0 or r["fcf"] <= 0 for r in parsed
        ):
            return None
        if min_op_roa < 8.0:
            return None
        for r in parsed:
            if r["roe"] is not None:
                if r["roe"] < 15.0:
                    return None
            elif r["op_roa"] < 15.0:
                return None
        ocf_ni = tot_ocf / tot_ni
        fcf_ni = tot_fcf / tot_ni
        if fcf_ni >= 0.80:
            cash_tier = "Light-Cap FCF"
        elif ocf_ni >= 1.00 and min_op_roa >= 12.0:
            cash_tier = "High Reinvestment"
        else:
            return None
    else:
        # Broad (high-recall) guardrails: eliminate chronic losers, cash burners & mediocre returns
        if sum(1 for r in parsed if r["ni"] > 0 and r["op"] > 0) < req_yrs:
            return None
        if sum(1 for r in parsed if r["ocf"] > 0) < req_yrs:
            return None
        # Asset-return floor: blocks low-ROA financials & capital hogs; tolerates 1 dip year
        if avg_op_roa < 6.0 or sum(1 for v in op_roas if v >= 5.0) < req_yrs:
            return None
        # Return hurdle: keeps net-cash 12%+ ROE compounders & buyback negative-equity leaders
        yr_return_ok = sum(
            1
            for r in parsed
            if (r["roe"] is not None and r["roe"] >= 10.0)
            or (r["roe"] is None and r["op_roa"] >= 12.0)
        )
        if yr_return_ok < req_yrs:
            return None
        if pos_roes:
            if avg_roe < 12.0 and not (neg_eq_flag and avg_op_roa >= 12.0):
                return None
        elif avg_op_roa < 12.0:
            return None

        ocf_ni = tot_ocf / tot_ni
        fcf_ni = tot_fcf / tot_ni
        if ocf_ni < 0.70:
            return None
        if tot_fcf > 0 and fcf_ni >= 0.70:
            cash_tier = "Light-Cap FCF"
        elif ocf_ni >= 0.90 and avg_op_roa >= 10.0 and (tot_fcf > 0 or (ocf_ni >= 1.00 and avg_op_roa >= 12.0)):
            cash_tier = "High Reinvestment"
        elif tot_fcf > 0 and fcf_ni >= 0.35:
            cash_tier = "Steady Reinvestor"
        else:
            return None

    return {
        "cash_tier": cash_tier,
        "avg_op_roa_pct": round(avg_op_roa, 2),
        "min_op_roa_pct": round(min_op_roa, 2),
        "avg_roe_pct": round(avg_roe, 2) if avg_roe is not None else "",
        "ocf_to_ni": round(ocf_ni, 2),
        "fcf_to_ni": round(fcf_ni, 2),
        "neg_eq_flag": neg_eq_flag,
    }


def evaluate_bank_series(
    yearly_records: list[dict],
    *,
    eq_ratio_end: float,
    mode: str = "broad",
) -> dict | None:
    """Pure evaluator for dedicated depository/commercial bank branch (price-free).

    Caps eq_ratio <= 18% and max ROA <= 4.5% so non-bank software/tech firms that report
    net interest income on cash balances (e.g., Autodesk) are not misclassified as banks.
    In default 'broad' mode, tolerates a single macro/AOCI BPS dip year (e.g., 2022 rate
    shock) so top compounding banks like JPMorgan are not dropped.
    """
    if mode not in ("broad", "strict"):
        raise ValueError(f"Unsupported mode: {mode}")
    min_eq = 7.5 if mode == "strict" else 6.5
    max_eq = 18.0
    max_roa = 4.5
    if not yearly_records or not (min_eq <= eq_ratio_end <= max_eq):
        return None

    n = len(yearly_records)
    req_yrs = n if mode == "strict" else max(1, n - 1)
    roas: list[float] = []
    roes: list[float] = []
    comp_series: list[float] = []
    used_bps = all(rec.get("bps") is not None and float(rec["bps"]) > 0 for rec in yearly_records)

    for rec in yearly_records:
        roa = rec.get("roa_pct")
        roe = rec.get("roe_pct")
        ni = rec.get("ni")
        if any(v is None for v in (roa, roe, ni)) or float(ni) <= 0:
            return None
        roa_f, roe_f = float(roa), float(roe)
        if roa_f > max_roa:
            return None
        roas.append(roa_f)
        roes.append(roe_f)
        if used_bps:
            comp_series.append(float(rec["bps"]))
        else:
            eq = rec.get("eq")
            if eq is None or float(eq) <= 0:
                return None
            comp_series.append(float(eq))

    avg_roa = sum(roas) / n
    min_roa = min(roas)
    avg_roe = sum(roes) / n
    pos_steps = sum(1 for i in range(n - 1) if comp_series[i + 1] > comp_series[i])

    if mode == "strict":
        if min_roa < 1.0 or min(roes) < 12.0:
            return None
        if pos_steps < n - 1:
            return None
    else:
        if avg_roa < 0.85 or sum(1 for v in roas if v >= 0.80) < req_yrs:
            return None
        if avg_roe < 10.0 or sum(1 for v in roes if v >= 9.0) < req_yrs:
            return None
        # Allow at most 1 flat/dip step (e.g., 2022 AOCI bond marks) if net 5Y compounding >= 15%
        if comp_series[-1] < comp_series[0] * 1.15:
            return None
        if pos_steps < max(1, (n - 1) - 1):
            return None

    return {
        "avg_roa_pct": round(avg_roa, 2),
        "min_roa_pct": round(min_roa, 2),
        "avg_roe_pct": round(avg_roe, 2),
        "used_bps": used_bps,
        "bps_start": round(comp_series[0], 2) if used_bps else None,
        "bps_end": round(comp_series[-1], 2) if used_bps else None,
    }


def screen_cn(
    years: tuple[int, ...], include_banks: bool, mode: str
) -> tuple[dict, list[dict]]:
    """China A-shares (SH/SZ/BJ): 4-guardrail non-financials + optional bank branch."""
    base = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    end_yr = years[-1]
    cpd: dict[str, dict[int, dict]] = defaultdict(dict)
    inc: dict[str, dict[int, dict]] = defaultdict(dict)
    cf: dict[str, dict[int, dict]] = defaultdict(dict)
    bal: dict[str, dict[int, dict]] = defaultdict(dict)

    for yr in years:
        dstr = f"{yr}-12-31"
        for r in fetch_eastmoney_all(
            base,
            "RPT_LICO_FN_CPD",
            "SECURITY_CODE,SECUCODE,SECURITY_NAME_ABBR,ORG_CODE,REPORTDATE,WEIGHTAVG_ROE,PARENT_NETPROFIT,BPS",
            f"(REPORTDATE='{dstr}')",
            "WEB",
            "WEB",
        ):
            code = (r.get("SECURITY_CODE") or "").strip()
            secucode = (r.get("SECUCODE") or "").strip()
            if code and secucode.endswith((".SH", ".SZ", ".BJ")):
                cpd[code][yr] = r
        for r in fetch_eastmoney_all(
            base,
            "RPT_DMSK_FN_INCOME",
            "SECURITY_CODE,SECUCODE,REPORT_DATE,OPERATE_PROFIT,FINANCE_EXPENSE",
            f"(REPORT_DATE='{dstr}')",
            "WEB",
            "WEB",
        ):
            code = (r.get("SECURITY_CODE") or "").strip()
            secucode = (r.get("SECUCODE") or "").strip()
            if code and secucode.endswith((".SH", ".SZ", ".BJ")):
                inc[code][yr] = r
        for r in fetch_eastmoney_all(
            base,
            "RPT_DMSK_FN_CASHFLOW",
            "SECURITY_CODE,SECUCODE,REPORT_DATE,NETCASH_OPERATE,CONSTRUCT_LONG_ASSET",
            f"(REPORT_DATE='{dstr}')",
            "WEB",
            "WEB",
        ):
            code = (r.get("SECURITY_CODE") or "").strip()
            secucode = (r.get("SECUCODE") or "").strip()
            if code and secucode.endswith((".SH", ".SZ", ".BJ")):
                cf[code][yr] = r
        for r in fetch_eastmoney_all(
            base,
            "RPT_DMSK_FN_BALANCE",
            "SECURITY_CODE,SECUCODE,SECURITY_NAME_ABBR,ORG_CODE,INDUSTRY_NAME,REPORT_DATE,TOTAL_ASSETS,TOTAL_EQUITY,DEBT_ASSET_RATIO",
            f"(REPORT_DATE='{dstr}')",
            "WEB",
            "WEB",
        ):
            code = (r.get("SECURITY_CODE") or "").strip()
            secucode = (r.get("SECUCODE") or "").strip()
            if code and secucode.endswith((".SH", ".SZ", ".BJ")):
                bal[code][yr] = r

    other_fin = ("保险", "证券", "多元金融", "信托")
    survivors: list[dict] = []
    bank_count = 0
    fe_cap = 0.10 if mode == "strict" else 0.15

    for code in sorted(bal):
        if not all(yr in cpd[code] and yr in bal[code] for yr in years):
            continue
        b_end = bal[code][end_yr]
        name = (b_end.get("SECURITY_NAME_ABBR") or "").strip()
        ind = (b_end.get("INDUSTRY_NAME") or "").strip()
        if "ST" in name.upper() or "退" in name:
            continue
        if any(k in ind for k in other_fin):
            continue

        mkt = b_end["SECUCODE"].split(".")[-1]
        org_code = (b_end.get("ORG_CODE") or cpd[code][end_yr].get("ORG_CODE") or code).strip()

        if "银行" in ind:
            if not include_banks:
                continue
            eq_end, a_end = b_end.get("TOTAL_EQUITY"), b_end.get("TOTAL_ASSETS")
            eq_ratio = (float(eq_end) / float(a_end) * 100.0) if (eq_end and a_end) else 0.0
            recs = []
            for yr in years:
                r, b = cpd[code][yr], bal[code][yr]
                a, npv = b.get("TOTAL_ASSETS"), r.get("PARENT_NETPROFIT")
                roa_pct = (float(npv) / float(a) * 100.0) if (a and npv and float(a) > 0) else None
                recs.append(
                    {
                        "roa_pct": roa_pct,
                        "roe_pct": r.get("WEIGHTAVG_ROE"),
                        "ni": npv,
                        "bps": r.get("BPS"),
                    }
                )
            res = evaluate_bank_series(recs, eq_ratio_end=eq_ratio, mode=mode)
            if res:
                bank_count += 1
                survivors.append(
                    {
                        "market": "CN",
                        "security": f"{mkt}:{code}",
                        "issuer": f"CN-{org_code}",
                        "name": name,
                        "industry": ind,
                        "cash_tier": "Bank Channel",
                        "avg_op_roa_pct": res["avg_roa_pct"],
                        "min_op_roa_pct": res["min_roa_pct"],
                        "avg_roe_pct": res["avg_roe_pct"],
                        "ocf_to_ni": "",
                        "fcf_to_ni": "",
                        "debt_burden": f"Equity/Assets {eq_ratio:.1f}%",
                        "notes": f"CN Bank; BPS {res['bps_start']:.2f}->{res['bps_end']:.2f}; verify NPL/provision/CET1/deposit cost in Pass 1",
                    }
                )
            continue

        if not all(yr in inc[code] and yr in cf[code] for yr in years):
            continue
        ops = [
            float(inc[code][yr]["OPERATE_PROFIT"])
            for yr in years
            if inc[code][yr].get("OPERATE_PROFIT") is not None
        ]
        if len(ops) < len(years):
            continue
        op_end = ops[-1]
        op_base = op_end if mode == "strict" else max(op_end, sum(ops) / len(ops))
        if op_base <= 0:
            continue
        fe_end = inc[code][end_yr].get("FINANCE_EXPENSE")
        fe_ratio = (float(fe_end) / op_base) if fe_end is not None else 0.0
        recs = [
            {
                "ni": cpd[code][yr].get("PARENT_NETPROFIT"),
                "op": inc[code][yr].get("OPERATE_PROFIT"),
                "ocf": cf[code][yr].get("NETCASH_OPERATE"),
                "capex": cf[code][yr].get("CONSTRUCT_LONG_ASSET") or 0.0,
                "assets": bal[code][yr].get("TOTAL_ASSETS"),
                "eq": bal[code][yr].get("TOTAL_EQUITY"),
                "roe_pct": cpd[code][yr].get("WEIGHTAVG_ROE"),
            }
            for yr in years
        ]
        res = evaluate_nonfin_series(recs, debt_ok=(fe_ratio <= fe_cap), mode=mode)
        if not res:
            continue
        survivors.append(
            {
                "market": "CN",
                "security": f"{mkt}:{code}",
                "issuer": f"CN-{org_code}",
                "name": name,
                "industry": ind,
                "cash_tier": res["cash_tier"],
                "avg_op_roa_pct": res["avg_op_roa_pct"],
                "min_op_roa_pct": res["min_op_roa_pct"],
                "avg_roe_pct": res["avg_roe_pct"],
                "ocf_to_ni": res["ocf_to_ni"],
                "fcf_to_ni": res["fcf_to_ni"],
                "debt_burden": f"Finance Exp/OpInc {fe_ratio*100:.1f}%",
                "notes": f"CN {mkt}; Industry: {ind} ({end_yr} Debt/Assets {float(b_end.get('DEBT_ASSET_RATIO') or 0):.1f}%)",
            }
        )

    meta = {
        "market": "CN",
        "universe": sum(1 for c in bal if end_yr in bal[c]),
        "survivors_nonfin": len(survivors) - bank_count,
        "survivors_banks": bank_count,
        "survivors": len(survivors),
    }
    return meta, survivors


def extract_companyfacts_annual(
    facts_gaap: dict, tag_list: list[str], is_instant: bool, years: tuple[int, ...]
) -> dict[int, float]:
    """Extract 10-K annual values directly from SEC companyfacts (repairs frame=None)."""
    out: dict[int, float] = {}
    yr_set = set(years)
    for tag in tag_list:
        entries = (facts_gaap.get(tag) or {}).get("units", {}).get("USD", [])
        by_yr: dict[int, tuple[str, float]] = {}
        for row in entries:
            if row.get("form") != "10-K":
                continue
            end = row.get("end") or ""
            val = row.get("val")
            if len(end) < 10 or val is None:
                continue
            try:
                end_d = date.fromisoformat(end)
            except ValueError:
                continue
            fy = end_d.year - 1 if end_d.month <= 2 else end_d.year
            if fy not in yr_set:
                continue
            if not is_instant:
                start = row.get("start") or ""
                if len(start) < 10:
                    continue
                try:
                    start_d = date.fromisoformat(start)
                except ValueError:
                    continue
                if not (340 <= (end_d - start_d).days <= 385):
                    continue
            filed = row.get("filed") or ""
            prev = by_yr.get(fy)
            if prev is None or filed >= prev[0]:
                by_yr[fy] = (filed, float(val))
        for yr, (_, val) in by_yr.items():
            out.setdefault(yr, val)
    return out


def screen_us(
    years: tuple[int, ...], include_banks: bool, mode: str
) -> tuple[dict, list[dict]]:
    """US NYSE/Nasdaq: SEC EDGAR XBRL frames + targeted companyfacts repair + optional banks."""
    end_yr = years[-1]
    n = len(years)
    req_yrs = n if mode == "strict" else max(1, n - 1)
    debt_cap = 3.5 if mode == "strict" else 4.5

    te = fetch_json("https://www.sec.gov/files/company_tickers_exchange.json")
    cik_info: dict[int, tuple[str, str, str]] = {}
    for cik, name, ticker, exch in te["data"]:
        if exch not in ("NYSE", "Nasdaq"):
            continue
        if not ticker or (any(ch in ticker for ch in ("-", ".")) and len(ticker) > 5):
            continue
        prev = cik_info.get(cik)
        if prev is None or len(ticker) < len(prev[0]):
            cik_info[cik] = (ticker, name, exch)

    tag_groups = {
        "ni": (["NetIncomeLoss", "ProfitLoss"], False, "USD"),
        "op": (["OperatingIncomeLoss"], False, "USD"),
        "ocf": (["NetCashProvidedByUsedInOperatingActivities"], False, "USD"),
        "capex": (
            [
                "PaymentsToAcquirePropertyPlantAndEquipment",
                "PaymentsToAcquireProductiveAssets",
            ],
            False,
            "USD",
        ),
        "assets": (["Assets"], True, "USD"),
        "eq": (
            [
                "StockholdersEquity",
                "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
            ],
            True,
            "USD",
        ),
        "ltd": (
            [
                "LongTermDebtNoncurrent",
                "LongTermDebt",
                "LongTermDebtAndCapitalLeaseObligations",
            ],
            True,
            "USD",
        ),
        "nii": (["InterestIncomeExpenseNet"], False, "USD"),
        "shares": (["CommonStockSharesOutstanding"], True, "shares"),
    }

    store: dict[str, dict[int, dict[int, float]]] = {
        k: defaultdict(dict) for k in tag_groups
    }
    for key, (syn_list, is_inst, unit) in tag_groups.items():
        if key in ("nii", "shares") and not include_banks:
            continue
        yrs = (end_yr,) if key in ("ltd", "nii") else years
        for tag in syn_list:
            for yr in yrs:
                per = f"CY{yr}Q4I" if is_inst else f"CY{yr}"
                url = f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/{unit}/{per}.json"
                d = fetch_json(url)
                for row in d.get("data", []):
                    cik, val = row.get("cik"), row.get("val")
                    if cik in cik_info and val is not None:
                        store[key][cik].setdefault(yr, float(val))
                time.sleep(0.08)

    # Targeted companyfacts repair for frame=None gaps (e.g. Alphabet)
    repair_ciks = []
    for cik in cik_info:
        if not all(all(yr in store[k][cik] for yr in years) for k in ("op", "ocf", "capex")):
            continue
        ops = [store["op"][cik][yr] for yr in years]
        ocfs = [store["ocf"][cik][yr] for yr in years]
        if ops[-1] <= 0 or sum(1 for v in ops if v > 0) < req_yrs or sum(1 for v in ocfs if v > 0) < req_yrs:
            continue
        op_base = ops[-1] if mode == "strict" else max(ops[-1], sum(ops) / n)
        ltd_end = max(0.0, store["ltd"][cik].get(end_yr, 0.0))
        if op_base <= 0 or (ltd_end / op_base) > debt_cap:
            continue
        if any(not all(yr in store[k][cik] for yr in years) for k in ("ni", "assets", "eq")):
            repair_ciks.append(cik)

    repaired = 0
    for cik in repair_ciks:
        try:
            cf_json = fetch_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")
            gaap = (cf_json.get("facts") or {}).get("us-gaap") or {}
            for key in ("ni", "assets", "eq", "ltd"):
                syn_list, is_inst, _ = tag_groups[key]
                for yr, val in extract_companyfacts_annual(gaap, syn_list, is_inst, years).items():
                    store[key][cik].setdefault(yr, val)
            repaired += 1
        except Exception:
            pass
        time.sleep(0.11)

    survivors: list[dict] = []
    bank_count = 0
    picked_ciks: set[int] = set()

    for cik, (ticker, name, exch) in sorted(cik_info.items(), key=lambda kv: kv[1][0]):
        if not all(
            all(yr in store[k][cik] for yr in years)
            for k in ("ni", "op", "ocf", "capex", "assets")
        ):
            continue
        ops = [store["op"][cik][yr] for yr in years]
        op_base = ops[-1] if mode == "strict" else max(ops[-1], sum(ops) / n)
        if op_base <= 0:
            continue
        ltd_end = max(0.0, store["ltd"][cik].get(end_yr, 0.0))
        debt_to_op = ltd_end / op_base
        recs = [
            {
                "ni": store["ni"][cik][yr],
                "op": store["op"][cik][yr],
                "ocf": store["ocf"][cik][yr],
                "capex": abs(store["capex"][cik][yr]),
                "assets": store["assets"][cik][yr],
                "eq": store["eq"][cik].get(yr),
            }
            for yr in years
        ]
        res = evaluate_nonfin_series(recs, debt_ok=(debt_to_op <= debt_cap), mode=mode)
        if not res:
            continue
        picked_ciks.add(cik)
        note_extra = "; negative-equity high-ROA carve-out" if res["neg_eq_flag"] else ""
        survivors.append(
            {
                "market": "US",
                "security": f"US:{ticker}",
                "issuer": f"SEC-CIK-{cik:010d}",
                "name": name,
                "industry": exch,
                "cash_tier": res["cash_tier"],
                "avg_op_roa_pct": res["avg_op_roa_pct"],
                "min_op_roa_pct": res["min_op_roa_pct"],
                "avg_roe_pct": res["avg_roe_pct"],
                "ocf_to_ni": res["ocf_to_ni"],
                "fcf_to_ni": res["fcf_to_ni"],
                "debt_burden": f"LT Debt/OpInc {debt_to_op:.2f}x",
                "notes": f"US {exch}; SEC XBRL CY{years[0]}-{years[-1]}{note_extra}",
            }
        )

    if include_banks:
        for cik, (ticker, name, exch) in sorted(cik_info.items(), key=lambda kv: kv[1][0]):
            if cik in picked_ciks or store["nii"][cik].get(end_yr, 0.0) <= 0:
                continue
            if not all(all(yr in store[k][cik] for yr in years) for k in ("ni", "assets", "eq")):
                continue
            a_end, e_end = store["assets"][cik][end_yr], store["eq"][cik][end_yr]
            if a_end <= 0 or e_end <= 0:
                continue
            eq_ratio = (e_end / a_end) * 100.0
            has_shares = all(
                yr in store["shares"][cik] and store["shares"][cik][yr] > 0 for yr in years
            )
            recs = [
                {
                    "roa_pct": (store["ni"][cik][yr] / store["assets"][cik][yr]) * 100.0
                    if store["assets"][cik][yr] > 0
                    else None,
                    "roe_pct": (store["ni"][cik][yr] / store["eq"][cik][yr]) * 100.0
                    if store["eq"][cik][yr] > 0
                    else None,
                    "ni": store["ni"][cik][yr],
                    "eq": store["eq"][cik][yr],
                    "bps": (store["eq"][cik][yr] / store["shares"][cik][yr])
                    if has_shares
                    else None,
                }
                for yr in years
            ]
            res = evaluate_bank_series(recs, eq_ratio_end=eq_ratio, mode=mode)
            if not res:
                continue
            bank_count += 1
            comp_note = (
                f"BPS {res['bps_start']:.2f}->{res['bps_end']:.2f}"
                if res["used_bps"]
                else "Equity growth (verify share dilution in Pass 1)"
            )
            survivors.append(
                {
                    "market": "US",
                    "security": f"US:{ticker}",
                    "issuer": f"SEC-CIK-{cik:010d}",
                    "name": name,
                    "industry": f"{exch}/Bank",
                    "cash_tier": "Bank Channel",
                    "avg_op_roa_pct": res["avg_roa_pct"],
                    "min_op_roa_pct": res["min_roa_pct"],
                    "avg_roe_pct": res["avg_roe_pct"],
                    "ocf_to_ni": "",
                    "fcf_to_ni": "",
                    "debt_burden": f"Equity/Assets {eq_ratio:.1f}%",
                    "notes": f"US Bank; {comp_note}; verify CET1/NPL/provision/deposit cost in Pass 1",
                }
            )

    survivors.sort(key=lambda r: r["security"])
    meta = {
        "market": "US",
        "universe": len(cik_info),
        "companyfacts_repaired": repaired,
        "survivors_nonfin": len(survivors) - bank_count,
        "survivors_banks": bank_count,
        "survivors": len(survivors),
    }
    return meta, survivors


def load_hkex_mainboard_equities() -> dict[str, dict]:
    """Read official HKEX ListOfSecurities.xlsx for active Main Board equities only."""
    raw = fetch_bytes(
        "https://www.hkex.com.hk/eng/services/trading/securities/securitieslists/ListOfSecurities.xlsx",
        timeout=25,
    )
    zf = zipfile.ZipFile(io.BytesIO(raw))
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    shared: list[str] = []
    if "xl/sharedStrings.xml" in zf.namelist():
        root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
        for si in root.findall("s:si", ns):
            shared.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))
    sheet = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
    equities: dict[str, dict] = {}
    for row in sheet.findall(".//s:sheetData/s:row", ns):
        vals: dict[str, str] = {}
        for c in row.findall("s:c", ns):
            ref = c.attrib.get("r", "")
            col = "".join(ch for ch in ref if ch.isalpha())
            t = c.attrib.get("t")
            v = c.find("s:v", ns)
            if v is not None and v.text is not None:
                vals[col] = shared[int(v.text)] if t == "s" else v.text
        code = vals.get("A", "").strip()
        cat = vals.get("C", "").strip()
        sub = vals.get("D", "").strip()
        if code.isdigit() and len(code) == 5 and cat == "Equity" and "Main Board" in sub:
            equities[code] = {"name_en": vals.get("B", "").strip()}
    return equities


def screen_hk(
    years: tuple[int, ...], include_banks: bool, mode: str
) -> tuple[dict, list[dict]]:
    """HKEX Main Board: non-financials (OCF/NI proxy) + optional bank branch."""
    end_yr = years[-1]
    n = len(years)
    req_yrs = n if mode == "strict" else max(1, n - 1)
    hkex = load_hkex_mainboard_equities()
    base = "https://datacenter.eastmoney.com/securities/api/data/v1/get"
    rows = fetch_eastmoney_all(
        base,
        "RPT_HKF10_FN_MAININDICATOR",
        "SECURITY_CODE,SECURITY_NAME_ABBR,ORG_CODE,REPORT_DATE,STD_REPORT_DATE,DATE_TYPE_CODE,ROE_AVG,ROA,HOLDER_PROFIT,BPS,DEBT_ASSET_RATIO,NETCASH_OPERATE,NET_INTEREST_INCOME,CURRENCY",
        f'(DATE_TYPE_CODE="001")(STD_REPORT_DATE>=\'{years[0]}-01-01\')',
        "F10",
        "PC",
    )
    by_code: dict[str, dict[int, dict]] = defaultdict(dict)
    yr_set = set(years)
    for r in rows:
        code = (r.get("SECURITY_CODE") or "").strip()
        if code not in hkex:
            continue
        std = (r.get("STD_REPORT_DATE") or r.get("REPORT_DATE") or "")[:4]
        if std.isdigit() and int(std) in yr_set:
            by_code[code][int(std)] = r

    other_fin = ("保险", "金融", "证券", "信托", "INSUR")
    survivors: list[dict] = []
    bank_count = 0

    for code in sorted(by_code):
        yr_map = by_code[code]
        if not all(yr in yr_map for yr in years):
            continue
        r_end = yr_map[end_yr]
        name = (r_end.get("SECURITY_NAME_ABBR") or hkex[code]["name_en"]).strip()
        if any(w in name.upper() for w in other_fin):
            continue
        org_code = (r_end.get("ORG_CODE") or code).strip()
        has_nii = (r_end.get("NET_INTEREST_INCOME") or 0) > 0
        is_bank = has_nii and (
            "银行" in name
            or "BANK" in name.upper()
            or "中银" in name
            or "汇丰" in name
            or "渣打" in name
            or "恒生" in name
            or "大新" in name
            or "东亚" in name
        )

        if is_bank:
            if not include_banks:
                continue
            dar = r_end.get("DEBT_ASSET_RATIO")
            eq_ratio = (100.0 - float(dar)) if dar is not None else 0.0
            recs = [
                {
                    "roa_pct": yr_map[yr].get("ROA"),
                    "roe_pct": yr_map[yr].get("ROE_AVG"),
                    "ni": yr_map[yr].get("HOLDER_PROFIT"),
                    "bps": yr_map[yr].get("BPS"),
                }
                for yr in years
            ]
            res = evaluate_bank_series(recs, eq_ratio_end=eq_ratio, mode=mode)
            if res:
                bank_count += 1
                survivors.append(
                    {
                        "market": "HK",
                        "security": f"HK:{code}",
                        "issuer": f"HK-{org_code}",
                        "name": name,
                        "industry": f"{r_end.get('CURRENCY') or 'HKD'}/Bank",
                        "cash_tier": "Bank Channel",
                        "avg_op_roa_pct": res["avg_roa_pct"],
                        "min_op_roa_pct": res["min_roa_pct"],
                        "avg_roe_pct": res["avg_roe_pct"],
                        "ocf_to_ni": "",
                        "fcf_to_ni": "",
                        "debt_burden": f"Equity/Assets {eq_ratio:.1f}%",
                        "notes": f"HKEX Main Board Bank; BPS {res['bps_start']:.2f}->{res['bps_end']:.2f}; verify NPL/provision/CET1/A+H link in Pass 1",
                    }
                )
            continue

        dar = r_end.get("DEBT_ASSET_RATIO")
        if dar is None or float(dar) > 75.0:
            continue
        roas: list[float] = []
        roes: list[float] = []
        nps: list[float] = []
        ocfs: list[float] = []
        missing_val = False
        for yr in years:
            r = yr_map[yr]
            roe, roa, np_val, ocf = (
                r.get("ROE_AVG"),
                r.get("ROA"),
                r.get("HOLDER_PROFIT"),
                r.get("NETCASH_OPERATE"),
            )
            if any(v is None for v in (roe, roa, np_val, ocf)):
                missing_val = True
                break
            roes.append(float(roe))
            roas.append(float(roa))
            nps.append(float(np_val))
            ocfs.append(float(ocf))
        if missing_val:
            continue
        tot_np, tot_ocf = sum(nps), sum(ocfs)
        if tot_np <= 0 or tot_ocf <= 0 or nps[-1] <= 0:
            continue
        avg_roa, min_roa = sum(roas) / n, min(roas)
        avg_roe, min_roe = sum(roes) / n, min(roes)
        ocf_ni = tot_ocf / tot_np
        if mode == "strict":
            if (
                any(v <= 0 for v in nps)
                or any(v <= 0 for v in ocfs)
                or min_roe < 15.0
                or min_roa < 8.0
                or ocf_ni < 0.90
            ):
                continue
        else:
            if (
                sum(1 for v in nps if v > 0) < req_yrs
                or sum(1 for v in ocfs if v > 0) < req_yrs
                or avg_roa < 6.0
                or sum(1 for v in roas if v >= 5.0) < req_yrs
                or avg_roe < 12.0
                or sum(1 for v in roes if v >= 10.0) < req_yrs
                or ocf_ni < 0.75
            ):
                continue

        survivors.append(
            {
                "market": "HK",
                "security": f"HK:{code}",
                "issuer": f"HK-{org_code}",
                "name": name,
                "industry": r_end.get("CURRENCY") or "HKD",
                "cash_tier": "OCF Basis (verify CapEx)",
                "avg_op_roa_pct": round(avg_roa, 2),
                "min_op_roa_pct": round(min_roa, 2),
                "avg_roe_pct": round(avg_roe, 2),
                "ocf_to_ni": round(ocf_ni, 2),
                "fcf_to_ni": "",
                "debt_burden": f"Debt/Assets {float(dar):.1f}%",
                "notes": "HKEX Main Board (ROA floor filters financials; OCF/NI proxy, verify CapEx in Pass 1 annual report)",
            }
        )

    meta = {
        "market": "HK",
        "universe": len(hkex),
        "survivors_nonfin": len(survivors) - bank_count,
        "survivors_banks": bank_count,
        "survivors": len(survivors),
    }
    return meta, survivors


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--market",
        action="append",
        choices=["cn", "us", "hk", "all"],
        help="Market(s) to pre-screen (repeatable; default: all).",
    )
    cli.add_argument(
        "--mode",
        choices=["broad", "strict"],
        default="broad",
        help="Pre-screen recall mode: 'broad' (default, excludes obviously weak firms while tolerating 1 outlier year) or 'strict' (every single year clears every floor).",
    )
    cli.add_argument(
        "--end-year",
        type=int,
        default=date.today().year - 1,
        help="Last completed annual report year (default: current year - 1).",
    )
    cli.add_argument(
        "--span",
        type=int,
        default=5,
        help="Number of consecutive annual report years (default: 5).",
    )
    cli.add_argument(
        "--no-banks",
        action="store_true",
        help="Exclude the dedicated bank branch.",
    )
    cli.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Destination CSV path inside the research workspace.",
    )
    cli.add_argument(
        "--json",
        action="store_true",
        help="Emit summary counts as UTF-8 JSON.",
    )
    args = cli.parse_args(argv)
    if args.span < 2:
        cli.error("--span must be at least 2")

    years = tuple(range(args.end_year - args.span + 1, args.end_year + 1))
    requested = args.market or ["all"]
    markets = ["cn", "us", "hk"] if "all" in requested else list(dict.fromkeys(requested))
    include_banks = not args.no_banks

    runners = {"cn": screen_cn, "us": screen_us, "hk": screen_hk}
    all_rows: list[dict] = []
    meta_by_market: dict[str, dict] = {}
    for m in markets:
        print(f"Screening {m.upper()} ({years[0]}-{years[-1]}, mode={args.mode})...", file=sys.stderr)
        meta, rows = runners[m](years, include_banks, args.mode)
        meta_by_market[m] = meta
        all_rows.extend(rows)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(POOL_FIELDS), lineterminator="\n")
        w.writeheader()
        w.writerows(all_rows)

    summary = {
        "retrieved_on": date.today().isoformat(),
        "mode": args.mode,
        "years": list(years),
        "include_banks": include_banks,
        "output": str(args.out),
        "markets": meta_by_market,
        "total_listings": len(all_rows),
        "unique_issuers": len({r["issuer"] for r in all_rows}),
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for k, v in summary.items():
            print(k, v)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
