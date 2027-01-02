"""SQLite setup and connection helpers for PinPilot."""

from __future__ import annotations

from backend.sql import statement

import json
import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "pinpilot.db"
SENSOR_SAMPLES_TABLE = statement("db.sensor_samples_table")


def get_db_path() -> Path:
    return Path(os.environ.get("PINPILOT_DB_PATH", str(DEFAULT_DB_PATH))).expanduser()


def connect() -> sqlite3.Connection:
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute(statement("db.enable_foreign_keys"))
    return connection


def device_name_keys(db):
    return {row["name"].strip().lower() for row in db.execute(statement("db.device_name_keys_select"))}


def initialize_database() -> None:
    """Create the initial schema. Safe to run repeatedly."""
    with connect() as connection:
        connection.executescript(statement("db.schema"))
        connection.executescript(statement("state_machines.schema"))
        connection.executescript(statement("forms.schema"))
        connection.execute(statement("db.begin_upgrade"))
        connection.execute(SENSOR_SAMPLES_TABLE)
        if "trigger_armed_at" not in {row["name"] for row in connection.execute(statement("db.workflow_columns"))}:
            connection.execute(statement("db.add_trigger_armed_at"))
        recording_columns = {row["name"] for row in connection.execute(statement("db.recording_columns"))}
        if "enabled" not in recording_columns:
            connection.execute(statement("db.add_recording_enabled"))
        if "interval_seconds" not in recording_columns:
            connection.execute(statement("db.add_recording_interval"))
        if "use_polling_interval" not in recording_columns:
            connection.execute(statement("db.add_recording_polling"))
        if "cleared_at" not in recording_columns:
            connection.execute(statement("db.add_recording_cleared_at"))
        sample_columns = {row["name"] for row in connection.execute(statement("db.sample_columns"))}
        if "interval_seconds" not in sample_columns:
            connection.execute(statement("db.add_sample_interval"))
            # Move the old minute keys out of the way before assigning second keys.
            connection.execute(statement("db.reserve_sample_buckets"))
            connection.execute(statement("db.convert_sample_buckets"))
        if "json_value" not in sample_columns:
            connection.execute(statement("db.add_sample_json"))
        if "id" not in sample_columns:
            connection.execute(statement("db.rename_old_samples"))
            connection.execute(SENSOR_SAMPLES_TABLE)
            connection.execute(statement("db.copy_old_samples"))
            connection.execute(statement("db.drop_old_samples"))
        connection.execute(statement("db.index_sample_time"))
        connection.execute(statement("db.index_sample_port_time"))
        connection.execute(statement("db.backfill_revisions"))
        migrate_http_reference(connection)
        retire_plugin_timers(connection)


def migrate_http_reference(connection: sqlite3.Connection) -> None:
    """Move the retired HTTP source's settings in place so its wiring keeps its IDs."""
    rows = connection.execute(statement("db.migrate_http_reference_select")).fetchall()
    for row in rows:
        config = json.loads(row["config_json"])
        old = config.get("options", {})
        config["options"] = {
            "url": old.get("url", ""),
            "method": old.get("method", "GET"),
            "auth_type": "bearer" if old.get("token") else "none",
            "token": old.get("token", ""),
            "headers_json": json.dumps({name: str(value) for name, value in old.get("headers", {}).items()}),
            "query_json": json.dumps(old.get("query", {})),
            "body_format": "text",
            "body_json": old.get("body", ""),
            "timeout_seconds": old.get("timeout", 5),
            "interval_seconds": old.get("poll_interval_ms", 0) / 1000,
            "fields": old.get("mapping", []),
            "_reference_response": True,
        }
        state = json.loads(row["state_json"] or "{}")
        state.pop("definition", None)
        state.pop("configured_outputs", None)
        connection.execute(statement("db.migrate_http_reference_update"),
                           (json.dumps(config), json.dumps(state), row["id"]))





def retire_plugin_timers(connection: sqlite3.Connection) -> None:
    """Save an upgrade report and strip the old cadence from device options."""
    key = "retired_plugin_timers"
    if connection.execute(statement("db.timer_retirement_report"), (key,)).fetchone():
        return
    defaults = {
        "http_json_source": ("request", 10), "file_reader_v2": ("read", 0),
        "system_clock": ("read", 1), "cpu_temperature": ("read", 2),
        "dht22": ("read", 2), "distance": ("read", 1), "light_sensor": ("read", 1),
        "mcp3008": ("read", 1),
    }
    report = []
    columns = {row["name"] for row in connection.execute(statement("db.device_columns"))}
    query = "db.devices_with_options" if "name" in columns else "db.devices_with_legacy_options"
    for row in connection.execute(statement(query)).fetchall():
        if row["kind"] not in defaults:
            continue
        action, interval = defaults[row["kind"]]
        config = json.loads(row["config_json"])
        options = config.get("options", {})
        if row["kind"] == "http_json_source":
            interval = options.pop("interval_seconds", interval)
        elif row["kind"] == "file_reader_v2":
            interval = options.pop("poll_interval_ms", 0)
        try:
            interval = float(interval) / (1000 if row["kind"] == "file_reader_v2" else 1)
        except (ValueError, TypeError):
            interval = 0
        if interval > 0:
            report.append({"id": row["id"], "name": row["name"], "interval_seconds": interval, "action": action})
        connection.execute(statement("db.save_device_options"), (json.dumps(config), row["id"]))
    connection.execute(statement("db.save_timer_retirement_report"), (key, json.dumps(report)))


if __name__ == "__main__":
    initialize_database()
    print(f"PinPilot database initialized at {get_db_path()}")
