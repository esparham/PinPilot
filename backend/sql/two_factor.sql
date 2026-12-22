-- name: state
SELECT * FROM user_2fa WHERE user_id=?

-- name: limited
SELECT 1 FROM auth_failures WHERE subject IN (?,?) AND started_at>? AND attempts>=12 LIMIT 1

-- name: expire_failures
DELETE FROM auth_failures WHERE started_at<=?

-- name: fail
INSERT INTO auth_failures(subject,started_at,attempts) VALUES(?,?,1)
ON CONFLICT(subject) DO UPDATE SET attempts=attempts+1

-- name: clear_failures
DELETE FROM auth_failures WHERE subject IN (?,?)

-- name: pending
INSERT INTO user_2fa(user_id,pending_secret,pending_expires) VALUES(?,?,?)
ON CONFLICT(user_id) DO UPDATE SET pending_secret=excluded.pending_secret,pending_expires=excluded.pending_expires

-- name: enable
UPDATE user_2fa SET secret=pending_secret,pending_secret=NULL,pending_expires=0,last_counter=?,recovery_hashes=? WHERE user_id=?

-- name: counter
UPDATE user_2fa SET last_counter=? WHERE user_id=?

-- name: recovery
UPDATE user_2fa SET recovery_hashes=? WHERE user_id=?

-- name: disable
DELETE FROM user_2fa WHERE user_id=?

-- name: cancel_pending
UPDATE user_2fa SET pending_secret=NULL,pending_expires=0 WHERE user_id=?

-- name: revoke_sessions
DELETE FROM sessions WHERE user_id=?
