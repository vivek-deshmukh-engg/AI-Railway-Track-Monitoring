# Data directory

No real railway sensor dataset is included in this repository yet.

The analysis pipeline expects a CSV with these required columns:

```csv
timestamp,node_id,accel_x,accel_y,accel_z,temperature_c
2026-01-01T10:00:00Z,NODE-A,0.02,0.01,9.79,24.5
```

The row above is a schema illustration only, not a measured sample. Use ISO-8601 timestamps (UTC recommended). Acceleration units must be consistent for every row and documented in the dataset metadata. The current code calculates vector magnitude; it does not infer sensor units or calibration.

Do not commit operational railway data, precise infrastructure details or personal information without authorization and a data-governance review.
