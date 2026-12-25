-- name: sensor_samples_table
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

-- name: enable_foreign_keys
PRAGMA foreign_keys = ON

-- name: device_name_keys_select
SELECT name FROM devices

-- name: schema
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
CREATE TABLE IF NOT EXISTS dashboards (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    layout_json TEXT NOT NULL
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
CREATE TABLE IF NOT EXISTS user_2fa (
    user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    secret BLOB,
    pending_secret BLOB,
    pending_expires INTEGER NOT NULL DEFAULT 0,
    last_counter INTEGER NOT NULL DEFAULT -1,
    recovery_hashes TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS auth_failures (
    subject TEXT PRIMARY KEY,
    started_at INTEGER NOT NULL,
    attempts INTEGER NOT NULL
);

-- name: begin_upgrade
BEGIN IMMEDIATE

-- name: workflow_columns
PRAGMA table_info(workflows)

-- name: add_trigger_armed_at
ALTER TABLE workflows ADD COLUMN trigger_armed_at REAL NOT NULL DEFAULT 0

-- name: recording_columns
PRAGMA table_info(sensor_recording)

-- name: add_recording_enabled
ALTER TABLE sensor_recording ADD COLUMN enabled INTEGER NOT NULL DEFAULT 1

-- name: add_recording_interval
ALTER TABLE sensor_recording ADD COLUMN interval_seconds INTEGER NOT NULL DEFAULT 60

-- name: add_recording_polling
ALTER TABLE sensor_recording ADD COLUMN use_polling_interval INTEGER NOT NULL DEFAULT 0

-- name: add_recording_cleared_at
ALTER TABLE sensor_recording ADD COLUMN cleared_at REAL NOT NULL DEFAULT 0

-- name: sample_columns
PRAGMA table_info(sensor_samples)

-- name: add_sample_interval
ALTER TABLE sensor_samples ADD COLUMN interval_seconds INTEGER

-- name: reserve_sample_buckets
UPDATE sensor_samples SET bucket = -bucket - 1

-- name: convert_sample_buckets
UPDATE sensor_samples SET bucket = CAST(at AS INTEGER), interval_seconds = 60

-- name: add_sample_json
ALTER TABLE sensor_samples ADD COLUMN json_value TEXT

-- name: rename_old_samples
ALTER TABLE sensor_samples RENAME TO sensor_samples_old

-- name: copy_old_samples
INSERT INTO sensor_samples
                               (device_id, port, bucket, at, value, unit, interval_seconds, json_value)
                               SELECT device_id, port, bucket, at, value, unit, interval_seconds, json_value
                               FROM sensor_samples_old

-- name: drop_old_samples
DROP TABLE sensor_samples_old

-- name: index_sample_time
CREATE INDEX IF NOT EXISTS idx_sensor_samples_at ON sensor_samples(at)

-- name: index_sample_port_time
CREATE INDEX IF NOT EXISTS idx_sensor_samples_port_at
                           ON sensor_samples(device_id, port, at)

-- name: backfill_revisions
INSERT OR IGNORE INTO workflow_revisions
                            SELECT id, published_revision, 0, published_json FROM workflows
                            WHERE published_revision IS NOT NULL AND published_json IS NOT NULL
                            AND NOT EXISTS (SELECT 1 FROM workflow_revisions WHERE workflow_id=workflows.id)

-- name: migrate_http_reference_select
SELECT id, config_json, state_json FROM devices WHERE kind='http_v2'

-- name: migrate_http_reference_update
UPDATE devices SET kind='http_json_source', config_json=?, state_json=? WHERE id=?

-- name: timer_retirement_report
SELECT 1 FROM settings WHERE key=?

-- name: device_columns
PRAGMA table_info(devices)

-- name: devices_with_options
SELECT id, name, kind, config_json FROM devices

-- name: save_device_options
UPDATE devices SET config_json=? WHERE id=?

-- name: save_timer_retirement_report
INSERT INTO settings (key, value) VALUES (?, ?)

-- name: devices_with_legacy_options
SELECT id, id AS name, kind, config_json FROM devices
