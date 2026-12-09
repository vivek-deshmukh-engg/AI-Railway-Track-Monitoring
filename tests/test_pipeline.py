from datetime import datetime, timezone
import unittest

from railway_monitor.anomaly import fit_baseline, score_records
from railway_monitor.schema import parse_record


def make_row(timestamp: str, x: str, y: str = "0", z: str = "0"):
    return {
        "timestamp": timestamp,
        "node_id": "NODE-A",
        "accel_x": x,
        "accel_y": y,
        "accel_z": z,
        "temperature_c": "24.5",
    }


class SchemaTests(unittest.TestCase):
    def test_parse_valid_record_and_magnitude(self):
        record = parse_record(make_row("2026-01-01T10:00:00Z", "3", "4", "0"), 2)
        self.assertAlmostEqual(record.acceleration_magnitude, 5.0)
        self.assertEqual(record.node_id, "NODE-A")
        self.assertEqual(record.timestamp.tzinfo, timezone.utc)

    def test_reject_non_finite_sensor_value(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            parse_record(make_row("2026-01-01T10:00:00Z", "nan"), 2)

    def test_reject_invalid_timestamp(self):
        with self.assertRaisesRegex(ValueError, "ISO-8601"):
            parse_record(make_row("not-a-date", "1"), 2)


class AnomalyTests(unittest.TestCase):
    def test_baseline_flags_large_deviation(self):
        baseline_records = [
            parse_record(make_row(f"2026-01-01T10:00:{i:02d}+00:00", "1.0"), i + 2)
            for i in range(5)
        ]
        baseline = fit_baseline(baseline_records)
        candidates = [
            parse_record(make_row("2026-01-01T10:01:00+00:00", "1.0"), 10),
            parse_record(make_row("2026-01-01T10:01:01+00:00", "8.0"), 11),
        ]
        results = score_records(candidates, baseline)
        self.assertFalse(results[0].is_anomaly)
        self.assertTrue(results[1].is_anomaly)

    def test_requires_minimum_baseline_samples(self):
        one = parse_record(make_row("2026-01-01T10:00:00+00:00", "1.0"), 2)
        with self.assertRaisesRegex(ValueError, "at least 3"):
            fit_baseline([one])


if __name__ == "__main__":
    unittest.main()
