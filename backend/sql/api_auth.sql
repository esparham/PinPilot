-- name: auth_session_select
SELECT COUNT(*) AS n FROM users

-- name: user_select
SELECT id,username,password_hash FROM users WHERE username=?
