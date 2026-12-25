-- name: execute_run_insert
INSERT INTO workflow_runs(id,workflow_id,run_json)
                                     SELECT ?,id,? FROM workflows WHERE id=?

-- name: execute_run_delete
DELETE FROM workflow_runs WHERE workflow_id=? AND rowid NOT IN
                              (SELECT rowid FROM workflow_runs WHERE workflow_id=? ORDER BY rowid DESC LIMIT 30)
