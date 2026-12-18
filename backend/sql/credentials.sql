-- name: resolve_credential_select
SELECT value FROM credentials WHERE id=?

-- name: list_credentials_select
SELECT id,name FROM credentials ORDER BY name

-- name: save_credential_insert
INSERT INTO credentials(id,name,value) VALUES(?,?,?)

-- name: save_credential_update
UPDATE credentials SET name=?, value=COALESCE(?,value) WHERE id=?

-- name: delete_credential_delete
DELETE FROM credentials WHERE id=?
