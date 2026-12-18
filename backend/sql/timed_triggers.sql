-- name: scheduled_select
SELECT * FROM workflows WHERE enabled=1 AND trigger_event=?

-- name: claimed_insert
INSERT INTO workflow_schedule_claims(workflow_id, revision, occurrence)
                       SELECT id,published_revision,? FROM workflows
                       WHERE id=? AND published_revision=? AND trigger_armed_at=? AND enabled=1
                       ON CONFLICT(workflow_id) DO UPDATE SET revision=excluded.revision,
                       occurrence=excluded.occurrence WHERE workflow_schedule_claims.revision != excluded.revision
                       OR workflow_schedule_claims.occurrence < excluded.occurrence

-- name: measurement_devices_select
SELECT * FROM workflows WHERE enabled=1 AND trigger_event IN (?,?)

-- name: sensor_events_select
SELECT w.*, s.armed FROM workflows w
                               LEFT JOIN workflow_threshold_states s ON s.workflow_id=w.id AND s.revision=w.published_revision
                               AND s.armed_at=w.trigger_armed_at WHERE w.enabled=1 AND w.trigger_event=?

-- name: updated_insert
INSERT INTO workflow_threshold_states(workflow_id,revision,armed_at,armed)
                           SELECT id,published_revision,trigger_armed_at,? FROM workflows
                           WHERE id=? AND published_revision=? AND trigger_armed_at=? AND enabled=1
                           ON CONFLICT(workflow_id) DO UPDATE SET revision=excluded.revision,
                           armed_at=excluded.armed_at,armed=excluded.armed
                           WHERE workflow_threshold_states.revision != excluded.revision
                           OR workflow_threshold_states.armed_at != excluded.armed_at
                           OR workflow_threshold_states.armed != excluded.armed
