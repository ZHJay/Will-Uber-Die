"""P4 synthetic value-gate checks; no transaction is an observed fact."""

import unittest
from math import inf, nan

from phase1_scenarios import (av_increment, dh_increment, evaluate_v,
                              share_event_ledger, valuation, valuation_scenario)


class ValuationChecks(unittest.TestCase):
    def test_v3_reconciliation_and_cash_flow_dates(self):
        for case, price, need in (("base", 73.01, 6.45), ("prudent", 38.47, 63.24)):
            r = valuation_scenario(case)
            self.assertEqual(r["output_identity"], "conditional_scenario")
            self.assertEqual((r["as_of"], r["valuation_date"]), ("2026-09-25", "2026-09-24"))
            self.assertEqual([f["date"] for f in r["cash_flows"]],
                             [f"{y}-12-31" for y in range(2026, 2032)])
            self.assertEqual(r["cash_flows"][0]["days_from_valuation"], 98)
            for f in r["cash_flows"]:
                self.assertAlmostEqual(f["fcff_bn"], sum(f["fcff_components_bn"].values()))
                self.assertAlmostEqual(f["pv_bn"], f["fcff_bn"] * f["discount_factor"])
            self.assertIsNone(r["cash_flows"][0]["revenue_bn"])
            self.assertIn("proxy", r["cash_flows"][0]["missing_reason"])
            self.assertAlmostEqual(r["operating_ev_bn"],
                                   sum(f["pv_bn"] for f in r["cash_flows"]) + r["terminal_pv_bn"])
            self.assertAlmostEqual(r["capital_bridge_bn"], sum(r["capital_components_bn"].values()))
            self.assertAlmostEqual(r["shares_bn"], 2.056327121)
            self.assertAlmostEqual(r["per_share_usd"], valuation(case)["per_share"])
            self.assertAlmostEqual(r["per_share_usd"], price, places=2)
            self.assertAlmostEqual(r["required_increment_bn"], need, places=2)
        base, prudent = valuation_scenario("base"), valuation_scenario("prudent")
        self.assertEqual(evaluate_v(base, prudent)["status"], "UNDETERMINED")

    def test_av_and_deal_are_incremental_and_paired(self):
        base = valuation_scenario("base")
        av = av_increment(8, 2, 3, 0, 0)
        self.assertEqual(av["net_pv_bn"], -3)
        deal = dh_increment(20, -2, 1, 11, 1, 2, 1, .5,
                            base["capital_components_bn"]["dh_equity_and_trs_after_haircut"])
        self.assertAlmostEqual(deal["net_pv_bn"], .8089)
        changed = valuation_scenario("base", av=av, dh=deal)
        self.assertAlmostEqual(changed["per_share_usd"] - base["per_share_usd"],
                               (deal["net_pv_bn"] - 3) / base["shares_bn"])
        with self.assertRaises(ValueError):
            av_increment(8, 2, 3, 1, 0)
        with self.assertRaises(ValueError):
            valuation_scenario("base", av={"net_pv_bn": -8})
        with self.assertRaises(ValueError):
            dh_increment(20, -2, 1, 11, 1, 2, 1, .5, 0)
        with self.assertRaises(ValueError):
            valuation_scenario("base", dh=deal | {"old_investment_pv_bn": 30})
        with self.assertRaises(ValueError):
            valuation_scenario("base", av=av | {"net_pv_bn": 100})
        with self.assertRaises(ValueError):
            av_increment(8, 2, 3, 0, 0, unit="USD million")

    def test_sbc_and_buyback_are_not_free_shares(self):
        r = share_event_ledger(2.056327121, 150.125, .1, .002, 1, .01)
        self.assertEqual(r["extra_sbc_equity_deduction_bn"], 0)
        self.assertEqual(r["future_grant_extra_shares_bn"], 0)
        self.assertAlmostEqual(r["after_buyback_equity_bn"], 149.125)
        self.assertAlmostEqual(r["after_buyback_shares_bn"], 2.046327121)
        with self.assertRaises(ValueError):
            share_event_ledger(2, 100, .1, .01, 0, .01)
        with self.assertRaises(ValueError):
            share_event_ledger(2, 100, .1, .01, 1, 0)

    def test_formal_gate_needs_bounds_and_matching_bridge(self):
        base, prudent = valuation_scenario("base"), valuation_scenario("prudent")
        r = evaluate_v(base, prudent)
        self.assertEqual(r["conditional_result"], "BOTH_BELOW")
        self.assertIn("defensible_bounds", r["missing"])
        self.assertIn("dated_capital_and_dilution_bridge", r["missing"])
        with self.assertRaises(ValueError):
            evaluate_v(base | {"per_share_usd": 100}, prudent)
        good_base = valuation_scenario("base", av=av_increment(0, 10, 0, 0, 0))
        good_prudent = valuation_scenario("prudent", av=av_increment(0, 70, 0, 0, 0))
        self.assertEqual(evaluate_v(good_base, good_prudent)["conditional_result"],
                         "BOTH_MEET_CONDITIONALLY")
        bridge = {"as_of": "2026-09-24", "unit": "USD billion / billion shares",
                  "source_id": "TEST-CAPITAL",
                  "dilution_source_id": "TEST-DILUTION", "shares_bn": base["shares_bn"],
                  "base_bridge_bn": base["capital_bridge_bn"],
                  "prudent_bridge_bn": prudent["capital_bridge_bn"]}
        bounds = {"as_of": "2026-09-24", "unit": "USD/share",
                  "evidence_id": "TEST-BOUNDS",
                  "base_lower_usd": 76.142, "prudent_lower_usd": 69.22,
                  "global_upper_usd": 120}
        self.assertEqual(evaluate_v(good_base, good_prudent, bounds=bounds,
                                    capital_dilution=bridge)["status"], "PASS")
        fragile = evaluate_v(good_base, prudent)
        self.assertEqual(fragile["conditional_result"], "CONDITIONALLY_FRAGILE")
        self.assertEqual(fragile["status"], "UNDETERMINED")
        with self.assertRaises(ValueError):
            evaluate_v(good_base, good_prudent, bounds=bounds,
                       capital_dilution=bridge | {"shares_bn": 2.1})
        with self.assertRaises(ValueError):
            evaluate_v(base, prudent, bounds=bounds, capital_dilution=bridge)
        lower_base = valuation_scenario("base", wacc=.20)
        lower_prudent = valuation_scenario("prudent", wacc=.20)
        low_bridge = bridge | {"base_bridge_bn": lower_base["capital_bridge_bn"],
                               "prudent_bridge_bn": lower_prudent["capital_bridge_bn"]}
        low_bounds = bounds | {"base_lower_usd": 0, "prudent_lower_usd": 0,
                               "global_upper_usd": 68}
        self.assertEqual(evaluate_v(lower_base, lower_prudent, bounds=low_bounds,
                                    capital_dilution=low_bridge)["status"], "FAIL")
        self.assertEqual(evaluate_v(lower_base, lower_prudent, bounds=low_bounds |
                                    {"global_upper_usd": 69.22},
                                    capital_dilution=low_bridge)["status"], "UNDETERMINED")
        for bad in (nan, inf, -inf):
            with self.assertRaises(ValueError):
                av_increment(bad, 0, 0, 0, 0)
            with self.assertRaises(ValueError):
                valuation_scenario("base", wacc=bad)


if __name__ == "__main__":
    unittest.main()
