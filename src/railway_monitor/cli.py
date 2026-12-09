"""Command-line CSV validation and anomaly scoring."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
import sys

from .anomaly import fit_baseline, score_records
from .schema import SensorRecord, parse_record


def load_records(path: Path) -> tuple[list[SensorRecord], list[str]]:
    records: list[SensorRecord] = []
    errors: list[str] = []
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("input CSV is empty or has no header")
        missing = [name for name in ("timestamp", "node_id", "accel_x", "accel_y", "accel_z")
                   if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
        for line_number, row in enumerate(reader, start=2):
            try:
                records.append(parse_record(row, line_number))
            except ValueError as exc:
                errors.append(str(exc))
    return records, errors


def analyse(records: list[SensorRecord], baseline_samples: int, threshold: float):
    by_node: dict[str, list[SensorRecord]] = defaultdict(list)
    for record in records:
        by_node[record.node_id].append(record)

    results = []
    for node_id, node_records in sorted(by_node.items()):
        node_records.sort(key=lambda item: item.timestamp)
        if len(node_records) <= baseline_samples:
            raise ValueError(
                f"node {node_id!r} has {len(node_records)} records; "
                f"need more than baseline_samples={baseline_samples}"
            )
        baseline = fit_baseline(node_records[:baseline_samples])
        results.extend(score_records(node_records[baseline_samples:], baseline, threshold))
    return results


def write_results(path: Path, results) -> None:
    fields = [
        "timestamp", "node_id", "accel_x", "accel_y", "accel_z",
        "temperature_c", "acceleration_magnitude", "robust_z_score",
        "is_anomaly", "baseline_sample_count",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in results:
            record = item.record
            writer.writerow({
                "timestamp": record.timestamp.isoformat(),
                "node_id": record.node_id,
                "accel_x": record.accel_x,
                "accel_y": record.accel_y,
                "accel_z": record.accel_z,
                "temperature_c": "" if record.temperature_c is None else record.temperature_c,
                "acceleration_magnitude": f"{item.acceleration_magnitude:.6f}",
                "robust_z_score": "inf" if item.robust_z_score == float("inf") else f"{item.robust_z_score:.6f}",
                "is_anomaly": item.is_anomaly,
                "baseline_sample_count": item.baseline_sample_count,
            })


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate railway sensor CSV and score acceleration anomalies."
    )
    parser.add_argument("input_csv", type=Path, help="Input CSV telemetry file")
    parser.add_argument("--output", type=Path, default=Path("anomaly_results.csv"))
    parser.add_argument("--baseline-samples", type=int, default=20)
    parser.add_argument("--threshold", type=float, default=3.5)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.baseline_samples < 3:
        print("error: --baseline-samples must be at least 3", file=sys.stderr)
        return 2
    try:
        records, errors = load_records(args.input_csv)
        if errors:
            print(f"Rejected {len(errors)} malformed row(s):", file=sys.stderr)
            for error in errors:
                print(f"  - {error}", file=sys.stderr)
        if not records:
            raise ValueError("no valid telemetry rows found")
        results = analyse(records, args.baseline_samples, args.threshold)
        write_results(args.output, results)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    anomaly_count = sum(item.is_anomaly for item in results)
    print(f"Valid records: {len(records)}")
    print(f"Scored records: {len(results)}")
    print(f"Anomalies flagged: {anomaly_count}")
    print(f"Results written to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
