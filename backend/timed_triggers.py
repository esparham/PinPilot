"""Time and numeric-port triggers for published workflows."""

import json
import math
import re
import time
from calendar import monthrange
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from sys import float_info
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from backend.db import connect
from backend.plugins.base import SAMPLED_READING

SCHEDULE = "__schedule"
THRESHOLD = "__threshold"


INTERVAL_UNITS = {"seconds": 1, "minutes": 60, "hours": 3600}
MAX_INTERVAL_SECONDS = 7 * 24 * 60 * 60


def interval_seconds(config):
    amount = config.get("amount", config.get("minutes"))
    unit = config.get("unit", "minutes")
    multiplier = INTERVAL_UNITS.get(unit) if isinstance(unit, str) else None
    if type(amount) is int and multiplier and 1 <= amount <= MAX_INTERVAL_SECONDS // multiplier:
        return amount * multiplier
    raise ValueError("Enter a whole-number interval between one second and seven days")


def validate_schedule(config):
    mode = config.get("mode")
    if mode == "interval":
        interval_seconds(config)
        return
    if mode in ("daily", "weekly", "monthly"):
        weekday = config.get("weekday")
        if mode == "weekly" and (type(weekday) is not int or not 0 <= weekday <= 6):
            raise ValueError("Select a day of the week")
        day = config.get("day")
        if mode == "monthly" and (type(day) is not int or not 1 <= day <= 31):
            raise ValueError("Select a day of the month from 1 to 31")
        at = config.get("at")
        zone = config.get("timezone")
        if isinstance(at, str) and re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", at) and isinstance(zone, str):
            try:
                ZoneInfo(zone)
                return
            except (ValueError, ZoneInfoNotFoundError):
                pass
    raise ValueError("Select an interval or enter a local time and IANA timezone for a calendar schedule")


def next_occurrence(config, after):
    if config["mode"] == "interval":
        seconds = interval_seconds(config)
        return (math.floor(after / seconds) + 1) * seconds
    zone = ZoneInfo(config["timezone"])
    current = datetime.fromtimestamp(after, zone)
    hour, minute = map(int, config["at"].split(":"))
    for day in schedule_dates(config, current.date()):
        candidate = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone)
        stamp = candidate.timestamp()
        if stamp > after and datetime.fromtimestamp(stamp, zone) == candidate:
            return stamp
    raise ValueError("Could not find the next scheduled run")


def schedule_dates(config, current):
    if config["mode"] == "monthly":
        day = config["day"]
        for offset in range(12):
            year_delta, month_index = divmod(current.month - 1 + offset, 12)
            year, month = current.year + year_delta, month_index + 1
            if day <= monthrange(year, month)[1]:
                yield date(year, month, day)
        return
    weekly = config["mode"] == "weekly"
    stride = 7 if weekly else 1
    offset = (config["weekday"] - current.weekday()) % 7 if weekly else 0
    for attempt in range(4):
        yield current + timedelta(days=offset + attempt * stride)


def numeric(value):
    return type(value) in (int, float) and -float_info.max <= value <= float_info.max


def validate_threshold(config):
    cadence = config.get("sample_seconds", 1)
    if not numeric(cadence) or not 1 <= cadence <= 3600:
        raise ValueError("Choose a sampling interval from 1 to 3600 seconds")
    value, reset = config.get("value"), config.get("reset")
    duration = config.get("seconds")
    if not isinstance(config.get("port"), str) or not config["port"]:
        raise ValueError("Select a numeric device port")
    if not numeric(value) or not numeric(reset) or not numeric(duration) or not 0 <= duration <= 86400:
        raise ValueError("Enter finite threshold and reset values and a duration from 0 to 86400 seconds")
    if not ((config.get("direction") == "above" and reset < value)
            or (config.get("direction") == "below" and reset > value)):
        raise ValueError("The reset value must be on the other side of the threshold")


def trigger_config(row):
    return next(step["inputs"] for step in json.loads(row["published_json"])["steps"] if step["kind"] == "trigger")


