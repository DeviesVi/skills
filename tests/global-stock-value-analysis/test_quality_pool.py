"""Offline unit tests for scripts/quality_pool.py (strictly price-free logic)."""

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills/global-stock-value-analysis/scripts/quality_pool.py"
)

_SPEC = importlib.util.spec_from_file_location("quality_pool", SCRIPT)
assert _SPEC and _SPEC.loader
_PREV_DWB = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    QP = importlib.util.module_from_spec(_SPEC)
    _SPEC.loader.exec_module(QP)
finally:
    sys.dont_write_bytecode = _PREV_DWB


class QualityPoolEvaluatorTests(unittest.TestCase):
    def _nonfin_rows(
        self,
        *,
        ni=100.0,
        op=125.0,
        ocf=120.0,
        capex=15.0,
        assets=600.0,
        eq=400.0,
        roe_pct=None,
        years=5,
    ):
        return [
            {
                "ni": ni,
                "op": op,
                "ocf": ocf,
                "capex": capex,
                "assets": assets,
                "eq": eq,
                "roe_pct": roe_pct,
            }
            for _ in range(years)
        ]

    def _bank_rows(
        self,
        *,
        roa_pct=1.25,
        roe_pct=15.0,
        ni=1000.0,
        bps_series=(30.0, 33.0, 36.5, 40.0, 44.0),
        eq_series=None,
    ):
        rows = []
        n = len(bps_series) if bps_series is not None else len(eq_series)
        for i in range(n):
            rows.append(
                {
                    "roa_pct": roa_pct,
                    "roe_pct": roe_pct,
                    "ni": ni,
                    "bps": bps_series[i] if bps_series is not None else None,
                    "eq": eq_series[i] if eq_series is not None else None,
                }
            )
        return rows

    def test_pool_fields_contain_zero_price_or_valuation_columns(self):
        forbidden = {
            "price",
            "close",
            "market_cap",
            "mktcap",
            "pe",
            "pb",
            "ps",
            "ev",
            "ev_ebitda",
            "dividend_yield",
            "yield",
            "rank",
            "score",
            "verdict",
            "decision",
        }
        lowered = {f.lower() for f in QP.POOL_FIELDS}
        self.assertTrue(lowered.isdisjoint(forbidden), lowered & forbidden)

    def test_nonfin_light_cap_compounder_passes_both_modes(self):
        # Apple/Mastercard-like: thin equity relative to total assets, debt_ok=True
        rows = self._nonfin_rows(ni=100.0, op=125.0, ocf=115.0, capex=12.0, assets=360.0, eq=70.0)
        for mode in ("broad", "strict"):
            res = QP.evaluate_nonfin_series(rows, debt_ok=True, mode=mode)
            self.assertIsNotNone(res, mode)
            self.assertEqual(res["cash_tier"], "Light-Cap FCF")
            self.assertAlmostEqual(res["min_op_roa_pct"], 34.72)
            self.assertGreaterEqual(res["fcf_to_ni"], 0.80)
            self.assertFalse(res["neg_eq_flag"])

    def test_nonfin_broad_tolerates_single_outlier_year_unlike_strict(self):
        # Midea/Tencent-like single-year Op/A dip (7.3%) + one-off heavy CapEx buildout year
        rows = self._nonfin_rows(ni=100.0, op=105.0, ocf=115.0, capex=20.0, assets=1000.0, eq=650.0)
        rows[2]["op"] = 73.0
        rows[2]["capex"] = 130.0  # 1-year negative FCF, 5Y cumulative FCF still strongly positive
        self.assertIsNone(QP.evaluate_nonfin_series(rows, debt_ok=True, mode="strict"))
        res = QP.evaluate_nonfin_series(rows, debt_ok=True, mode="broad")
        self.assertIsNotNone(res)
        self.assertIn(res["cash_tier"], ("Light-Cap FCF", "Steady Reinvestor", "High Reinvestment"))

        # Chronically mediocre business (5% Op/A, 7% ROE) still eliminated in broad mode
        mediocre = self._nonfin_rows(ni=50.0, op=50.0, ocf=55.0, capex=10.0, assets=1000.0, eq=700.0)
        self.assertIsNone(QP.evaluate_nonfin_series(mediocre, debt_ok=True, mode="broad"))

    def test_nonfin_negative_equity_buyback_king_vs_distressed_firm(self):
        # McDonald's-like: negative equity from buybacks, strong OpInc/Assets >= 15%
        mcd_rows = self._nonfin_rows(
            ni=80.0, op=115.0, ocf=95.0, capex=22.0, assets=550.0, eq=-50.0
        )
        for mode in ("broad", "strict"):
            res = QP.evaluate_nonfin_series(mcd_rows, debt_ok=True, mode=mode)
            self.assertIsNotNone(res, mode)
            self.assertEqual(res["cash_tier"], "Light-Cap FCF")
            self.assertEqual(res["avg_roe_pct"], "")
            self.assertTrue(res["neg_eq_flag"])

        # Distressed negative-equity firm with weak OpInc/Assets (9% < 12%) rejected in both modes
        weak_neg_eq = self._nonfin_rows(
            ni=35.0, op=49.0, ocf=45.0, capex=5.0, assets=550.0, eq=-50.0
        )
        self.assertIsNone(QP.evaluate_nonfin_series(weak_neg_eq, debt_ok=True, mode="broad"))
        self.assertIsNone(QP.evaluate_nonfin_series(weak_neg_eq, debt_ok=True, mode="strict"))

    def test_nonfin_high_reinvestment_channel_vs_paper_profit_trap(self):
        # Alphabet-like: heavy CapEx pulls FCF/NI to 0.77 (<0.80), OCF/NI=1.30, Op/A=22%
        goog_rows = self._nonfin_rows(
            ni=100.0, op=115.0, ocf=130.0, capex=53.0, assets=520.0, eq=350.0
        )
        res_strict = QP.evaluate_nonfin_series(goog_rows, debt_ok=True, mode="strict")
        self.assertIsNotNone(res_strict)
        self.assertEqual(res_strict["cash_tier"], "High Reinvestment")
        res_broad = QP.evaluate_nonfin_series(goog_rows, debt_ok=True, mode="broad")
        self.assertIsNotNone(res_broad)

        # Paper-profit trap: OCF/NI=0.55 (<0.70) rejected in both modes
        paper_trap = self._nonfin_rows(
            ni=100.0, op=115.0, ocf=55.0, capex=30.0, assets=520.0, eq=350.0
        )
        self.assertIsNone(QP.evaluate_nonfin_series(paper_trap, debt_ok=True, mode="broad"))
        self.assertIsNone(QP.evaluate_nonfin_series(paper_trap, debt_ok=True, mode="strict"))

        # Heavy CapEx burning cumulative FCF with weak Op/A (8%) rejected even in broad mode
        cash_burner = self._nonfin_rows(
            ni=100.0, op=100.0, ocf=105.0, capex=120.0, assets=1250.0, eq=500.0
        )
        self.assertIsNone(QP.evaluate_nonfin_series(cash_burner, debt_ok=True, mode="broad"))

    def test_nonfin_debt_guardrail_and_latest_year_profitability(self):
        good = self._nonfin_rows()
        self.assertIsNone(QP.evaluate_nonfin_series(good, debt_ok=False, mode="broad"))
        self.assertIsNone(QP.evaluate_nonfin_series(good, debt_ok=False, mode="strict"))

        # Latest year loss blocks collapsing firms even in broad mode
        collapsing = self._nonfin_rows()
        collapsing[-1]["ni"] = -10.0
        self.assertIsNone(QP.evaluate_nonfin_series(collapsing, debt_ok=True, mode="broad"))

    def test_bank_branch_broad_catches_jpm_dip_while_blocking_software_and_dilutive_banks(self):
        # CMB / AXP-style compounding bank passes both modes
        cmb = self._bank_rows(roa_pct=1.22, roe_pct=14.5, bps_series=(28.0, 31.2, 35.0, 38.8, 42.5))
        for mode in ("broad", "strict"):
            res = QP.evaluate_bank_series(cmb, eq_ratio_end=9.8, mode=mode)
            self.assertIsNotNone(res, mode)
            self.assertTrue(res["used_bps"])

        # JPM-style bank with 1 single rate-shock AOCI BPS dip (2022) but strong 5Y compounding
        jpm = self._bank_rows(roa_pct=1.18, roe_pct=14.0, bps_series=(88.0, 86.5, 102.0, 114.0, 126.0))
        self.assertIsNone(QP.evaluate_bank_series(jpm, eq_ratio_end=8.2, mode="strict"))
        self.assertIsNotNone(QP.evaluate_bank_series(jpm, eq_ratio_end=8.2, mode="broad"))

        # Software firm with net interest income (e.g., Autodesk: eq_ratio=24.4%, ROA=5.77%) rejected
        adsk = self._bank_rows(roa_pct=5.77, roe_pct=35.0, bps_series=(4.0, 6.0, 8.0, 10.0, 12.0))
        for mode in ("broad", "strict"):
            self.assertIsNone(QP.evaluate_bank_series(adsk, eq_ratio_end=24.4, mode=mode))
            self.assertIsNone(QP.evaluate_bank_series(adsk, eq_ratio_end=15.0, mode=mode))

        # Dilutive/stagnant bank (flat 5Y BPS < +15%) rejected even in broad mode
        stagnant = self._bank_rows(bps_series=(30.0, 30.2, 30.5, 30.8, 31.0))
        self.assertIsNone(QP.evaluate_bank_series(stagnant, eq_ratio_end=10.5, mode="broad"))

        # Weak ROA (< 0.85%) or thin equity (< 6.5%) rejected even in broad mode
        weak_roa = self._bank_rows(roa_pct=0.65, roe_pct=11.0)
        self.assertIsNone(QP.evaluate_bank_series(weak_roa, eq_ratio_end=10.0, mode="broad"))
        self.assertIsNone(QP.evaluate_bank_series(cmb, eq_ratio_end=5.8, mode="broad"))

    def test_extract_companyfacts_annual_repairs_frame_none_and_jan_fiscal_year(self):
        facts_gaap = {
            "NetIncomeLoss": {
                "units": {
                    "USD": [
                        {
                            "form": "10-Q",
                            "start": "2025-01-01",
                            "end": "2025-03-31",
                            "filed": "2025-04-25",
                            "val": 25.0,
                        },
                        {
                            "form": "10-K",
                            "start": "2024-01-01",
                            "end": "2024-12-31",
                            "filed": "2025-02-05",
                            "val": 100.0,
                        },
                        {
                            "form": "10-K",
                            "start": "2024-01-01",
                            "end": "2024-12-31",
                            "filed": "2026-02-05",
                            "val": 101.0,
                        },
                        {
                            "form": "10-K",
                            "start": "2025-02-01",
                            "end": "2026-01-31",
                            "filed": "2026-03-15",
                            "val": 120.0,
                        },
                    ]
                }
            },
            "Assets": {
                "units": {
                    "USD": [
                        {
                            "form": "10-K",
                            "end": "2025-12-31",
                            "filed": "2026-02-05",
                            "val": 500.0,
                        }
                    ]
                }
            },
        }
        ni = QP.extract_companyfacts_annual(
            facts_gaap, ["NetIncomeLoss"], is_instant=False, years=(2024, 2025)
        )
        self.assertEqual(ni, {2024: 101.0, 2025: 120.0})
        assets = QP.extract_companyfacts_annual(
            facts_gaap, ["Assets"], is_instant=True, years=(2024, 2025)
        )
        self.assertEqual(assets, {2025: 500.0})

    def test_cli_help_and_span_validation(self):
        help_res = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--help"],
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        self.assertIn("--mode", help_res.stdout)
        self.assertIn("--market", help_res.stdout)
        self.assertIn("--no-banks", help_res.stdout)

        bad_span = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--span", "1", "--out", "x.csv"],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(bad_span.returncode, 2)


if __name__ == "__main__":
    unittest.main()
