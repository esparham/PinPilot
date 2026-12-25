-- name: refresh_select
SELECT published_json FROM workflows WHERE enabled=1 AND trigger_event=?

-- name: receive_select
SELECT * FROM workflows WHERE enabled=1 AND trigger_event=?
