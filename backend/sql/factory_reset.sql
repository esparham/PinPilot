-- name: disable_foreign_keys
PRAGMA foreign_keys = OFF;

-- name: secure_delete
PRAGMA secure_delete = ON;

-- name: begin
BEGIN IMMEDIATE;

-- name: tables
SELECT name FROM sqlite_schema WHERE type = 'table' AND name NOT GLOB 'sqlite_*';

-- name: clear_table
DELETE FROM {table};

-- name: reset_sequence
DELETE FROM sqlite_sequence;

-- name: checkpoint
PRAGMA wal_checkpoint(TRUNCATE);
