"""P7 EW checks on frozen same-release data; thresholds are frozen EW-v1, events synthetic."""

import unittest

from phase1_scenarios import _ew_status, ew_series, ew_status, investment_judgment

LAUNCH = dict(event_id="EV-T1", observed_on="2026-11-01", city="Austin", operator="Waymo",
              channel="own_app", status="live", event_type="own_app_launch", source_id="TEST",
              locator="synthetic", note="test only")


class WarningChecks(unittest.TestCase):
    def test_current_readings_come_from_same_release_columns(self):
        rows = {r["period"]: r for r in ew_series()}
        self.assertEqual(list(rows), ["2024Q3", "2024Q4", "2025Q1", "2025Q2",
                                      "2025Q3", "2025Q4", "2026Q1", "2026Q2"])
        q2 = rows["2026Q2"]
        self.assertEqual(q2["EW-01"], 20)
        self.assertAlmostEqual(q2["EW-01_reported"], 100 * (28988 / 23762 - 1))
        self.assertAlmostEqual(q2["EW-02"], 100 * (2215 / 28988 - 1729 / 23762))
        self.assertAlmostEqual(q2["EW-03"], 100 * (7363 / 28988 - 7288 / 23762) + 4)
        self.assertAlmostEqual(q2["EW-05"], 100 * ((3867 / 208) / (3268 / 180) - 1))
        self.assertAlmostEqual(q2["EW-06"], 100 * 308 / 55227)
        self.assertAlmostEqual(q2["EW-07_ttm_fcf_growth"], 100 * (10116 / 8540 - 1))
        self.assertTrue(all(r["EW-02"] > 0 for r in rows.values()))
        self.assertIsNone(rows["2024Q3"]["EW-03"])  # undisclosed prior-year business-model impact
        self.assertEqual(rows["2025Q4"]["segment_definition"], "segment_operating_income")

    def test_statuses_mechanisms_and_context(self):
        s = ew_status()
        self.assertEqual(s["mechanisms"], {"M1": "GREEN", "M2": "YELLOW", "M3": "GREEN",
                                           "M4": "GREEN", "M5": "GREEN"})
        self.assertEqual((s["indicators"]["EW-03"], s["indicators"]["EW-08"]), ("YELLOW", "PENDING"))
        self.assertFalse(s["m6_masking"])
        self.assertEqual(s["u1"]["av_cities_live"], [7, 7])
        self.assertEqual(s["ew11_context"], {"waymo_own_app_cities": 13, "waymo_uber_cities": 2,
                                             "waymo_up_next": 17, "waymo_ca_trips_2026q2": 4220075})
        self.assertEqual(investment_judgment()["margin_of_safety"], .20)

    def test_boundaries_persistence_and_missing_is_not_green(self):
        self.assertEqual(_ew_status([13, 12.99, 7, 7.5, None, 7], lambda x: x < 13, lambda x: x < 8),
                         ["GREEN", "YELLOW", "YELLOW", "RED", "UNKNOWN", "YELLOW"])

    def test_channel_events_escalate_m1(self):
        s = ew_status([LAUNCH])
        self.assertEqual((s["indicators"]["EW-10"], s["mechanisms"]["M1"]), ("YELLOW", "YELLOW"))
        self.assertEqual(ew_status([LAUNCH | {"city": "Denver"}])["indicators"]["EW-10"], "GREEN")
        exit_ = ew_status([LAUNCH | {"event_type": "uber_exit", "channel": "uber"}])
        self.assertEqual(exit_["mechanisms"]["M1"], "RED")
        self.assertEqual(investment_judgment(mechanisms=exit_["mechanisms"])["stance"], "AVOID")
        with self.assertRaises(ValueError):
            ew_status([LAUNCH | {"event_type": "rumor"}])


if __name__ == "__main__":
    unittest.main()
