"""Opt-in, bounded device history."""

from backend.sql import statement

import json
import math
import time
from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from backend.security.auth import require_user
from backend.storage.db import connect
from backend.automation.timed_triggers import numeric

RECORD = "__record_reading"
RETENTION = 7 * 86400
DEFAULT_INTERVAL = 60
CHART_BUCKETS = 240
CHART_CAPACITY = (CHART_BUCKETS + 1) * 4
RECORD_SPEC = {"name": RECORD, "label": "Record numeric output",
               "parameters": [{"name": "port", "label": "Numeric port", "type": "text"}],
               "result": [{"name": "value", "type": "number"}]}


def numeric_ports(definition):
    return {item["name"]: item for item in definition.outputs if item.get("type") in {"number", "integer"}}


def polling_interval(actions, port):
    for action in actions:
        interval = action.get("sample_interval_ms")
        result = action.get("result")
        if interval and (not result or any(field["name"] == port for field in result)):
            return max(interval, 200)
    return None


def store_sample(db, device_id, port, value, unit, now, interval_seconds=None, *, published=False, polling=False):
    bucket = None if published or polling else int(now)
    if numeric(value):
        number, serialized = value, None
    else:
        try:
            serialized = json.dumps(value, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            return
        number = 0  # Existing databases require a non-null numeric column.
    if bucket is not None and interval_seconds is None:
        # Workflow actions keep one reading per minute alongside periodic samples.
        db.execute(statement("sensor_history.store_sample_delete"),
                   (device_id, port, bucket - bucket % 60, bucket - bucket % 60 + 60))
    db.execute(statement("sensor_history.store_sample_insert"),
               (device_id, port, bucket, now, number, unit, interval_seconds, serialized))


class Recording(BaseModel):
    enabled: bool
    interval_seconds: int | None = Field(default=None, ge=1, le=3600, strict=True)
    use_polling_interval: bool | None = None


class SensorHistory:
    def __init__(self, definition, describe):
        self.definition = definition
        self.describe = describe
        self.last_cleanup_minute = None
        self.router = APIRouter(prefix="/api/sensors", dependencies=[Depends(require_user)])
        self.router.add_api_route("/recordings", self.recordings, methods=["GET"])
        self.router.add_api_route("/{device_id}/{port}/history", self.history, methods=["GET"])
        self.router.add_api_route("/{device_id}/{port}/history", self.configure, methods=["PUT"])
        self.router.add_api_route("/{device_id}/{port}/history", self.delete_readings, methods=["DELETE"], status_code=204)

    def port(self, device_id, port):
        try:
            return {item["name"]: item for item in self.definition(device_id).outputs}[port]
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="Device output unavailable") from exc

    def recordings(self):
        with closing(connect()) as db:
            return [dict(row) for row in db.execute(statement("sensor_history.recordings_select"))]

    def sampling_intervals(self, devices):
        by_id = {device["id"]: device for device in devices}
        intervals = {}
        with closing(connect()) as db:
            for row in db.execute(statement("sensor_history.sampling_intervals_select")):
                device_id, port = row["device_id"], row["port"]
                device = by_id.get(device_id)
                if device is None or not any(
                    schema["name"] == port and schema.get("history_mode", "sampled") == "sampled"
                    for schema in device["configured_outputs"]
                ):
                    continue
                # Zero requests the fastest cadence allowed by the measurement action.
                interval = 0 if row["use_polling_interval"] else row["interval_seconds"]
                intervals[device_id] = min(intervals.get(device_id, interval), interval)
        return intervals

    def history(self, device_id: str, port: str, hours: float = Query(24, ge=5 / 60, le=168),
                since: float | None = Query(None, ge=0, allow_inf_nan=False),
                known: str = Query("", max_length=1500),
                chart_bucket_seconds: float | None = Query(None, ge=0, allow_inf_nan=False),
                end_at: float | None = Query(None, ge=0, allow_inf_nan=False),
                before_at: float | None = Query(None, ge=0, allow_inf_nan=False),
                before_id: int | None = Query(None, ge=1, le=2**63 - 1)):
        schema = self.port(device_id, port)
        cadence = self.cadence(device_id, port, schema)
        if (before_at is None) != (before_id is None):
            raise HTTPException(422, "A reading cursor requires both timestamp and ID")
        # SQLite can reuse a row ID after deletion and update a sampled bucket in place.
        # Pair the ID with its observation time when identifying cached raw values.
        try:
            tokens = known.split(",") if known else []
            if len(tokens) > 25:
                raise ValueError
            cached = {(int(row_id), float(at)) for row_id, at in (token.split("@") for token in tokens)}
        except ValueError as exc:
            raise HTTPException(422, "Invalid cached reading list") from exc
        now = time.time()
        end = min(end_at, now) if end_at is not None else now
        start = max(now - RETENTION, end - hours * 3600)
        with closing(connect()) as db, db:
            db.execute("BEGIN")
            recording = db.execute(statement("sensor_history.history_select"),
                                   (device_id, port)).fetchone()
            if recording and since is not None and recording["cleared_at"] >= since:
                since = None
            params = {"device": device_id, "port": port, "start": start, "end": end,
                      "before_at": before_at if before_at is not None else end + 1,
                      "before_id": before_id or 0}
            rows = db.execute(statement("sensor_history.raw_page"), params).fetchall()
            page = list(reversed(rows[:25]))
            ids = [row["id"] for row in page if since is None or (row["id"], row["at"]) not in cached]
            samples = [dict(row) for row in db.execute(statement("sensor_history.page_values"), (json.dumps(ids),))]
            chart, chart_start, width = [], start, 0
            if before_at is None and schema.get("type") in {"number", "integer"}:
                chart, chart_start, width = self.chart(db, params, since, chart_bucket_seconds)
        for sample in samples:
            serialized = sample.pop("json_value")
            if serialized is not None:
                sample["value"] = json.loads(serialized)
        return {"enabled": bool(recording and recording["enabled"]),
                "interval_seconds": recording["interval_seconds"] if recording else DEFAULT_INTERVAL,
                "polling_interval_ms": cadence,
                "use_polling_interval": bool(cadence and (recording is None or recording["use_polling_interval"])),
                "mode": schema.get("history_mode", "sampled"),
                "unit": schema.get("unit"), "samples": samples, "start": start, "end": end,
                "sample_ids": [row["id"] for row in page], "has_older": len(rows) > 25,
                "cleared_at": recording["cleared_at"] if recording else 0,
                "chart": chart, "chart_start": chart_start, "chart_bucket_seconds": width}

    def chart(self, db, params, since, previous_width):
        params = {**params, "capacity": CHART_CAPACITY}
        coverage = db.execute(statement("sensor_history.chart_resolution"), params).fetchone()
        start, end = params["start"], params["end"]
        width = 0
        if coverage["dense"]:
            # Size buckets from the occupied span. Powers of two keep bucket edges
            # stable across refreshes and exactly representable for subsecond data.
            target_width = (coverage["last_at"] - coverage["first_at"]) / CHART_BUCKETS
            width = 2 ** math.ceil(math.log2(max(1 / 1024, target_width)))
        # Revisit the open bucket and any workflow reading replaced in the last minute.
        tail = start if since is None or previous_width != width else max(start, min(since, end) - 60)
        if not width:
            rows = db.execute(statement("sensor_history.chart_raw"), {**params, "start": tail})
            return [dict(row) for row in rows], tail, width

        first = math.floor(max(tail, coverage["first_at"]) / width) * width
        chart_start = max(start, math.floor(tail / width) * width)
        last = coverage["last_at"]
        if first > last:
            return [], chart_start, width
        rows = db.execute(statement("sensor_history.chart"),
                          {**params, "start": max(start, first), "end": last, "first": first, "width": width})
        return [dict(row) for row in rows], chart_start, width

    def cadence(self, device_id, port, schema):
        if schema.get("history_mode", "sampled") == "sampled":
            return polling_interval(self.definition(device_id).actions, port)
        return None

    def configure(self, device_id: str, port: str, payload: Recording):
        schema = self.port(device_id, port)
        mode = schema.get("history_mode", "sampled")
        cadence = self.cadence(device_id, port, schema)
        if payload.use_polling_interval and cadence is None:
            raise HTTPException(status_code=422, detail="This output has no polling interval")
        interval = payload.interval_seconds if mode == "sampled" else None
        use_polling = payload.use_polling_interval
        if use_polling is None and interval is not None:
            use_polling = False
        with closing(connect()) as db, db:
            row = db.execute(statement("sensor_history.configure_insert"),
                             (device_id, port, payload.enabled, interval, DEFAULT_INTERVAL, use_polling, bool(cadence),
                              interval, use_polling)).fetchone()
        return {"enabled": payload.enabled, "interval_seconds": row["interval_seconds"], "mode": mode,
                "polling_interval_ms": cadence, "use_polling_interval": bool(cadence and row["use_polling_interval"])}

    async def delete_readings(self, device_id: str, port: str):
        schema = self.port(device_id, port)
        cadence = self.cadence(device_id, port, schema)
        with closing(connect()) as db, db:
            db.execute(statement("sensor_history.delete_readings_update"),
                       (device_id, port, bool(cadence), time.time()))
            db.execute(statement("sensor_history.delete_readings_delete"), (device_id, port))

    def publish(self, device_id, readings, now):
        try:
            outputs = self.definition(device_id).outputs
        except KeyError:
            return
        with closing(connect()) as db, db:
            # Serialize with recording changes and device removal before checking enabled ports.
            db.execute(statement("sensor_history.publish_begin"))
            enabled = {row["port"] for row in db.execute(
                statement("sensor_history.publish_select"), (device_id,))}
            for schema in outputs:
                port = schema["name"]
                if port in enabled and port in readings and schema.get("history_mode") == "published":
                    store_sample(db, device_id, port, readings[port], schema.get("unit"), now, published=True)

    def poll(self, devices, now):
        minute = int(now // 60)
        tick = time.monotonic()
        by_id = {}
        for device in devices:
            reading_at = device.get("reading_at", tick)
            if device.get("sensor_error") or not device.get("available", True) or reading_at is None:
                continue
            # A cached port should be recorded with the time it was observed.
            observed_at = device.get("last_read_at", now - (tick - reading_at))
            if observed_at is not None and tick - reading_at <= 2.5:
                by_id[device["id"]] = (device, observed_at)
        if not by_id and self.last_cleanup_minute == minute:
            return
        with closing(connect()) as db, db:
            if self.last_cleanup_minute != minute:
                db.execute(statement("sensor_history.poll_delete"), (now - RETENTION,))
                self.last_cleanup_minute = minute
            for row in db.execute(statement("sensor_history.poll_select"), (now, int(now), now, now)):
                entry = by_id.get(row["device_id"])
                if entry is None:
                    continue
                device, observed_at = entry
                if observed_at <= row["cleared_at"]:
                    continue
                value = (device.get("ports") or {}).get(row["port"])
                schema = next((item for item in device.get("configured_outputs", []) if item["name"] == row["port"]), None)
                if schema and schema.get("history_mode") == "published":
                    continue
                cadence = None
                if row["use_polling_interval"]:
                    cadence = polling_interval(device.get("definition", {}).get("actions", []), row["port"])
                interval = cadence / 1000 if cadence else row["interval_seconds"]
                previous = db.execute(statement("sensor_history.previous_select"), (row["device_id"], row["port"])).fetchone()
                if previous is not None:
                    elapsed = observed_at - previous["at"]
                    # Polling already sets the read rate. Only discard repeats of the same observation.
                    if elapsed <= 0 or (cadence is None and elapsed < interval):
                        continue
                if value is not None and (schema is not None or numeric(value)):
                    if schema and schema.get("type") in {"number", "integer"} and not numeric(value):
                        continue
                    schema = schema or {}
                    store_sample(db, row["device_id"], row["port"], value, schema.get("unit"),
                                 observed_at, interval, polling=cadence is not None)

    def record(self, device_id, port, draft):
        if not isinstance(port, str):
            raise ValueError("Select a numeric device port")
        schema = self.port(device_id, port)
        if schema.get("type") not in {"number", "integer"}:
            raise ValueError("Select a numeric device port")
        device = self.describe(device_id)
        value = (device.get("ports") or {}).get(port)
        if not numeric(value) or device.get("sensor_error") or not device.get("available", True):
            raise ValueError("This port has no current numeric reading")
        if not draft:
            with closing(connect()) as db, db:
                store_sample(db, device_id, port, value, schema.get("unit"), time.time())
        return {"result": {"value": value}, "state": {}}
