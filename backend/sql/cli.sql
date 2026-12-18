-- name: run_admin_select
SELECT username FROM users ORDER BY username

-- name: run_admin_select_2
SELECT id, username FROM users LIMIT 2

-- name: user_select
SELECT id, username FROM users WHERE username=?

-- name: run_admin_update
UPDATE users SET password_hash=? WHERE id=?

-- name: run_admin_delete
DELETE FROM sessions WHERE user_id=?
