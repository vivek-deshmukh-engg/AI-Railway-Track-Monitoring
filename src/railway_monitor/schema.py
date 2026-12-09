"""Input schema and validation for trackside sensor CSV records."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import math
from typing import Mapping


@dataclass(frozen=True)
class SensorRecord:
    timestamp: datetime
    node_id: str
    accel_x: float
    accel_y: float
    accel_z: float
    temperature_c: float | None = None

    @property
    def acceleration_magnitude(self) -> float:
        return math.sqrt(
            self.accel_x * self.accel_x
            + self.accel_y * self.accel_y
            + self.accel_z * self.accel_z
        )


REQUIRED_COLUMNS = ("timestamp", "node_id", "accel_x", "accel_y", "accel_z")


def _finite_float(value: str | None, field: str, line_number: int) -> float:
    if value is None or not value.strip():
        raise ValueError(f"line {line_number}: missing {field}")
    try:
        parsed = float(value)
    except ValueError as exc:
        raise ValueError(f"line {line_number}: {field} must be numeric") from exc
    if not math.isfinite(parsed):
        raise ValueError(f"line {line_number}: {field} must be finite")
    return parsed


def parse_record(row: Mapping[str, str], line_number: int) -> SensorRecord:
    """Parse one CSV row. Timestamp must be ISO-8601; timezone is recommended."""
    missing = [name for name in REQUIRED_COLUMNS if name not in row]
    if missing:
        raise ValueError(f"line {line_number}: missing columns: {', '.join(missing)}")

    timestamp_text = (row.get("timestamp") or "").strip()
    node_id = (row.get("node_id") or "").strip()
    if not timestamp_text:
        raise ValueError(f"line {line_number}: missing timestamp")
    if not node_id:
        raise ValueError(f"line {line_number}: missing node_id")

    try:
        timestamp = datetime.fromisoformat(timestamp_text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"line {line_number}: timestamp must be ISO-8601") from exc

    temperature_text = (row.get("temperature_c") or "").strip()
    temperature = (
        _finite_float(temperature_text, "temperature_c", line_number)
        if temperature_text else None
    )

    return SensorRecord(
        timestamp=timestamp,
        node_id=node_id,
        accel_x=_finite_float(row.get("accel_x"), "accel_x", line_number),
        accel_y=_finite_float(row.get("accel_y"), "accel_y", line_number),
        accel_z=_finite_float(row.get("accel_z"), "accel_z", line_number),
        temperature_c=temperature,
    )