class TimedTriggers:
    def __init__(self):
        self.last_tick = time.time()
        self.thresholds = {}

    def scheduled(self, now):
        ready = []
        with closing(connect()) as db, db:
            rows = db.execute("SELECT * FROM workflows WHERE enabled=1 AND trigger_event=?", (SCHEDULE,)).fetchall()
            for row in rows:
                stamp = next_occurrence(trigger_config(row), max(self.last_tick, row["trigger_armed_at"]))
                if stamp > now:
                    continue
                claimed = db.execute(
                    """INSERT INTO workflow_schedule_claims(workflow_id, revision, occurrence)
                       SELECT id,published_revision,? FROM workflows
                       WHERE id=? AND published_revision=? AND trigger_armed_at=? AND enabled=1
                       ON CONFLICT(workflow_id) DO UPDATE SET revision=excluded.revision,
                       occurrence=excluded.occurrence WHERE workflow_schedule_claims.revision != excluded.revision
                       OR workflow_schedule_claims.occurrence < excluded.occurrence""",
                    (stamp, row["id"], row["published_revision"], row["trigger_armed_at"]))
                if claimed.rowcount:
                    ready.append((row, {"scheduled_at": datetime.fromtimestamp(stamp, timezone.utc).isoformat()}))
        self.last_tick = max(self.last_tick, now)
        return ready

    def measurement_devices(self):
        cadence = {}
        sampled = set()
        with closing(connect()) as db:
            for row in db.execute("SELECT * FROM workflows WHERE enabled=1 AND trigger_event IN (?,?)", (THRESHOLD, SAMPLED_READING)):
                ident = row["trigger_device_id"]
                if row["trigger_event"] == SAMPLED_READING:
                    sampled.add(ident)
                    continue
                seconds = trigger_config(row).get("sample_seconds", 1)
                cadence[ident] = min(cadence.get(ident, seconds), seconds)
        return cadence, sampled

    def sensor_events(self, devices, monotonic):
        if not devices:
            return []
        by_id = {device["id"]: device for device in devices}
        ready = []
        active = set()
        with closing(connect()) as db, db:
            rows = db.execute("""SELECT w.*, s.armed FROM workflows w
                               LEFT JOIN workflow_threshold_states s ON s.workflow_id=w.id AND s.revision=w.published_revision
                               AND s.armed_at=w.trigger_armed_at WHERE w.enabled=1 AND w.trigger_event=?""", (THRESHOLD,)).fetchall()
            for row in rows:
                key = (row["id"], row["published_revision"], row["trigger_armed_at"])
                active.add(key)
                device = by_id.get(row["trigger_device_id"])
                started, last, armed = self.thresholds.get(key, (None, None, row["armed"] != 0))
                if device is None:
                    self.thresholds[key] = (None, None, armed)
                    continue
                config = trigger_config(row)
                value = (device.get("ports") or {}).get(config["port"])
                cadence = device.get("threshold_cadence", (device.get("poll_interval_ms") or 1000) / 1000)
                max_gap = 2.5 * cadence
                observed = device.get("reading_at", monotonic)
                if (device.get("sensor_error") or not device.get("available", True) or not numeric(value)
                        or observed is None or monotonic - observed > max_gap):
                    self.thresholds[key] = (None, None, armed)
                    continue
                if last == observed:
                    continue
                if last is not None and observed - last > max_gap:
                    started = None
                above = config["direction"] == "above"
                crossed = value > config["value"] if above else value < config["value"]
                reset = value <= config["reset"] if above else value >= config["reset"]
                was_armed = armed
                fired = False
                if not crossed or not armed:
                    started = None
                    armed = armed or reset
                else:
                    started = observed if started is None else started
                    fired = observed - started >= config["seconds"]
                    armed = not fired
                if armed != was_armed:
                    updated = db.execute(
                        """INSERT INTO workflow_threshold_states(workflow_id,revision,armed_at,armed)
                           SELECT id,published_revision,trigger_armed_at,? FROM workflows
                           WHERE id=? AND published_revision=? AND trigger_armed_at=? AND enabled=1
                           ON CONFLICT(workflow_id) DO UPDATE SET revision=excluded.revision,
                           armed_at=excluded.armed_at,armed=excluded.armed
                           WHERE workflow_threshold_states.revision != excluded.revision
                           OR workflow_threshold_states.armed_at != excluded.armed_at
                           OR workflow_threshold_states.armed != excluded.armed""", (armed, *key))
                    if fired and updated.rowcount:
                        port = next((item for item in device.get("configured_outputs", []) if item["name"] == config["port"]), {})
                        ready.append((row, {"value": value, "port": config["port"], "unit": port.get("unit"),
                                            "threshold": config["value"]}))
                self.thresholds[key] = (started, observed, armed)
        self.thresholds = {key: state for key, state in self.thresholds.items() if key in active}
        return ready
