# Baseline anomaly-scoring method

## Why this baseline exists

The repository currently has no labelled railway sensor dataset. A transparent statistical baseline is therefore used as a first software milestone. It is intended to demonstrate the data path and create a comparison point for later models.

## Feature

For each row, the pipeline calculates the Euclidean magnitude of the three acceleration axes:

```text
a = sqrt(ax² + ay² + az²)
```

The current implementation does not remove gravity, estimate orientation, resample irregular timestamps, filter vibration or compensate for train speed. The acceleration units and sensor calibration must be known before comparing data across devices.

## Baseline

For each node, the first N valid records are used to calculate:

- Median magnitude.
- Median absolute deviation (MAD).

The robust z-score for each later record is:

```text
z_robust = abs(a - median) / (1.4826 × MAD)
```

A record is flagged when the score is greater than or equal to the configured threshold.

## Assumptions and failure modes

- The first N records are representative of normal operation.
- A single scalar magnitude is sufficient for this initial baseline.
- The node's calibration and orientation remain stable.
- Time ordering is meaningful and timestamps are correctly recorded.
- A statistical outlier is only a review candidate, not a confirmed defect.

The method can miss gradual degradation, periodic defects or changes that do not produce a large magnitude deviation. It can also flag normal train passage variation, mounting changes, sensor saturation or communication faults.

## Future comparison

Once a permission-cleared labelled dataset exists, compare this baseline with:
- Windowed time-domain features.
- Frequency-domain features with a documented sampling rate.
- Per-node control limits.
- Supervised classification only if reliable labels and independent test splits are available.

Report false alarms per operating hour or distance, recall by defect class, latency and data-quality failures. Do not report only accuracy on an imbalanced dataset.
