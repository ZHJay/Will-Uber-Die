"""P3 synthetic ledger checks; none of these values are observed city facts."""

import unittest
from math import inf, nan

from phase1_scenarios import city_ledger, city_sensitivity, causal_readiness


INPUTS = dict(vehicles=10, hours_per_day=12, availability=.75,
              uber_trips_per_day=4, direct_trips_per_day=2,
              uber_cycle_hours=1.5, direct_cycle_hours=1,
              uber_price=15, settlement=5, uber_variable_cost=2,
              fleet_variable_cost=6, direct_price=12, direct_variable_cost=7,
              fixed_transfer=-1000, uber_fixed_cost=2000, fleet_fixed_cost=3000,
              human_contribution=4000, human_baseline=7000,
              uber_outside_profit=0, fleet_outside_profit=10000)


class CityChecks(unittest.TestCase):
    def test_ledger_and_static_settlement_range(self):
        result = city_ledger(**INPUTS)
        self.assertEqual(result["output_identity"], "conditional_scenario")
        self.assertEqual(result["assumption_id"], "A-CITY-P3-LEDGER")
        self.assertEqual(result["inputs"], INPUTS)
        self.assertEqual(result["av_trips"], 14600)
        self.assertEqual(result["direct_trips"], 7300)
        self.assertEqual(result["hours_used_per_day"], 80)
        self.assertEqual(result["hours_available_per_day"], 90)
        self.assertEqual(result["av_contribution"], 43800)
        self.assertEqual(result["uber_profit"], 44800)
        self.assertEqual(result["fleet_profit"], 92900)
        self.assertEqual(result["joint_profit"], result["uber_profit"] + result["fleet_profit"])
        self.assertEqual(result["joint_profit"], 137700)
        self.assertEqual(result["uber_increment"], 37800)
        self.assertEqual(result["settlement_total"], 72000)
        self.assertEqual(result["settlement_range"], {"min": 27200, "max": 154900,
                                                      "surplus": 127700})
        self.assertEqual(result["average_av_contribution"], 3)
        self.assertEqual(result["break_even_av_contribution"], 6000 / 14600)

    def test_settlement_offsets_and_zero_order_guarantee(self):
        original = city_ledger(**INPUTS)
        for changes in ({"settlement": 7}, {"fixed_transfer": -3000}):
            changed = city_ledger(**(INPUTS | changes))
            self.assertEqual(changed["joint_profit"], original["joint_profit"])
            self.assertEqual(changed["settlement_range"], original["settlement_range"])
            self.assertEqual(changed["uber_profit"] - original["uber_profit"],
                             changed["settlement_total"] - original["settlement_total"])
            self.assertEqual(changed["fleet_profit"] - original["fleet_profit"],
                             original["settlement_total"] - changed["settlement_total"])
        zero = city_ledger(**(INPUTS | {"vehicles": 0, "uber_trips_per_day": 0,
                                       "direct_trips_per_day": 0, "fixed_transfer": -1000}))
        self.assertEqual(zero["av_contribution"], 0)
        self.assertIsNone(zero["average_av_contribution"])
        self.assertIsNone(zero["break_even_av_contribution"])
        self.assertEqual(zero["uber_profit"], 1000)
        self.assertEqual(zero["fleet_profit"], -2000)
        idle = city_ledger(**(INPUTS | {"uber_trips_per_day": 0,
                                       "direct_trips_per_day": 0}))
        self.assertEqual(idle["uber_profit"], 1000)
        self.assertEqual(idle["fleet_profit"], -2000)

    def test_capacity_shared_across_apps_and_validated(self):
        city_ledger(**(INPUTS | {"direct_trips_per_day": 3}))  # exactly 90 h/day
        with self.assertRaises(ValueError):
            city_ledger(**(INPUTS | {"direct_trips_per_day": 3.01}))
        for changes in ({"availability": 1.01}, {"vehicles": -1},
                        {"uber_price": -1}, {"uber_trips_per_day": nan},
                        {"fixed_transfer": inf}, {"fleet_outside_profit": None}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                city_ledger(**(INPUTS | changes))

    def test_two_dimensional_sensitivity_and_causal_firewall(self):
        result = city_sensitivity(vehicles=100, daily_trips=[0, 8, 10],
                                  av_contributions=[2, 3], human_per_trip=4,
                                  cannibalized=.5, fixed_per_vehicle=1000,
                                  guarantee=100000, available_hours=12, cycle_hours=1.5)
        self.assertEqual(len(result["cells"]), 6)
        self.assertEqual(result["assumption_id"], "A-CITY-PARAM")
        self.assertEqual(result["inputs"]["available_hours"], 12)
        self.assertIsNone(result["identified_bounds"])
        self.assertEqual(result["cells"][0]["uber_increment"], -200000)
        self.assertIsNone(result["cells"][0]["break_even_per_trip"])
        self.assertEqual(result["cells"][4]["capacity_status"], "INFEASIBLE")
        self.assertIsNone(result["cells"][4]["uber_increment"])
        self.assertEqual(result["cells"][3]["uber_increment"], 92000)
        self.assertEqual(causal_readiness()["status"], "NO-GO")
        self.assertIn("comparable_control", causal_readiness()["missing"])
        with self.assertRaises(ValueError):
            city_sensitivity(100, [8, inf], [2], 4, .5, 1000, 0)

    def test_human_cannibalization_endpoints(self):
        from phase1_scenarios import city
        none = city(10, 2, 3, 4, 0, 0, 0)
        all_orders = city(10, 2, 3, 4, 1, 0, 0)
        self.assertEqual(none["uber_increment"] - all_orders["uber_increment"],
                         10 * 2 * 365 * 4)
        self.assertEqual((none["break_even_per_trip"], all_orders["break_even_per_trip"]),
                         (0, 4))


if __name__ == "__main__":
    unittest.main()
