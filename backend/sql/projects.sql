-- name: export_project_select
SELECT * FROM devices WHERE enabled=1 ORDER BY created_at

-- name: export_project_select_2
SELECT id,draft_json,published_json FROM workflows ORDER BY rowid

-- name: import_project_insert
INSERT INTO devices(id,name,kind,config_json,state_json) VALUES(?,?,?,?,?)

-- name: import_project_insert_2
INSERT INTO workflows(id,draft_json,revision) VALUES(?,?,?)
