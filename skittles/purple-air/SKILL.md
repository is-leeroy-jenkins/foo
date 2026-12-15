---
name: purple-air
description: "Retrieve sensor lists within a geographic bounding box or individual sensor details, validate filters and field selection, and package shaped air-quality records and PM2.5 summaries."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: PURPLEAIR_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: PurpleAir
---

# purple-air

## Purpose

Retrieve sensor lists within a geographic bounding box or individual sensor details, validate filters and field selection, and package shaped air-quality records and PM2.5 summaries.

## Tools

- [`validate_bbox.py`](scripts/validate_bbox.py): Validate a northwest/southeast bounding box.
- [`normalize_fields.py`](scripts/normalize_fields.py): Normalize a sensor field selection.
- [`shape_sensor_list_rows.py`](scripts/shape_sensor_list_rows.py): Shape PurpleAir sensor list records.
- [`shape_sensor_detail_rows.py`](scripts/shape_sensor_detail_rows.py): Shape an individual sensor record.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped sensor records.
- [`fetch_sensors.py`](scripts/fetch_sensors.py): Retrieve sensors within a geographic bounding box.
- [`fetch_sensor.py`](scripts/fetch_sensor.py): Retrieve an individual PurpleAir sensor.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `PURPLEAIR_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_sensors import fetch_sensors
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
