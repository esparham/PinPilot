-- name: row_select
SELECT * FROM workflows WHERE id=?

-- name: list_select
SELECT * FROM workflows ORDER BY rowid DESC

-- name: enabled_published_snapshots
SELECT published_json FROM workflows WHERE enabled=1 AND published_json IS NOT NULL

-- name: create_insert
INSERT INTO workflows(id,draft_json) VALUES(?,?)

-- name: private_device_ids
SELECT id FROM devices WHERE json_extract(config_json, '$.workflow_only') = 1

-- name: cleanup_devices_begin
BEGIN IMMEDIATE

-- name: current_snapshots
SELECT draft_json FROM workflows
                                                 UNION ALL SELECT published_json FROM workflows

-- name: archived_snapshots
SELECT draft_json FROM workflow_revisions

-- name: cleanup_devices_delete
DELETE FROM devices WHERE id=?
                                        AND json_extract(config_json, '$.workflow_only') = 1 RETURNING id

-- name: archive_device_names_select
SELECT name FROM devices WHERE id=?
                                AND json_extract(config_json, '$.workflow_only') = 1

-- name: archive_device_names_update
UPDATE devices SET name=?, updated_at=CURRENT_TIMESTAMP WHERE id=?

-- name: save_begin
BEGIN IMMEDIATE

-- name: save_draft
UPDATE workflows SET draft_json=?, revision=revision+1 WHERE id=? AND revision=?

-- name: publish_begin
BEGIN IMMEDIATE

-- name: store_published_update
UPDATE workflows SET published_json=?,published_revision=?,enabled=?,
                      trigger_device_id=?,trigger_event=?,trigger_armed_at=? WHERE id=?

-- name: store_published_insert
INSERT OR REPLACE INTO workflow_revisions VALUES(?,?,?,?)

-- name: expire_revisions
DELETE FROM workflow_revisions WHERE workflow_id=? AND revision NOT IN
                                (SELECT revision FROM workflow_revisions WHERE workflow_id=? ORDER BY revision DESC LIMIT 10)
                                RETURNING draft_json

-- name: revisions_select
SELECT revision,published_at FROM workflow_revisions
                        WHERE workflow_id=? ORDER BY revision DESC

-- name: restore_revision_begin
BEGIN IMMEDIATE

-- name: revision_snapshot
SELECT draft_json FROM workflow_revisions WHERE workflow_id=? AND revision=?

-- name: restore_revision_update
UPDATE workflows SET revision=? WHERE id=?

-- name: pause_update
UPDATE workflows SET enabled=0 WHERE id=?

-- name: resume_begin
BEGIN IMMEDIATE

-- name: resume_update
UPDATE workflows SET enabled=1,trigger_armed_at=? WHERE id=?

-- name: delete_begin
BEGIN IMMEDIATE

-- name: revision_snapshots
SELECT draft_json FROM workflow_revisions WHERE workflow_id=?

-- name: delete_delete
DELETE FROM workflows WHERE id=?

-- name: runs_select
SELECT run_json FROM workflow_runs WHERE workflow_id=? ORDER BY rowid DESC LIMIT ?

-- name: triggered_select
SELECT * FROM workflows WHERE enabled=1 AND trigger_device_id=? AND trigger_event=?
                             ORDER BY rowid

-- name: dispatch_sampled_select
SELECT * FROM workflows WHERE id=? AND enabled=1 AND published_revision=?
