"""MR-2026-10-28: refresh logic and report reconciliation; frozen rules are reused, not changed."""

import json
import unittest

from market_refresh import PRICE, REFRESH, refresh
from phase1_scenarios import ROOT, investment_judgment

REPORT = ROOT / "docs/market-update-2026-10-28.zh-CN.md"
FREEZE = ROOT / "data/derived/2026-09-25/inv-ew-v1-freeze.json"


def money(x):
    return f"${x:.2f}"


def pct(x):
    return f"{x:.1%}"


class RefreshChecks(unittest.TestCase):
    def setUp(self):
        self.r = refresh()

    def test_frozen_baseline_is_untouched(self):
        frozen = json.loads(FREEZE.read_text(encoding="utf-8"))["outputs_at_freeze"]
        self.assertEqual(investment_judgment()["values"], frozen["values_usd"])
        self.assertEqual(self.r["values"], frozen["values_usd"])

    def test_stance_under_each_reading(self):
        read = self.r["readings"]
        # price crossed the pre-registered B-only yellow line
        self.assertLess(PRICE, read["frozen_ew"]["b_only_line"])
        self.assertEqual(read["frozen_ew"]["b_only"], "WORTH_CONDITIONAL")
        self.assertEqual(read["q3_m2_green"]["b_only"], "WORTH_CONDITIONAL")
        for key in ("phoenix_literal", "q3_m2_red"):
            with self.subTest(key=key):
                self.assertEqual(read[key]["stance"], "AVOID")
        self.assertEqual(read["phoenix_literal"]["mechanisms"]["M1"], "RED")
        # author ruling 2026-10-29: Phoenix exit not counted, so the frozen reading is the one used
        ruled = [e["ruling"]["decision"] for e in REFRESH["events"] if "ruling" in e]
        self.assertEqual(ruled, ["not counted; baseline kept"])
        self.assertIn("作者已于 2026-10-29 裁定不计入，维持基线", REPORT.read_text(encoding="utf-8"))
        self.assertTrue(-5 < self.r["uk_vat_per_share"]["B"] < 0)

    def test_report_numbers_come_from_the_code(self):
        page = REPORT.read_text(encoding="utf-8")
        r, read = self.r, self.r["readings"]
        frozen = investment_judgment()
        b_vat = r["values"]["B"] + r["uk_vat_per_share"]["B"]
        expected = [money(PRICE), money(r["frozen_price"]), pct(PRICE / r["frozen_price"] - 1).replace("-", "−"),
                    money(read["frozen_ew"]["b_only_line"]), money(read["q3_m2_green"]["b_only_line"]),
                    money(r["values"]["C"]), money(b_vat), money(b_vat / 1.2), money(b_vat / 1.2 - PRICE)]
        expected += [money(-r["uk_vat_per_share"][n]) for n in "BC"]
        expected += [pct(r["implied_rates"][n]) for n in "ABC"]
        expected += [pct(frozen["implied_rates"][n]) for n in "ABC"]
        for share, b in read["frozen_ew"]["breakeven"].items():
            expected += [pct(b["worth_if_c_at_most"]), pct(b["avoid_if_c_above"])]
            expected.append(pct(frozen["breakeven"][share]["avoid_if_c_above"]))
        expected += [pct(read["q3_m2_green"]["breakeven"][.5]["worth_if_c_at_most"]),
                     "MR-2026-10-28", "INV-v1", "不是个人投资建议"]
        for text in expected:
            with self.subTest(text=text):
                self.assertIn(text, page)


if __name__ == "__main__":
    unittest.main()
