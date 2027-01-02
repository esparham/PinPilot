-- name: schema
CREATE TABLE IF NOT EXISTS forms (
    id TEXT PRIMARY KEY,
    revision INTEGER NOT NULL,
    draft_json TEXT NOT NULL,
    published_json TEXT,
    public_key TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS form_waits (
    workflow_id TEXT PRIMARY KEY REFERENCES workflows(id) ON DELETE CASCADE,
    checkpoint BLOB NOT NULL
);

-- name: list
SELECT * FROM forms ORDER BY rowid DESC

-- name: get
SELECT * FROM forms WHERE id=?

-- name: create
INSERT INTO forms(id,revision,draft_json) VALUES (?,1,?)

-- name: save
UPDATE forms SET draft_json=?, revision=revision+1 WHERE id=? AND revision=?

-- name: publish
UPDATE forms SET published_json=draft_json, public_key=coalesce(public_key,?), revision=revision+1
WHERE id=? AND revision=?

-- name: unpublish
UPDATE forms SET published_json=NULL, public_key=NULL, revision=revision+1 WHERE id=? AND revision=?

-- name: checkpoint_save
INSERT INTO form_waits(workflow_id,checkpoint) VALUES (?,?)
ON CONFLICT(workflow_id) DO UPDATE SET checkpoint=excluded.checkpoint

-- name: checkpoint_delete
DELETE FROM form_waits WHERE workflow_id=?

-- name: checkpoints
SELECT workflow_id,checkpoint FROM form_waits

-- name: import
INSERT INTO forms(id,revision,draft_json,published_json,public_key) VALUES (?,1,?,?,?)

-- name: has_checkpoint
SELECT 1 FROM form_waits LIMIT 1
