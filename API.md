# Pipeline Monitor API

The backend simulates sensor readings for pipeline segments, flags readings that fall outside a segment's safe limits, and serves everything as JSON. The data is simulated. The segments are fictional.

**Base URL (local):** `http://127.0.0.1:8000`
**Interactive docs:** `http://127.0.0.1:8000/docs`

## Units

| Value | Unit |
|---|---|
| `pressure` | bar |
| `temperature` | degrees Celsius |
| `flow_rate` | cubic metres per hour |

All timestamps (`created_at`) are UTC, in ISO 8601 format, for example `2026-12-07T06:56:08.647194Z`.

## Endpoints

### GET /segments/

All pipeline segments with their safe operating limits, ordered by `id`.

```json
[
  {
    "id": 1,
    "name": "Segment A - Bonny Terminal",
    "pressure_min": 55.0,
    "pressure_max": 70.0,
    "temperature_min": 30.0,
    "temperature_max": 50.0,
    "flow_min": 800.0,
    "flow_max": 1200.0
  }
]
```

### GET /status/

The latest reading for every segment, ordered by segment `id`. If a segment's latest reading is more than 5 seconds old (or it has none), the server generates and saves a new one first. Calling this every 5 seconds keeps the data moving.

```json
[
  {
    "id": 1,
    "segment_id": 1,
    "pressure": 52.36,
    "temperature": 40.96,
    "flow_rate": 896.95,
    "is_anomaly": true,
    "created_at": "2026-12-07T06:56:08.647194Z"
  }
]
```

### GET /segments/{segment_id}/readings

Recent readings for one segment, **newest first**. Reverse the list if the chart draws oldest to newest.

| Query parameter | Default | Allowed |
|---|---|---|
| `limit` | 50 | 1 to 500 |

Returns the same reading shape as `/status/`.
Returns `404` with `{"detail": "Segment not found"}` for an unknown segment id.

### GET /alerts/

Recent readings flagged as anomalies, across all segments, **newest first**. Use `segment_id` with `/segments/` to show the segment's name.

| Query parameter | Default | Allowed |
|---|---|---|
| `limit` | 20 | 1 to 200 |

Returns the same reading shape as `/status/`.

## How readings are flagged

A reading has `is_anomaly: true` when any of its three values is below the segment's minimum or above its maximum. A value exactly on a limit counts as normal. The flag is saved with the reading, so it records the verdict at the time.

## Errors

| Status | When |
|---|---|
| `404` | A segment id that doesn't exist |
| `422` | A `limit` outside the allowed range |

## Not built yet

- CORS: a browser frontend cannot call the API until it is enabled
- Login and protected routes
- Deployment