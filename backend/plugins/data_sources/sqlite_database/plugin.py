"""Named SQLite databases for workflow and manually entered JSON records."""

from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
from tempfile import NamedTemporaryFile
from threading import Lock
from time import monotonic
from uuid import uuid4

from backend.db import get_db_path
from backend.plugins.sdk import draft_action

KEY = re.compile(r"[a-z0-9][a-z0-9_-]{0,62}")
BACKUP = re.compile(r"\d{8}T\d{12}Z-[a-f0-9]{8}\.sqlite3")
SCHEMA = """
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
"""
MAX_VALUE = 64_000
MAX_PAGE = 180_000
KEEP_BACKUPS = 7
# Different instances can point to the same storage key. Serialize the safety
# snapshot and restore with every other operation on that database.
locks = {}
locks_guard = Lock()


def checked_key(value, label):
    if not KEY.fullmatch(value):
        raise ValueError(f"{label} must use 1–63 lowercase letters, digits, hyphens or underscores, starting with a letter or digit")
    return value


def resolve(kind, options):
    checked_key(options["storage_key"], "Storage key")


def open_device(kind, options, context):
    return Database(checked_key(options["storage_key"], "Storage key"))


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def encode(value):
    encoded = json.dumps(value, allow_nan=False, separators=(",", ":"))
    if len(encoded) > MAX_VALUE:
        raise ValueError("A JSON value may use up to 64 KB")
    return encoded


def record(row):
    return {
        "id": row["id"], "collection": row["collection"], "value": json.loads(row["value"]),
        "created_at": row["created_at"], "updated_at": row["updated_at"], "version": row["version"],
    }


def filter_clause(field, comparison, value):
    if not field or len(field) > 160:
        raise ValueError("Enter a top-level JSON field of up to 160 characters")
    prefix = " AND json_type(r.value) = 'object' AND EXISTS (SELECT 1 FROM json_each(r.value) AS j WHERE j.key = ?"
    if comparison == "exists":
        return prefix + ")", (field,)
    if comparison == "equals":
        encoded = encode(value)
        # Compare primitives with their JSON type, except that JSON numbers
        # compare by numeric value. Compare composite values as compact JSON.
        return prefix + """ AND CASE
            WHEN json_type(?) IN ('integer', 'real') THEN j.type IN ('integer', 'real') AND j.atom = json_extract(?, '$')
            WHEN j.type IN ('array', 'object') THEN j.type = json_type(?) AND j.value = json(?)
            ELSE j.type = json_type(?) AND j.atom IS json_extract(?, '$')
            END)""", (field, encoded, encoded, encoded, encoded, encoded, encoded)
    if comparison == "contains" and isinstance(value, str):
        return prefix + " AND j.type = 'text' AND instr(j.atom, ?) > 0)", (field, value)
    if comparison in {"gt", "gte", "lt", "lte"} and type(value) in (int, float):
        operator = {"gt": ">", "gte": ">=", "lt": "<", "lte": "<="}[comparison]
        return prefix + f" AND j.type IN ('integer', 'real') AND j.atom {operator} json_extract(?, '$'))", (field, encode(value))
    raise ValueError("Use a JSON string for contains or a JSON number for numeric comparison")


