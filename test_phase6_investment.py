"""P6 INV checks; INV-v1 parameters frozen 2026-09-26, not observed outcomes."""

import unittest
from math import inf, nan

from phase1_scenarios import (INV_SCENARIOS, PRICE, SCENARIOS, breakeven_c_weight, dcf_equity,
                              implied_rate, inv_base, inv_exposure, inv_inputs, inv_scenario,
                              investment_judgment, p4_inputs, solve, valuation_scenario)

GREEN = dict.fromkeys(("M1", "M2", "M3"), "GREEN")


def p4_value(case="base", **changes):
    return dcf_equity(**p4_inputs(case, **changes))["per_share_usd"]


class InvestmentChecks(unittest.TestCase):
    def test_engine_reproduces_p4_and_the_reverse_table(self):
        for case in SCENARIOS:
            self.assertAlmostEqual(p4_value(case), valuation_scenario(case)["per_share_usd"], places=9)
        self.assertAlmostEqual(implied_rate(p4_inputs("base")), .1091, places=4)
        self.assertAlmostEqual(implied_rate(p4_inputs("prudent")), .0765, places=4)
        m, g = SCENARIOS["base"]["margin"], SCENARIOS["base"]["growth"]
        k = solve(lambda k: p4_value(margin=tuple(x * k for x in m)), PRICE, .5, 1.5)
        self.assertAlmostEqual(m[-1] * k, .180, places=3)
        d = solve(lambda d: p4_value(growth=tuple(x + d for x in g)), PRICE, -.1, .1)
        self.assertAlmostEqual(d, -.0137, places=4)
        k = solve(lambda k: p4_value(growth=SCENARIOS["prudent"]["growth"],
                                     margin=tuple(x * k for x in m)), PRICE, .5, 2)
        self.assertAlmostEqual(m[-1] * k, .203, places=3)
        base = p4_value()
        for prudent, expected in ((p4_value("prudent"), .110), (p4_value("prudent", rate=.105), .139)):
            self.assertAlmostEqual(breakeven_c_weight(base, base, prudent, PRICE, 0, 0), expected, places=3)

    def test_base_year_reconciles_to_gaap_and_exposure_is_sourced(self):
        b = inv_base()
        tree = sum(b["segment_share"][s] * b["segment_margin"][s] for s in b["segment_share"])
        self.assertAlmostEqual(tree - b["corporate_and_other"], b["ebit_margin"], places=12)
        self.assertAlmostEqual(b["ebit_margin"], 3813 / 111742, places=12)
        self.assertAlmostEqual(b["gb_2026e_bn"], (111742 + 59250 + 54140 * 59250 / 49740) / 1000)
        e = inv_exposure()
        self.assertEqual((e["us_share"], e["top20_share"]), (.5, .3))
        self.assertLess(e["us_share_ex_freight"], .5)
        self.assertGreater(e["us_share_with_freight"], .5)

    def test_scenarios_are_ordered_derived_and_consistent(self):
        values = {n: inv_scenario(n)["per_share_usd"] for n in INV_SCENARIOS}
        self.assertGreater(values["A"], values["B"])
        self.assertGreater(values["B"], values["C"])
        self.assertAlmostEqual(values["B"], 80.99, places=2)  # frozen INV-v1 regression anchor
        loss = inv_exposure()["exposed_share"] * INV_SCENARIOS["C"]["capture"]
        for c, b in zip(inv_scenario("C")["mobility_growth"], INV_SCENARIOS["B"]["mobility_growth"]):
            self.assertAlmostEqual(c, (1 + b) * (1 - loss) ** .2 - 1)
        r = inv_scenario("B")
        self.assertAlmostEqual(r["equity_bn"], r["operating_ev_bn"] - r["av_outflow_pv_bn"]
                               + valuation_scenario("base")["capital_bridge_bn"])
        with self.assertRaises(ValueError):
            inv_inputs("B", capex=.001)  # terminal CapEx below D&A

    def test_breakeven_edges_and_judgment_rules(self):
        self.assertIsNone(breakeven_c_weight(90, 80, 50, 70, 0, .2))
        self.assertEqual(breakeven_c_weight(90, 80, 90, 70, 0, .1), 1.0)
        self.assertAlmostEqual(breakeven_c_weight(100, 80, 40, 70, .5, 0), .4)
        for bad in ((90, 80, 50, 70, 1.5, 0), (90, 80, 50, 0, .5, 0), (90, 80, nan, 70, .5, 0)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                breakeven_c_weight(*bad)
        j = investment_judgment(mechanisms=GREEN)
        self.assertEqual((j["stance"], j["margin_of_safety"]), ("DEPENDS_ON_WEIGHTS", .10))
        b_only = {"A": 0, "B": 1, "C": 0}
        self.assertEqual(investment_judgment(weights=b_only, mechanisms=GREEN)["stance"],
                         "WORTH_CONDITIONAL")
        self.assertEqual(investment_judgment(weights=b_only, mechanisms=GREEN | {"M2": "YELLOW"})["stance"],
                         "WATCH")
        self.assertEqual(investment_judgment(weights={"A": 0, "B": 0, "C": 1}, mechanisms=GREEN)["stance"],
                         "AVOID")
        red = GREEN | {"M1": "RED"}
        self.assertEqual(investment_judgment(weights=b_only, mechanisms=red)["stance"], "AVOID")
        cheap = inv_scenario("C")["per_share_usd"] - 1
        self.assertNotEqual(investment_judgment(price=cheap, weights=b_only, mechanisms=red)["stance"],
                            "AVOID")
        with self.assertRaises(ValueError):
            investment_judgment(weights={"A": .5, "B": .6, "C": 0}, mechanisms=GREEN)

    def test_nonfinite_bracketing_and_shape_errors(self):
        for bad in (nan, inf):
            with self.assertRaises(ValueError):
                p4_value(rate=bad)
            with self.assertRaises(ValueError):
                implied_rate(p4_inputs("base"), bad)
        with self.assertRaises(ValueError):
            implied_rate(p4_inputs("base"), .01)  # too cheap to bracket below a 100% return
        with self.assertRaises(ValueError):
            p4_value(rate=.02)  # rate at or below terminal growth
        with self.assertRaises(ValueError):
            p4_value(growth=(.1, .1))


if __name__ == "__main__":
    unittest.main()
