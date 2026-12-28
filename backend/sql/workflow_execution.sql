-- name: execute_run_insert
INSERT INTO workflow_runs(id,workflow_id,run_json)
                                     SELECT ?,id,? FROM workflows WHERE id=?
                                     ON CONFLICT(id) DO UPDATE SET run_json=excluded.run_json

-- name: execute_run_delete
DELETE FROM workflow_runs WHERE workflow_id=? AND rowid NOT IN
                              (SELECT rowid FROM workflow_runs WHERE workflow_id=? ORDER BY rowid DESC LIMIT 30)

-- name: unfinished_runs
SELECT run_json FROM workflow_runs WHERE json_extract(run_json, '$.status') IN ('waiting', 'running')

-- name: update_run
UPDATE workflow_runs SET run_json=? WHERE id=?