class Database:
    def __init__(self, key):
        self.folder = get_db_path().resolve().parent / "databases" / key
        self.path = self.folder / "records.sqlite3"
        self.backups = self.folder / "backups"
        with locks_guard:
            self.lock = locks.setdefault(self.path, Lock())

    @contextmanager
    def connect(self, *, draft=False):
        if not draft:
            self.folder.mkdir(parents=True, mode=0o700, exist_ok=True)
        existing = self.path.is_file()
        # A draft workflow can test against an empty database without creating
        # any persistent storage. Existing databases roll back draft mutations.
        with closing(sqlite3.connect(":memory:" if draft and not existing else self.path, timeout=3)) as db:
            db.row_factory = sqlite3.Row
            if not draft or not existing:
                if not draft:
                    db.execute("PRAGMA journal_mode = WAL")
                db.executescript(SCHEMA)
            deadline = monotonic() + 8
            db.set_progress_handler(lambda: monotonic() > deadline, 10_000)
            try:
                yield db
                if draft:
                    db.rollback()
                else:
                    db.commit()
            except Exception:
                db.rollback()
                raise

    def query(self, db, inputs):
        collection = checked_key(inputs["collection"], "Collection")
        sql = "SELECT r.* FROM records AS r WHERE collection = ?"
        args = [collection]
        if inputs["id"]:
            sql += " AND id = ?"
            args.append(inputs["id"])
        if inputs["before"]:
            sql += " AND sequence < ?"
            args.append(inputs["before"])
        if inputs["field"]:
            clause, values = filter_clause(inputs["field"], inputs["comparison"], inputs["filter_value"])
            sql += clause
            args.extend(values)
        rows = []
        size = 0
        cursor = None
        for row in db.execute(sql + " ORDER BY sequence DESC LIMIT ?", (*args, inputs["limit"] + 1)):
            item = record(row)
            size += len(json.dumps(item))
            if len(rows) == inputs["limit"] or size > MAX_PAGE:
                return {"rows": rows, "next_cursor": cursor}
            rows.append(item)
            cursor = row["sequence"]
        return {"rows": rows, "next_cursor": None}

    def write(self, db, action, inputs):
        collection = checked_key(inputs["collection"], "Collection")
        if action == "insert":
            ident = uuid4().hex
            timestamp = now()
            row = db.execute(
                """INSERT INTO records (id, collection, value, created_at, updated_at, version)
                   VALUES (?, ?, ?, ?, ?, ?) RETURNING *""",
                (ident, collection, encode(inputs["value"]), timestamp, timestamp, uuid4().hex),
            ).fetchone()
            return {"id": ident, "record": record(row)}

        where = " WHERE collection = ? AND id = ?"
        values = [collection, inputs["id"]]
        if inputs["version"]:
            where += " AND version = ?"
            values.append(inputs["version"])
        if action == "update":
            row = db.execute(
                "UPDATE records SET value = ?, updated_at = ?, version = ?" + where + " RETURNING *",
                (encode(inputs["value"]), now(), uuid4().hex, *values),
            ).fetchone()
        else:
            row = db.execute("DELETE FROM records" + where + " RETURNING *", values).fetchone()
        if row is None:
            raise ValueError("Record is missing or has changed. Refresh and try again.")
        return {"id": row["id"], "record": record(row)}

    def list_backups(self):
        return sorted((path.name for path in self.backups.glob("*.sqlite3")
                       if BACKUP.fullmatch(path.name)), reverse=True)

    @staticmethod
    def copy(source, destination, deadline):
        def progress(status, remaining, total):
            if remaining and monotonic() > deadline:
                raise ValueError("Database snapshot timed out")

        source.backup(destination, pages=128, progress=progress, sleep=0.1)

    def backup(self, db, deadline):
        self.backups.mkdir(mode=0o700, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        filename = f"{stamp}-{uuid4().hex[:8]}.sqlite3"
        # Publish only complete, closed snapshots so an interrupted copy cannot
        # be listed or mistaken for a usable backup.
        with NamedTemporaryFile(dir=self.backups, suffix=".tmp") as temporary:
            with closing(sqlite3.connect(temporary.name)) as destination:
                self.copy(db, destination, deadline)
                destination.execute("PRAGMA journal_mode = DELETE")
            # Keep the temporary file open for automatic cleanup on failure.
            # A hard link publishes the same completed inode atomically.
            (self.backups / filename).hardlink_to(Path(temporary.name))
        return filename

    def prune(self):
        for name in self.list_backups()[KEEP_BACKUPS:]:
            (self.backups / name).unlink(missing_ok=True)

    def restore(self, db, name):
        if not BACKUP.fullmatch(name) or name not in self.list_backups():
            raise ValueError("Choose an existing backup")
        path = self.backups / name
        deadline = monotonic() + 50
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=3)) as snapshot:
            snapshot.set_progress_handler(lambda: monotonic() > deadline, 10_000)
            if snapshot.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise ValueError("The selected backup is damaged")
            snapshot.execute("SELECT id, collection, value, created_at, updated_at, version FROM records LIMIT 0")
            safety = self.backup(db, deadline)
            if monotonic() > deadline:
                raise ValueError("Database restore timed out after creating the recovery snapshot")
            self.copy(snapshot, db, deadline)
        self.prune()
        return {"backup": safety}

    def run(self, action, inputs):
        draft = draft_action.get()
        if action == "list_backups":
            return {"backups": self.list_backups()}
        if draft and action in {"backup", "restore", "remove_backup"}:
            return {"backup": None}
        try:
            with self.lock, self.connect(draft=draft) as db:
                if action == "collections":
                    return {"collections": [row[0] for row in db.execute(
                        "SELECT DISTINCT collection FROM records ORDER BY collection LIMIT 1000")]}
                if action == "query":
                    return self.query(db, inputs)
                if action == "backup":
                    name = self.backup(db, monotonic() + 50)
                    self.prune()
                    return {"backup": name}
                if action == "restore":
                    return self.restore(db, inputs["name"])
                if action == "remove_backup":
                    name = inputs["name"]
                    if not BACKUP.fullmatch(name) or name not in self.list_backups():
                        raise ValueError("Choose an existing backup")
                    try:
                        (self.backups / name).unlink()
                    except OSError as exc:
                        raise ValueError(f"Could not remove backup: {exc}") from exc
                    return {"backup": name}
                if action in {"insert", "update", "delete"}:
                    return self.write(db, action, inputs)
        except sqlite3.Error as exc:
            raise ValueError(f"Database operation failed: {exc}") from exc
        raise ValueError("Unknown database action")
