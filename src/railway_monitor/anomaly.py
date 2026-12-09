"""Transparent robust-baseline anomaly scoring; not a trained ML model."""

from __future__ import annotations

from dataclasses import dataclass
import math
from statistics import median
from typing import Iterable

from .schema import SensorRecord


@dataclass(frozen=True)
class RobustBaseline:
    median_magnitude: float
    median_absolute_deviation: float
    sample_count: int


@dataclass(frozen=True)
class AnomalyResult:
    record: SensorRecord
    acceleration_magnitude: float
    robust_z_score: float
    is_anomaly: bool
    baseline_sample_count: int


def fit_baseline(records: Iterable[SensorRecord]) -> RobustBaseline:
    values = [r.acceleration_magnitude for r in records]
    if len(values) < 3:
        raise ValueError("at least 3 baseline samples are required")
    center = median(values)
    mad = median([abs(value - center) for value in values])
    return RobustBaseline(center, mad, len(values))


def score_records(
    records: Iterable[SensorRecord],
    baseline: RobustBaseline,
    threshold: float = 3.5,
) -> list[AnomalyResult]:
    if threshold <= 0:
        raise ValueError("threshold must be greater than zero")

    results: list[AnomalyResult] = []
    scale = 1.4826 * baseline.median_absolute_deviation
    for record in records:
        magnitude = record.acceleration_magnitude
        if scale == 0:
            score = 0.0 if math.isclose(magnitude, baseline.median_magnitude) else math.inf
        else:
            score = abs(magnitude - baseline.median_magnitude) / scale
        results.append(
            AnomalyResult(
                record=record,
                acceleration_magnitude=magnitude,
                robust_z_score=score,
                is_anomaly=score >= threshold,
                baseline_sample_count=baseline.sample_count,
            )
        )
    return results
