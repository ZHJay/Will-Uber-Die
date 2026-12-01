"""P2 R/G observation and conditional-decision checks."""

import unittest
from math import inf, nan
from unittest.mock import patch

from phase1_scenarios import evaluate_g, evaluate_r, forecast_g, history

PERIODS = ("2026Q3", "2026Q4", "2027Q1", "2027Q2")
METRICS = ("gross_bookings", "gaap_operating_income", "operating_cash_flow")
AS_OF = "2027-09-01"  # Synthetic test observations, not a claim about published results.


def actual_r(rows):
    return evaluate_r(rows, as_of=AS_OF)


def actual_g(rows):
    return evaluate_g(rows, as_of=AS_OF)


def row(period, metric, value, kind="scenario", **changes):
    r = dict(period=period, metric=metric, value=value, unit="USD million",
             kind=kind, comparable=True)
    if kind == "actual":
        r.update(source_id="IR-FUTURE", locator="p2 table", available_on="2027-09-01")
    else:
        r["assumption_id"] = "TEST-PATH"
    r.update(changes)
    return r


def r_rows(kind="actual"):
    h = history()
    return [row(p, m, h[q, m], kind) for p, q in zip(PERIODS,
            ("2025Q3", "2025Q4", "2026Q1", "2026Q2")) for m in METRICS]


class P2Checks(unittest.TestCase):
    def test_no_future_actuals_and_reverse_lines(self):
        r, g = evaluate_r([]), evaluate_g([])
        self.assertEqual((r["status"], g["status"]), ("UNDETERMINED", "UNDETERMINED"))
        self.assertEqual(r["reverse_lines"], dict(zip(METRICS, (194059.8, 5360, 7818))))
        self.assertEqual(g["path"], dict(zip(PERIODS, forecast_g())))
        self.assertTrue(r["missing"] and g["missing"])

    def test_r_rolling_and_two_consecutive_same_metric_fail_early(self):
        rows = r_rows()
        for r in rows:
            if r["metric"] == METRICS[0] and r["period"] in PERIODS[:2]:
                r["value"] = 0
        result = actual_r(rows[:6])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["quarters"][0][METRICS[0]]["ttm"], 165882)
        self.assertTrue(result["quarters"][1][METRICS[0]]["breach"])

    def test_r_different_metrics_do_not_combine(self):
        rows = r_rows()
        for r in rows:
            if (r["period"], r["metric"]) in ((PERIODS[0], METRICS[0]),
                                                  (PERIODS[1], METRICS[2])):
                r["value"] = 0
            if (r["period"], r["metric"]) in ((PERIODS[1], METRICS[0]),
                                                  (PERIODS[2], METRICS[2])):
                r["value"] = 100000
        self.assertEqual(actual_r(rows)["status"], "PASS")
        self.assertEqual(actual_r(rows[:3])["status"], "UNDETERMINED")

    def test_r_exact_boundary_missing_and_nonpositive_reference(self):
        rows = r_rows()
        target = rows[0]
        target["value"] = 194059.8 - sum(history()[q, METRICS[0]] for q in
                                            ("2025Q4", "2026Q1", "2026Q2"))
        result = actual_r(rows)
        self.assertEqual(result["status"], "PASS")
        self.assertFalse(result["quarters"][0][METRICS[0]]["breach"])
        target["value"] -= .000001
        self.assertTrue(actual_r(rows)["quarters"][0][METRICS[0]]["breach"])
        target.update(value=None, reason="not reported")
        result = actual_r(rows)
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertTrue(all(q[METRICS[0]]["ttm"] is None for q in result["quarters"]))
        h = history()
        h["2025Q3", METRICS[1]] = -sum(h[q, METRICS[1]] for q in
                                         ("2025Q4", "2026Q1", "2026Q2"))
        with patch("phase1_scenarios.history", return_value=h):
            result = actual_r(r_rows())
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertIsNone(result["reverse_lines"][METRICS[1]])
        self.assertIn("nonpositive", str(result["missing"]))

    def test_g_strict_one_sided_and_comparability(self):
        path = forecast_g()
        rows = [row(p, METRICS[0], b * f, "actual") for p, b, f in
                zip(PERIODS, path, (.95, .94, 1.01, 1))]
        result = actual_g(rows)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual([q["breach"] for q in result["quarters"]],
                         [False, True, False, False])
        for r, b in zip(rows, path):
            r["value"] = b * .95
        self.assertEqual([q["breach"] for q in actual_g(rows)["quarters"]], [False] * 4)
        rows[0]["value"] -= .000001
        self.assertTrue(actual_g(rows)["quarters"][0]["breach"])
        rows[0]["value"] = path[0] * .94
        rows[1]["value"] = path[1] * .94
        self.assertEqual(actual_g(rows[:2])["status"], "FAIL")
        rows[0]["value"] = path[0] * .95
        rows[1].update(comparable=False, reason="no public acquisition bridge")
        self.assertEqual(actual_g(rows)["status"], "UNDETERMINED")
        self.assertIn("no public acquisition bridge", str(actual_g(rows)["missing"]))

    def test_simulations_never_formal_verdicts(self):
        r = r_rows("scenario")
        for item in r:
            if item["metric"] == METRICS[0] and item["period"] in PERIODS[:2]:
                item["value"] = 0
        g = [row(p, METRICS[0], b * .94) for p, b in zip(PERIODS, forecast_g())]
        for result in (evaluate_r(r), evaluate_g(g)):
            self.assertEqual(result["status"], "CONDITIONAL")
            self.assertEqual(result["conditional_result"], "FAIL")

    def test_invalid_input_fails_at_entry(self):
        invalid = [[row(PERIODS[0], METRICS[0], bad)] for bad in (nan, inf, -inf)]
        invalid += [
            [row(PERIODS[0], METRICS[0], 10, unit="USD billion")],
            [row(PERIODS[0], METRICS[0], -1)],
            [row(PERIODS[0], METRICS[0], 10, "actual", source_id="")],
            [row(PERIODS[0], METRICS[0], 10, "actual", available_on="2026-09-25")],
            [row(PERIODS[0], METRICS[0], 10, comparable=False)],
            [row(PERIODS[0], METRICS[0], None)],
            [row(PERIODS[0], METRICS[0], None, reason=42)],
            [row("2027Q3", METRICS[0], 10)],
            [row(PERIODS[0], METRICS[0], 10)] * 2,
            [row(PERIODS[0], METRICS[0], 10), row(PERIODS[1], METRICS[0], 10, "actual")],
        ]
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                actual_r(rows)
        with self.assertRaises(ValueError):
            evaluate_g([row(PERIODS[0], METRICS[1], 100)])


if __name__ == "__main__":
    unittest.main()
