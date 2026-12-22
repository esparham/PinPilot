-- name: list
SELECT id, layout_json FROM dashboards WHERE user_id = ? ORDER BY rowid

-- name: create
INSERT INTO dashboards (id, user_id, layout_json) VALUES (?, ?, ?)

-- name: update
UPDATE dashboards SET layout_json = ? WHERE id = ? AND user_id = ?

-- name: delete
DELETE FROM dashboards WHERE id = ? AND user_id = ?
