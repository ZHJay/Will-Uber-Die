"""P8 report reconciliation and INV-v1/EW-v1 freeze checks; not observed outcomes."""

import hashlib
import json
import re
import unittest

from phase1_scenarios import (EW_THRESHOLDS, HURDLE, INV_COMMON, INV_SCENARIOS, MARGINS_OF_SAFETY,
                              ROOT, evaluate_g, evaluate_r, evaluate_v, ew_series, ew_status,
                              forecast_g, inv_scenario, investment_judgment, valuation_scenario)

REPORT = ROOT / "docs/decision-report-v2.zh-CN.md"
BRIEFING = ROOT / "docs/decision-briefing.zh-CN.html"
FREEZE = ROOT / "data/derived/2026-09-25/inv-ew-v1-freeze.json"
GREEN = dict.fromkeys(("M1", "M2", "M3"), "GREEN")


def money(x):
    return f"${x:.2f}"


def pct(x):
    return f"{x:.1%}"


def signed(x):
    return f"{x:+.2f}pp".replace("-", "−")


class ReportChecks(unittest.TestCase):
    def test_report_numbers_come_from_the_frozen_code(self):
        page = REPORT.read_text(encoding="utf-8")
        j, green = investment_judgment(), investment_judgment(mechanisms=GREEN)
        values, b = j["values"], j["values"]["B"]
        self.assertEqual((j["stance"], j["margin_of_safety"]), ("DEPENDS_ON_WEIGHTS", .20))
        self.assertIsNone(j["breakeven"][0]["worth_if_c_at_most"])  # "观望" under a B-only view
        expected = [money(values[n]) for n in "ABC"] + [pct(j["implied_rates"][n]) for n in "ABC"]
        expected += [money(j["price"] * 1.2), money(b / 1.2), money(b / 1.1),
                     pct(green["breakeven"][.5]["worth_if_c_at_most"])]
        for share in (0, .25, .5):
            worth = j["breakeven"][share]["worth_if_c_at_most"]
            expected += [pct(j["breakeven"][share]["avoid_if_c_above"])] + ([pct(worth)] if worth else [])
        for changes in (dict(capture=.5), dict(mobility_margin_step=-.003), dict(av_outflow=2.2),
                        dict(terminal=.015)):
            expected.append(money(b - inv_scenario("B", **changes)["per_share_usd"]))
        per_tenth = inv_scenario("B", mobility_margin_shift=.001)["per_share_usd"] - b
        take = ew_series()[-1]["EW-03"]
        expected += [money(per_tenth), f"${-take * 10 * per_tenth:.1f}",
                     money(1 / valuation_scenario("base")["shares_bn"]),
                     signed(take), signed(ew_series()[-1]["EW-02"])]
        # A4 caveat: distance to the yellow line, and the UK impact that would turn it green
        yellow = EW_THRESHOLDS["EW-03"][0]
        expected += [f"{yellow - take:.2f}pp",
                     f"{100 * (yellow - ew_series()[-1]['EW-03_reported']):.0f}bp"]
        s = ew_status()
        context, cities = s["ew11_context"], s["u1"]["av_cities_live"]
        expected += [f"{context['waymo_own_app_cities']} 个美国城市自营",
                     f"只有 {context['waymo_uber_cities']} 城经 Uber", f"都是 {int(cities[-1])} 个",
                     "P8-v2", "INV-v1", "EW-v1", "2026-09-26", "不是个人投资建议"]
        for text in expected:
            with self.subTest(text=text):
                self.assertIn(text, page)
        self.assertEqual(s["mechanisms"]["M2"], "YELLOW")
        self.assertIn("**黄灯**：抽成率同比", page)

    def test_briefing_page_matches_the_frozen_code(self):
        page = BRIEFING.read_text(encoding="utf-8")
        data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)[1])
        j, green, rows, s = investment_judgment(), investment_judgment(mechanisms=GREEN), ew_series(), ew_status()
        values, b, last = j["values"], j["values"]["B"], rows[-1]

        def pct1(x):
            return None if x is None else round(100 * x, 1)

        def pp2(x):
            return None if x is None else round(x, 2)

        # chart data block
        self.assertEqual((data["price"], data["mos"]),
                         (j["price"], {"yellow": j["margin_of_safety"], "green": green["margin_of_safety"]}))
        self.assertEqual([(c["id"], c["value"], c["rate"]) for c in data["scenarios"]],
                         [(n, round(values[n], 2), pct1(j["implied_rates"][n])) for n in "ABC"])
        for mode, judgment in (("yellow", j), ("green", green)):
            self.assertEqual([(r["a"], r["worth"], r["avoid"]) for r in data["breakeven"][mode]],
                             [(a, pct1(judgment["breakeven"][a]["worth_if_c_at_most"]),
                               pct1(judgment["breakeven"][a]["avoid_if_c_above"])) for a in (0, .25, .5)])
        changes = {"M2": dict(mobility_margin_step=-.003), "T": dict(terminal=.015),
                   "M1": dict(capture=.5), "M3": dict(av_outflow=2.2)}
        self.assertEqual({d["id"]: d["loss"] for d in data["drivers"]},
                         {k: round(b - inv_scenario("B", **c)["per_share_usd"], 2) for k, c in changes.items()})
        ew = data["ew"]
        self.assertEqual((ew["quarters"], ew["take"], ew["margin"]),
                         ([r["period"] for r in rows], [pp2(r["EW-03"]) for r in rows], [pp2(r["EW-02"]) for r in rows]))
        self.assertEqual(ew["adjusted"], [r["period"] for r in rows
                                          if r["EW-03"] is not None and r["EW-03"] != r["EW-03_reported"]])
        self.assertEqual((ew["take_yellow"], ew["margin_yellow"]), (EW_THRESHOLDS["EW-03"][0], EW_THRESHOLDS["EW-02"][0]))
        context, u1 = s["ew11_context"], s["u1"]
        self.assertEqual(data["waymo"], {"uber": context["waymo_uber_cities"], "own": context["waymo_own_app_cities"],
                                         "next": context["waymo_up_next"]})
        self.assertEqual(data["av_cities"], {"live": u1["av_cities_live"][-1], "h5": EW_THRESHOLDS["EW-08"][0],
                                             "target": u1["av_cities_target_2026"]})
        # numbers written into the slide text
        take, price = last["EW-03"], j["price"]
        per_tenth = inv_scenario("B", mobility_margin_shift=.001)["per_share_usd"] - b
        claims = {c["id"]: c["thresholds"] for c in json.loads(FREEZE.read_text(encoding="utf-8"))["claims"]}
        terminal = [inv_scenario(n)["terminal_fraction"] for n in "ABC"]
        yellow = EW_THRESHOLDS["EW-03"][0]
        expected = [money(price), money(price * 1.2), money(b), pct(j["implied_rates"]["B"]), money(b / 1.2),
                    money(b / 1.1), money(values["C"]), money(b - values["C"]),
                    money(b - inv_scenario("B", **changes["M2"])["per_share_usd"]),
                    money(b - inv_scenario("B", **changes["M1"])["per_share_usd"]),
                    money(per_tenth), f"${-take * 10 * per_tenth:.1f}", f"{-take * 10 * per_tenth / price:.0%}",
                    money(1 / valuation_scenario("base")["shares_bn"]),
                    signed(take), signed(last["EW-02"]), signed(rows[3]["EW-03"]),
                    f"{yellow - take:.2f}pp", f"{100 * (yellow - last['EW-03_reported']):.0f}bp",
                    f"{take - claims['H4']['floor']:.2f}pp",
                    f"{100 * j['breakeven'][0]['avoid_if_c_above']:.0f}%—{100 * j['breakeven'][.5]['avoid_if_c_above']:.0f}%",
                    f"{min(terminal):.0%}—{max(terminal):.0%}",
                    f"{last['EW-01']:.0f}%", f"{last['EW-06']:.2f}%", f"{last['EW-05']:+.1f}%",
                    f"{rows[3]['EW-07_ttm_fcf_growth']:+.1f}%", f"{last['EW-07_ttm_fcf_growth']:+.1f}%",
                    f"${claims['H1']['guidance_low'] / 1000:.2f}bn", f"${claims['H1']['g_line'] / 1000:.2f}bn",
                    f"{context['waymo_uber_cities']} 城经 Uber", f"{context['waymo_own_app_cities']} 城自营",
                    f"{context['waymo_up_next']} 城列为下一站", "P8-v2", "INV-v1", "EW-v1", "不是目标价或个人投资建议"]
        for text in expected:
            with self.subTest(text=text):
                self.assertIn(text, page)

    def test_freeze_record_locks_parameters_data_and_outputs(self):
        record = json.loads(FREEZE.read_text(encoding="utf-8"))
        parameters = json.loads(json.dumps({
            "HURDLE": HURDLE, "MARGINS_OF_SAFETY": MARGINS_OF_SAFETY, "INV_COMMON": INV_COMMON,
            "INV_SCENARIOS": INV_SCENARIOS, "EW_THRESHOLDS": EW_THRESHOLDS}))
        self.assertEqual(record["parameters"], parameters,
                         "frozen INV-v1/EW-v1 parameters changed: create a new version instead")
        for path, digest in record["data_sha256"].items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        j, s, out = investment_judgment(), ew_status(), record["outputs_at_freeze"]
        self.assertEqual((j["stance"], j["margin_of_safety"]), (out["stance"], out["margin_of_safety"]))
        for n in "ABC":
            self.assertAlmostEqual(j["values"][n], out["values_usd"][n], places=9)
            self.assertAlmostEqual(j["implied_rates"][n], out["implied_rates"][n], places=9)
        self.assertEqual((s["mechanisms"], s["indicators"]), (out["mechanisms"], out["indicators"]))
        self.assertEqual((inv_scenario("A")["rule_version"], s["rule_version"]), ("INV-v1", "EW-v1"))
        self.assertEqual([c["id"] for c in record["claims"]], [f"H{i}" for i in range(1, 8)])
        self.assertEqual(record["claims"][0]["thresholds"]["g_line"], forecast_g()[0] * .95)

    def test_investment_and_warning_do_not_rewrite_rgv(self):
        before = (evaluate_r([])["status"], evaluate_g([])["status"])
        investment_judgment()
        ew_status()
        self.assertEqual((evaluate_r([])["status"], evaluate_g([])["status"]), before)
        self.assertEqual(before, ("UNDETERMINED", "UNDETERMINED"))
        v = evaluate_v(valuation_scenario("base"), valuation_scenario("prudent"))
        self.assertEqual((v["status"], v["conditional_result"]), ("UNDETERMINED", "BOTH_BELOW"))


if __name__ == "__main__":
    unittest.main()
