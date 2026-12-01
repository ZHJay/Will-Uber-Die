"""P5 report reconciliation; synthetic scenarios are not observed outcomes."""

import unittest
from pathlib import Path

from phase1_scenarios import (causal_readiness, city, city_sensitivity, evaluate_g,
                              evaluate_r, evaluate_v, valuation_scenario)


REPORT = Path(__file__).resolve().parent / "docs/phase1-estimate-report.zh-CN.md"


class ReportChecks(unittest.TestCase):
    def test_decision_page_matches_independent_tracks(self):
        page = REPORT.read_text(encoding="utf-8")
        self.assertIn("## 第一页｜条件决策", page)
        self.assertIn("## 5. P5 跨分支复核与证据分层", page)
        self.assertEqual((evaluate_r([])["status"], evaluate_g([])["status"]),
                         ("UNDETERMINED", "UNDETERMINED"))
        lines = evaluate_r([])["reverse_lines"]
        self.assertEqual([lines[k] for k in ("gross_bookings", "gaap_operating_income",
                                             "operating_cash_flow")], [194059.8, 5360, 7818])
        self.assertIn("194.0598／5.360／7.818bn", page)
        self.assertEqual(causal_readiness()["status"], "NO-GO")
        base, prudent = valuation_scenario("base"), valuation_scenario("prudent")
        verdict = evaluate_v(base, prudent)
        self.assertEqual((verdict["status"], verdict["conditional_result"]),
                         ("UNDETERMINED", "BOTH_BELOW"))
        self.assertEqual(verdict["missing"],
                         ["defensible_bounds", "dated_capital_and_dilution_bridge"])
        for phrase in ("P5-v1", "NO-GO", "BOTH_BELOW", "可辩护全域边界",
                       "估值日资本/稀释桥", "A-CITY-PARAM", "F-V-HIST"):
            self.assertIn(phrase, page)
        for result, price, need in ((base, "$73.01", "+$6.45bn"),
                                    (prudent, "$38.47", "+$63.24bn")):
            self.assertAlmostEqual(result["per_share_usd"], float(price[1:]), places=2)
            self.assertAlmostEqual(result["required_increment_bn"],
                                   float(need[2:-2]), places=2)
            self.assertIn(price, page)
            self.assertIn(need, page)

    def test_city_sensitivity_is_not_group_evidence(self):
        baseline = (evaluate_r([]), evaluate_g([]))
        self.assertEqual(city(175, 8, 3, 4, .5, 1000, 0)["uber_increment"], 336000)
        cells = city_sensitivity(175, [0, 6, 8, 10], [2, 3, 4], 4, .5,
                                 1000, 100000, 12, 1.5)["cells"]
        self.assertEqual(cells[0]["uber_increment"], -275000)
        self.assertEqual(cells[7]["uber_increment"], 236000)
        self.assertEqual(cells[-1]["capacity_status"], "INFEASIBLE")
        self.assertEqual((evaluate_r([]), evaluate_g([])), baseline)


if __name__ == "__main__":
    unittest.main()
