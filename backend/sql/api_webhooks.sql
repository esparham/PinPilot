-- name: webhook_credentials_select
SELECT trigger_event FROM workflows WHERE id=?

-- name: receive_webhook_select
SELECT * FROM workflows WHERE id=? AND enabled=1 AND trigger_event=?
