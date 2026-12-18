-- name: schema
CREATE TABLE IF NOT EXISTS records (
    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT NOT NULL UNIQUE,
    collection TEXT NOT NULL,
    value TEXT NOT NULL CHECK (json_valid(value)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    version TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS records_collection_sequence ON records(collection, sequence);

-- name: filter_clause_and
AND json_type(r.value) = 'object' AND EXISTS (SELECT 1 FROM json_each(r.value) AS j WHERE j.key = ?

-- name: filter_clause_and_2
AND CASE
           WHEN json_type(?) IN ('integer', 'real') THEN j.type IN ('integer', 'real') AND j.atom = json_extract(?, '$')
           WHEN j.type IN ('array', 'object') THEN j.type = json_type(?) AND j.value = json(?)
           ELSE j.type = json_type(?) AND j.atom IS json_extract(?, '$')
           END)

-- name: filter_clause_and_3
AND j.type = 'text' AND instr(j.atom, ?) > 0)

-- name: filter_clause_and_4
AND j.type IN ('integer', 'real') AND j.atom {operator} json_extract(?, '$'))

-- name: connect_pragma
PRAGMA journal_mode = WAL

-- name: query_records
SELECT r.* FROM records AS r WHERE collection = ?

-- name: filter_id
AND id = ?

-- name: filter_sequence
AND sequence < ?

-- name: order_records
ORDER BY sequence DESC LIMIT ?

-- name: insert_record
INSERT INTO records (id, collection, value, created_at, updated_at, version)
                   VALUES (?, ?, ?, ?, ?, ?) RETURNING *

-- name: record_identity
WHERE collection = ? AND id = ?

-- name: record_version
AND version = ?

-- name: update_record
UPDATE records SET value = ?, updated_at = ?, version = ?

-- name: return_record
RETURNING *

-- name: delete_record
DELETE FROM records

-- name: backup_pragma
PRAGMA journal_mode = DELETE

-- name: restore_pragma
PRAGMA quick_check

-- name: restore_select
SELECT id, collection, value, created_at, updated_at, version FROM records LIMIT 0

-- name: run_select
SELECT DISTINCT collection FROM records ORDER BY collection LIMIT 1000
