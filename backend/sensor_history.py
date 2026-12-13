"""Opt-in, bounded device history."""

import json
import time
from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from backend.auth import require_user
from backend.db import connect
from backend.timed_triggers import numeric

RECORD = "__record_reading"
RETENTION = 7 * 86400
DEFAULT_INTERVAL = 60
RECORD_SPEC = {"name": RECORD, "label": "Record sensor reading",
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
        db.execute("""DELETE FROM sensor_samples WHERE device_id=? AND port=?
                      AND bucket>=? AND bucket<? AND interval_seconds IS NULL""",
                   (device_id, port, bucket - bucket % 60, bucket - bucket % 60 + 60))
    db.execute("""INSERT INTO sensor_samples(device_id, port, bucket, at, value, unit, interval_seconds, json_value)
                  VALUES(?,?,?,?,?,?,?,?)
                  ON CONFLICT(device_id, port, bucket) DO UPDATE SET at=excluded.at,
                  value=excluded.value, unit=excluded.unit, json_value=excluded.json_value,
                  interval_seconds=COALESCE(excluded.interval_seconds, sensor_samples.interval_seconds)""",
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
            return [dict(row) for row in db.execute("SELECT device_id, port FROM sensor_recording WHERE enabled=1")]

    def polling_devices(self):
        with closing(connect()) as db:
            return {row[0] for row in db.execute(
                "SELECT DISTINCT device_id FROM sensor_recording WHERE enabled=1 AND use_polling_interval=1")}

    def history(self, device_id: str, port: str, hours: float = Query(24, ge=5 / 60, le=168)):
        schema = self.port(device_id, port)
        cadence = self.cadence(device_id, port, schema)
        end = time.time()
        start = end - hours * 3600
        with closing(connect()) as db, db:
            recording = db.execute("SELECT enabled, interval_seconds, use_polling_interval FROM sensor_recording WHERE device_id=? AND port=?",
                                   (device_id, port)).fetchone()
            samples = [dict(row) for row in db.execute(
                """SELECT id,at,value,unit,interval_seconds,json_value,bucket IS NULL AND interval_seconds IS NULL AS published
                   FROM sensor_samples WHERE device_id=? AND port=? AND at BETWEEN ? AND ? ORDER BY at,id""",
                (device_id, port, start, end))]
        for sample in samples:
            serialized = sample.pop("json_value")
            if serialized is not None:
                sample["value"] = json.loads(serialized)
        return {"enabled": bool(recording and recording["enabled"]),
                "interval_seconds": recording["interval_seconds"] if recording else DEFAULT_INTERVAL,
                "polling_interval_ms": cadence,
                "use_polling_interval": bool(cadence and (recording is None or recording["use_polling_interval"])),
                "mode": schema.get("history_mode", "sampled"),
                "unit": schema.get("unit"), "samples": samples, "start": start, "end": end}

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
            row = db.execute("""INSERT INTO sensor_recording(device_id, port, enabled, interval_seconds, use_polling_interval)
                                VALUES (?, ?, ?, COALESCE(?, ?), COALESCE(?, ?))
                                ON CONFLICT(device_id, port) DO UPDATE SET enabled=excluded.enabled,
                                interval_seconds=COALESCE(?, sensor_recording.interval_seconds),
                                use_polling_interval=COALESCE(?, sensor_recording.use_polling_interval)
                                RETURNING interval_seconds, use_polling_interval""",
                             (device_id, port, payload.enabled, interval, DEFAULT_INTERVAL, use_polling, bool(cadence),
                              interval, use_polling)).fetchone()
        return {"enabled": payload.enabled, "interval_seconds": row["interval_seconds"], "mode": mode,
                "polling_interval_ms": cadence, "use_polling_interval": bool(cadence and row["use_polling_interval"])}

    async def delete_readings(self, device_id: str, port: str):
        self.port(device_id, port)
        with closing(connect()) as db, db:
            db.execute("UPDATE sensor_recording SET cleared_at=? WHERE device_id=? AND port=?",
                       (time.time(), device_id, port))
            db.execute("DELETE FROM sensor_samples WHERE device_id=? AND port=?", (device_id, port))

    def publish(self, device_id, readings, now):
        try:
            outputs = self.definition(device_id).outputs
        except KeyError:
            return
        with closing(connect()) as db, db:
            # Serialize with recording changes and device removal before checking enabled ports.
            db.execute("BEGIN IMMEDIATE")
            enabled = {row["port"] for row in db.execute(
                "SELECT port FROM sensor_recording WHERE device_id=? AND enabled=1", (device_id,))}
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
                db.execute("DELETE FROM sensor_samples WHERE at<?", (now - RETENTION,))
                self.last_cleanup_minute = minute
            for row in db.execute("""SELECT r.device_id,r.port,r.interval_seconds,r.cleared_at,r.use_polling_interval
                    FROM sensor_recording r WHERE r.enabled=1 AND (r.use_polling_interval=1 OR NOT EXISTS (
                        SELECT 1 FROM sensor_samples s WHERE s.device_id=r.device_id AND s.port=r.port
                        AND s.bucket BETWEEN CAST(? - r.interval_seconds AS INTEGER) AND ?
                        AND s.at > ? - r.interval_seconds AND s.at <= ?))""", (now, int(now), now, now)):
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
                previous = db.execute("""SELECT at FROM sensor_samples
                                         WHERE device_id=? AND port=? AND interval_seconds IS NOT NULL
                                         ORDER BY at DESC LIMIT 1""", (row["device_id"], row["port"])).fetchone()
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
