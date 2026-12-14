"""SQLite setup and connection helpers for PinPilot."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "pinpilot.db"
SENSOR_SAMPLES_TABLE = """
    CREATE TABLE IF NOT EXISTS sensor_samples (
        id INTEGER PRIMARY KEY,
        device_id TEXT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
        port TEXT NOT NULL,
        bucket INTEGER,
        at REAL NOT NULL,
        value REAL NOT NULL,
        unit TEXT,
        interval_seconds INTEGER,
        json_value TEXT,
        UNIQUE(device_id, port, bucket)
    )
"""


def get_db_path() -> Path:
    return Path(os.environ.get("PINPILOT_DB_PATH", str(DEFAULT_DB_PATH))).expanduser()


def connect() -> sqlite3.Connection:
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def device_name_keys(db):
    return {row["name"].strip().lower() for row in db.execute("SELECT name FROM devices")}


def initialize_database() -> None:
    """Create the initial schema. Safe to run repeatedly."""
    with connect() as connection:
        connection.executescript(
            """
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS devices (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                kind TEXT NOT NULL,
                config_json TEXT NOT NULL DEFAULT '{}',
                state_json TEXT NOT NULL DEFAULT '{}',
                enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS workflows (
                id TEXT PRIMARY KEY,
                draft_json TEXT NOT NULL,
                revision INTEGER NOT NULL DEFAULT 1,
                published_json TEXT,
                published_revision INTEGER,
                enabled INTEGER NOT NULL DEFAULT 0,
                trigger_device_id TEXT,
                trigger_event TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_workflow_trigger
                ON workflows(trigger_device_id, trigger_event, enabled);
            CREATE TABLE IF NOT EXISTS workflow_runs (
                id TEXT PRIMARY KEY,
                workflow_id TEXT NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
                run_json TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_workflow_runs ON workflow_runs(workflow_id);
            CREATE TABLE IF NOT EXISTS workflow_schedule_claims (
                workflow_id TEXT PRIMARY KEY REFERENCES workflows(id) ON DELETE CASCADE,
                revision INTEGER NOT NULL,
                occurrence REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS workflow_threshold_states (
                workflow_id TEXT PRIMARY KEY REFERENCES workflows(id) ON DELETE CASCADE,
                revision INTEGER NOT NULL,
                armed_at REAL NOT NULL,
                armed INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS workflow_revisions (
                workflow_id TEXT NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
                revision INTEGER NOT NULL,
                published_at REAL NOT NULL,
                draft_json TEXT NOT NULL,
                PRIMARY KEY(workflow_id, revision)
            );
            CREATE TABLE IF NOT EXISTS sensor_recording (
                device_id TEXT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
                port TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1,
                interval_seconds INTEGER NOT NULL DEFAULT 60,
                use_polling_interval INTEGER NOT NULL DEFAULT 0,
                cleared_at REAL NOT NULL DEFAULT 0,
                PRIMARY KEY(device_id, port)
            );
            CREATE TABLE IF NOT EXISTS diagnostic_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                at REAL NOT NULL,
                level TEXT NOT NULL,
                logger TEXT NOT NULL,
                message TEXT NOT NULL,
                traceback TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_diagnostic_logs_at ON diagnostic_logs(at);
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS credentials (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                value BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(SENSOR_SAMPLES_TABLE)
        if "trigger_armed_at" not in {row["name"] for row in connection.execute("PRAGMA table_info(workflows)")}:
            connection.execute("ALTER TABLE workflows ADD COLUMN trigger_armed_at REAL NOT NULL DEFAULT 0")
        recording_columns = {row["name"] for row in connection.execute("PRAGMA table_info(sensor_recording)")}
        if "enabled" not in recording_columns:
            connection.execute("ALTER TABLE sensor_recording ADD COLUMN enabled INTEGER NOT NULL DEFAULT 1")
        if "interval_seconds" not in recording_columns:
            connection.execute("ALTER TABLE sensor_recording ADD COLUMN interval_seconds INTEGER NOT NULL DEFAULT 60")
        if "use_polling_interval" not in recording_columns:
            connection.execute("ALTER TABLE sensor_recording ADD COLUMN use_polling_interval INTEGER NOT NULL DEFAULT 0")
        if "cleared_at" not in recording_columns:
            connection.execute("ALTER TABLE sensor_recording ADD COLUMN cleared_at REAL NOT NULL DEFAULT 0")
        sample_columns = {row["name"] for row in connection.execute("PRAGMA table_info(sensor_samples)")}
        if "interval_seconds" not in sample_columns:
            connection.execute("ALTER TABLE sensor_samples ADD COLUMN interval_seconds INTEGER")
            # Move the old minute keys out of the way before assigning second keys.
            connection.execute("UPDATE sensor_samples SET bucket = -bucket - 1")
            connection.execute("UPDATE sensor_samples SET bucket = CAST(at AS INTEGER), interval_seconds = 60")
        if "json_value" not in sample_columns:
            connection.execute("ALTER TABLE sensor_samples ADD COLUMN json_value TEXT")
        if "id" not in sample_columns:
            connection.execute("ALTER TABLE sensor_samples RENAME TO sensor_samples_old")
            connection.execute(SENSOR_SAMPLES_TABLE)
            connection.execute("""INSERT INTO sensor_samples
                               (device_id, port, bucket, at, value, unit, interval_seconds, json_value)
                               SELECT device_id, port, bucket, at, value, unit, interval_seconds, json_value
                               FROM sensor_samples_old""")
            connection.execute("DROP TABLE sensor_samples_old")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_sensor_samples_at ON sensor_samples(at)")
        connection.execute("""CREATE INDEX IF NOT EXISTS idx_sensor_samples_port_at
                           ON sensor_samples(device_id, port, at)""")
        connection.execute("""INSERT OR IGNORE INTO workflow_revisions
                            SELECT id, published_revision, 0, published_json FROM workflows
                            WHERE published_revision IS NOT NULL AND published_json IS NOT NULL
                            AND NOT EXISTS (SELECT 1 FROM workflow_revisions WHERE workflow_id=workflows.id)""")
        migrate_http_reference(connection)
        retire_plugin_timers(connection)


def migrate_http_reference(connection: sqlite3.Connection) -> None:
    """Move the retired HTTP source's settings in place so its wiring keeps its IDs."""
    rows = connection.execute("SELECT id, config_json, state_json FROM devices WHERE kind='http_v2'").fetchall()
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
        connection.execute("UPDATE devices SET kind='http_json_source', config_json=?, state_json=? WHERE id=?",
                           (json.dumps(config), json.dumps(state), row["id"]))



if __name__ == "__main__":
    initialize_database()
    print(f"PinPilot database initialized at {get_db_path()}")


def retire_plugin_timers(connection: sqlite3.Connection) -> None:
    """Save an upgrade report and strip the old cadence from device options."""
    key = "retired_plugin_timers"
    if connection.execute("SELECT 1 FROM settings WHERE key=?", (key,)).fetchone():
        return
    defaults = {
        "http_json_source": ("request", 10), "file_reader_v2": ("read", 0),
        "system_clock": ("read", 1), "cpu_temperature": ("read", 2),
        "dht22": ("read", 2), "distance": ("read", 1), "light_sensor": ("read", 1),
        "mcp3008": ("read", 1),
    }
    report = []
    columns = {row["name"] for row in connection.execute("PRAGMA table_info(devices)")}
    name = "name" if "name" in columns else "id AS name"
    for row in connection.execute(f"SELECT id, {name}, kind, config_json FROM devices").fetchall():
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
        connection.execute("UPDATE devices SET config_json=? WHERE id=?", (json.dumps(config), row["id"]))
    connection.execute("INSERT INTO settings (key, value) VALUES (?, ?)", (key, json.dumps(report)))
