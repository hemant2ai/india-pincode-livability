import unittest

from sync_localities import (
    SEED_LOCALITIES,
    apply_aqi_deltas,
    build_locality_record,
    classify_aqi,
    estimate_cpcb_naqi,
)


class TestPinCodeLocalityRadar(unittest.TestCase):
    def test_classify_aqi_ranges(self) -> None:
        self.assertEqual(classify_aqi(None), "Unknown")
        self.assertEqual(classify_aqi(38), "Good")
        self.assertEqual(classify_aqi(85), "Moderate")
        self.assertEqual(classify_aqi(140), "Unhealthy (Sensitive)")
        self.assertEqual(classify_aqi(180), "Unhealthy")
        self.assertEqual(classify_aqi(250), "Very Unhealthy")
        self.assertEqual(classify_aqi(340), "Hazardous")

    def test_estimate_cpcb_naqi(self) -> None:
        val, cat = estimate_cpcb_naqi(35.6, 38.1)
        self.assertIsNotNone(val)
        self.assertEqual(cat, "Satisfactory")
        self.assertEqual(estimate_cpcb_naqi(None, None), (None, "Unknown"))

    def test_build_locality_record_attaches_rera_and_handles_missing_aqi(self) -> None:
        seed = SEED_LOCALITIES[0]
        rec = build_locality_record(seed, None)
        self.assertEqual(rec["pincode"], "560038")
        self.assertEqual(rec["aqi_category"], "Unknown")
        self.assertIn("karnataka.gov.in", rec["rera_url"])

        rec_live = build_locality_record(seed, {"us_aqi": 72, "pm2_5": 21.5, "pm10": 40.0})
        self.assertEqual(rec_live["aqi_category"], "Moderate")
        self.assertEqual(rec_live["pm2_5"], 21.5)
        self.assertIsNotNone(rec_live["cpcb_naqi_est"])

    def test_aqi_delta_and_spike_detection(self) -> None:
        rec = build_locality_record(SEED_LOCALITIES[0], {"us_aqi": 115})
        prev = {"560038": {"us_aqi": 80}}
        apply_aqi_deltas([rec], prev)
        self.assertEqual(rec["prev_us_aqi"], 80)
        self.assertEqual(rec["aqi_delta"], 35.0)
        self.assertTrue(rec["aqi_spike"])


if __name__ == "__main__":
    unittest.main()
