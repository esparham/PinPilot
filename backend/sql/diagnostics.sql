-- name: flush_logs_insert
INSERT INTO diagnostic_logs (at, level, logger, message, traceback) VALUES (?, ?, ?, ?, ?)

-- name: flush_logs_delete
DELETE FROM diagnostic_logs WHERE at < ?

-- name: flush_logs_delete_2
DELETE FROM diagnostic_logs WHERE id <= (
                SELECT id FROM diagnostic_logs ORDER BY id DESC LIMIT 1 OFFSET ?
            )

-- name: logs_begin
BEGIN

-- name: logs_select
SELECT id, at, level, logger, message, traceback
                             FROM diagnostic_logs WHERE at >= ? AND {id_filter}
                             ORDER BY id DESC LIMIT ?

-- name: logs_select_2
SELECT MIN(id) FROM diagnostic_logs WHERE at >= ?

-- name: before_id
id < ?

-- name: after_id
id > ?
