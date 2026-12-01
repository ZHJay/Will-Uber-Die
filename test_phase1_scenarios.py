"""Small executable checks for the explicitly assumed phase-one scenarios."""

import unittest
from math import inf, nan

from phase1_scenarios import SCENARIOS, city, forecast_g, proxy_r, valuation


class ScenarioChecks(unittest.TestCase):
    def test_nonfinite_numeric_inputs_are_rejected(self):
        for bad in (nan, inf, -inf):
            with self.subTest(function="forecast_g", bad=bad), self.assertRaises(ValueError):
                forecast_g(bad)
            for i in range(3):
                factors = [1, 1, 1]
                factors[i] = bad
                with self.subTest(function="proxy_r", index=i, bad=bad), self.assertRaises(ValueError):
                    proxy_r(factors)
            city_args = [100, 8, 3, 4, .5, 1000, 0, 16, 1.5]
            for i in range(len(city_args)):
                values = city_args.copy()
                values[i] = bad
                with self.subTest(function="city", index=i, bad=bad), self.assertRaises(ValueError):
                    city(*values)
            for name in ("av_net_pv", "dh_net_pv", "wacc"):
                with self.subTest(function="valuation", name=name, bad=bad), self.assertRaises(ValueError):
                    valuation("base", **{name: bad})

    def test_existing_scenario_outputs_stay_fixed(self):
        self.assertEqual(proxy_r((.85, .75, .70)), (False, False, False))
        self.assertAlmostEqual(forecast_g()[1], 64491.254523522314)
        self.assertAlmostEqual(valuation("base")["per_share"], 73.00615826324625)
        self.assertAlmostEqual(valuation("prudent")["per_share"], 38.4677474163624)
        self.assertEqual(city(175, 8, 3, 4, .5, 1000, 0)["uber_increment"], 336000)

    def test_nonfinite_builtin_scenario_is_rejected(self):
        for key, index in (("growth", 0), ("margin", 0), ("tax", None),
                           ("capex", None), ("nwc", None), ("wacc", None),
                           ("terminal", None), ("cash_reserve", None),
                           ("investment_haircut", None)):
            original = SCENARIOS["base"][key]
            try:
                SCENARIOS["base"][key] = ((nan,) + original[1:]) if index is not None else nan
                with self.subTest(key=key), self.assertRaises(ValueError):
                    valuation("base")
            finally:
                SCENARIOS["base"][key] = original

    def test_zero_trips_still_pays_guarantee(self):
        result = city(vehicles=0, trips_per_day=0, uber_per_trip=3, human_per_trip=4,
                      cannibalized=0, fixed_per_vehicle=0, guarantee=100)
        self.assertEqual(result["av_trips"], 0)
        self.assertEqual(result["uber_increment"], -100)

    def test_cannibalization_and_shared_capacity(self):
        result = city(vehicles=100, trips_per_day=8, uber_per_trip=3, human_per_trip=4,
                      cannibalized=.5, fixed_per_vehicle=1000, guarantee=0,
                      available_hours=16, cycle_hours=1.5)
        self.assertEqual(result["av_trips"], 292000)
        self.assertEqual(result["uber_increment"], 192000)
        with self.assertRaises(ValueError):
            city(100, 12, 3, 4, .5, 1000, 0, available_hours=16, cycle_hours=1.5)

    def test_g_boundary_is_not_observed_result(self):
        path = forecast_g()
        self.assertEqual(len(path), 4)
        self.assertEqual(path[0], 59250)
        self.assertAlmostEqual(path[0] * .95, 56287.5)
        self.assertAlmostEqual(path[1], 64491.2545, places=3)
        self.assertAlmostEqual(path[3], 69115.4704, places=3)

    def test_r_flat_proxy_and_cash_stress(self):
        self.assertEqual(proxy_r((1, 1, 1)), (True, True, True))
        self.assertEqual(proxy_r((1, 1, .7)), (True, True, False))

    def test_v_never_stacks_acquisition_price_on_existing_business(self):
        base = valuation("base", av_net_pv=0, dh_net_pv=0)
        self.assertAlmostEqual(base["per_share"], 73.01, places=2)
        self.assertAlmostEqual(valuation("base", av_net_pv=-8.0148, dh_net_pv=0)["per_share"], 69.11, places=2)
        self.assertAlmostEqual(valuation("base", av_net_pv=0, dh_net_pv=6.45)["per_share"], 76.14, places=2)
        with self.assertRaises(ValueError):
            valuation("base", av_net_pv=0, dh_net_pv=0, wacc=.02)
        self.assertAlmostEqual(valuation("prudent", av_net_pv=-7.691036, dh_net_pv=-5)["per_share"], 32.30, places=2)
        self.assertAlmostEqual(valuation("base", av_net_pv=-8.014815 / 2, dh_net_pv=10)["per_share"], 75.92, places=2)


if __name__ == "__main__":
    unittest.main()
