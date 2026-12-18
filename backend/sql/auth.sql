-- name: create_first_admin_begin
BEGIN IMMEDIATE

-- name: create_first_admin_select
SELECT 1 FROM users LIMIT 1

-- name: create_first_admin_insert
INSERT INTO users(id,username,password_hash) VALUES(?,?,?)

-- name: create_session_insert
INSERT INTO sessions(token_hash,user_id,expires_at)
               SELECT ?,id,? FROM users WHERE id=? AND password_hash=?

-- name: session_user_select
SELECT users.id,users.username FROM users JOIN sessions ON sessions.user_id=users.id WHERE users.id=? AND sessions.token_hash=? AND sessions.expires_at>=?

-- name: revoke_session_delete
DELETE FROM sessions WHERE token_hash=?
