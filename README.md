# AI-Powered Distributed Railway Track Health Monitoring

A software reference prototype for validating time-stamped trackside sensor telemetry and flagging unusual acceleration-magnitude readings against a per-node baseline.

> **Implementation status:** This repository now contains a Python CSV ingestion/validation pipeline, acceleration feature calculation, a transparent median/MAD anomaly-scoring baseline, a command-line interface and unit tests. It does **not** contain a deployed sensor network, railway installation, trained machine-learning model, real railway dataset, or field-test results. The anomaly scorer is a statistical baseline, not predictive maintenance or a failure prediction model.

## 1. Problem and scope

Trackside condition monitoring can produce time-series data that needs quality checks, contextual analysis and inspection prioritization. This repository starts with the software data path rather than assuming a specific sensor network or making unsafe claims about railway deployment.

The current prototype accepts CSV records containing a node identifier, timestamp and three-axis acceleration. It validates records, calculates acceleration magnitude and scores observations against an initial baseline for each node.

This is an offline research/learning tool. It is not connected to operational railway infrastructure and must not be used to make safety-critical decisions.

## 2. Implemented software

- CSV input with required-field validation.
- ISO-8601 timestamp parsing.
- Finite numeric checks to reject NaN and infinity.
- Per-node sorting and baseline separation.
- Three-axis acceleration magnitude calculation.
- Median and median absolute deviation (MAD) baseline.
- Robust z-score anomaly flagging.
- CSV output with feature values, anomaly flags and baseline sample count.
- Unit tests for parsing, validation and anomaly scoring.

## 3. Data format

Required columns:

| Column | Description |
|---|---|
| `timestamp` | ISO-8601 timestamp; UTC is recommended |
| `node_id` | Stable identifier for the sensing node |
| `accel_x` | Acceleration X-axis value |
| `accel_y` | Acceleration Y-axis value |
| `accel_z` | Acceleration Z-axis value |
| `temperature_c` | Optional temperature in °C |

Example schema (illustrative only; not measured railway data):

```csv
timestamp,node_id,accel_x,accel_y,accel_z,temperature_c
2026-01-01T10:00:00Z,NODE-A,0.02,0.01,9.79,24.5
```

Acceleration units must be consistent within the input file and documented by whoever collected the data. The current pipeline does not infer units, apply sensor calibration or compensate for mounting orientation.

## 4. Analysis method

For each node independently:

1. Sort records by timestamp.
2. Use the first `N` valid records as the baseline (default `N=20`).
3. Calculate acceleration magnitude:

```text
magnitude = sqrt(accel_x² + accel_y² + accel_z²)
```

4. Calculate the baseline median and median absolute deviation (MAD).
5. Score subsequent records using:

```text
robust_z = abs(value - baseline_median) / (1.4826 × MAD)
```

6. Flag a candidate anomaly when robust z-score is greater than or equal to the selected threshold (default 3.5).

If MAD is zero, a value equal to the baseline median receives score 0; a different value receives an infinite score. This makes constant baselines sensitive to any deviation and must be interpreted carefully.

The first baseline records are not written to the scored output. They are used to estimate normal behavior for that node.

## 5. Setup

Requires Python 3.10 or later. The current implementation uses only the Python standard library at runtime.

Clone the repository and install the local package:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

python -m pip install -e .
```

## 6. Run the pipeline

```bash
railway-monitor data/your_sensor_data.csv --baseline-samples 20 --threshold 3.5 --output results.csv
```

You can also run it without installing the command-line entry point:

```bash
python -m railway_monitor.cli data/your_sensor_data.csv --baseline-samples 20 --threshold 3.5 --output results.csv
```

The input file must contain more than the configured number of valid baseline records for every node. Invalid rows are reported to standard error and skipped; if a node does not have enough valid rows beyond its baseline, analysis stops with an error.

## 7. Run tests

```bash
python -m unittest discover -s tests -v
```

The tests cover valid record parsing, invalid timestamps, non-finite sensor values, minimum baseline size and a large deviation against a constant baseline.

## 8. Repository structure

```text
AI-Railway-Track-Monitoring/
├── data/
│   └── README.md
├── docs/
├── src/
│   └── railway_monitor/
│       ├── __init__.py
│       ├── anomaly.py
│       ├── cli.py
│       └── schema.py
├── tests/
│   └── test_pipeline.py
├── pyproject.toml
└── README.md
```

## 9. Important limitations

- No real sensor dataset is bundled.
- No sensor node firmware, gateway, radio link or dashboard is implemented yet.
- No trained AI model is included.
- A statistical outlier is not necessarily a rail defect; it may be caused by train speed, sensor mounting, weather, maintenance activity, sensor faults or data corruption.
- The baseline assumes the first N valid records represent normal operation. If they contain abnormal conditions, scores can be misleading.
- This is not a predictive-maintenance model and does not estimate remaining useful life or predict a failure date.
- No railway field testing, safety approval or operational validation is claimed.

## 10. Planned development

1. Define the exact condition and inspection question with a railway-domain expert.
2. Choose and document a safe, authorized bench sensor setup.
3. Add sampling-rate, sensor calibration, unit and node metadata.
4. Add windowed time/frequency features after validating acquisition quality.
5. Collect permission-cleared labelled data and compare the baseline with suitable supervised models.
6. Evaluate false alarms, missed detections, latency and node communication reliability.
7. Add a gateway/dashboard only after the data contract and transport are defined.

Any physical railway testing requires explicit authorization and an approved safety plan. Do not enter track areas, attach devices to operational infrastructure or interfere with signalling systems.

## Author

**Vivek Deshmukh** · Electronics and Telecommunication Engineering
