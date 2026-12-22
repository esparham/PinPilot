-- name: schema
CREATE TABLE IF NOT EXISTS state_machines (
    id TEXT PRIMARY KEY,
    draft_json TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1,
    published_json TEXT,
    published_revision INTEGER,
    status TEXT NOT NULL DEFAULT 'draft',
    current_state TEXT,
    entered_at REAL,
    generation INTEGER NOT NULL DEFAULT 0,
    consumed_json TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS state_machine_history (
    id TEXT PRIMARY KEY,
    machine_id TEXT NOT NULL REFERENCES state_machines(id) ON DELETE CASCADE,
    started_at REAL NOT NULL,
    status TEXT NOT NULL,
    history_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS state_machine_history_machine ON state_machine_history(machine_id, started_at);
CREATE TABLE IF NOT EXISTS state_machine_revisions (
    machine_id TEXT NOT NULL REFERENCES state_machines(id) ON DELETE CASCADE,
    revision INTEGER NOT NULL,
    published_at REAL NOT NULL,
    draft_json TEXT NOT NULL,
    PRIMARY KEY(machine_id, revision)
);
-- name: begin_write
BEGIN IMMEDIATE
-- name: list
SELECT * FROM state_machines ORDER BY id
-- name: running
SELECT * FROM state_machines WHERE status = 'running' AND published_json IS NOT NULL
-- name: row
SELECT * FROM state_machines WHERE id = ?
-- name: create
INSERT INTO state_machines(id, draft_json) VALUES (?, ?)
-- name: save
UPDATE state_machines SET draft_json = ?, revision = revision + 1 WHERE id = ? AND revision = ?
-- name: publish
UPDATE state_machines SET published_json = ?, published_revision = ?, status = ? WHERE id = ?
-- name: revision
INSERT OR REPLACE INTO state_machine_revisions VALUES (?, ?, ?, ?)
-- name: expire_revisions
DELETE FROM state_machine_revisions WHERE machine_id = ? AND revision NOT IN
    (SELECT revision FROM state_machine_revisions WHERE machine_id = ? ORDER BY revision DESC LIMIT 10)
-- name: archived
SELECT draft_json FROM state_machine_revisions
-- name: revisions
SELECT * FROM state_machine_revisions WHERE machine_id = ? ORDER BY revision DESC
-- name: status
UPDATE state_machines SET status = ? WHERE id = ?
-- name: commit
UPDATE state_machines SET current_state = ?, entered_at = ?, generation = generation + 1, consumed_json = '[]', status = 'running' WHERE id = ?
-- name: consume
UPDATE state_machines SET consumed_json = ? WHERE id = ?
-- name: delete
DELETE FROM state_machines WHERE id = ?
-- name: attempt
INSERT INTO state_machine_history VALUES (?, ?, ?, ?, ?)
-- name: update_attempt
UPDATE state_machine_history SET status = ?, history_json = ? WHERE id = ?
-- name: history
SELECT history_json FROM state_machine_history WHERE machine_id = ? ORDER BY started_at DESC LIMIT 200
-- name: unfinished
SELECT machine_id, history_json FROM state_machine_history WHERE status = 'running'
-- name: prune
DELETE FROM state_machine_history WHERE machine_id = ? AND status != 'running' AND id NOT IN
    (SELECT id FROM state_machine_history WHERE machine_id = ? ORDER BY started_at DESC LIMIT 200)
