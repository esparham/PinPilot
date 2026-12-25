-- name: stored_devices_select
SELECT * FROM devices WHERE enabled=1 ORDER BY created_at

-- name: get_setting_select
SELECT value FROM settings WHERE key=?

-- name: set_setting_insert
INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value
