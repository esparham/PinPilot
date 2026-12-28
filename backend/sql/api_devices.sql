-- name: create_device_select
SELECT kind,config_json FROM devices WHERE id=?

-- name: create_device_insert
INSERT INTO devices(id,name,kind,config_json,state_json) VALUES(?,?,?,?,?)

-- name: update_device_select
SELECT * FROM devices WHERE id=?

-- name: update_device_update
UPDATE devices SET name=?,kind=?,config_json=?,state_json=?,updated_at=CURRENT_TIMESTAMP WHERE id=?

-- name: delete_device_begin
BEGIN IMMEDIATE

-- name: delete_device_delete
DELETE FROM devices WHERE id=?

-- name: delete_pico_firmware
DELETE FROM settings WHERE key=?
