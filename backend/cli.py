"""Local administrator commands for a PinPilot installation."""

import argparse
import os
import re
import sqlite3
import sys
from contextlib import closing
from getpass import GetPassWarning, getpass
from pathlib import Path
from warnings import catch_warnings, simplefilter

from backend.auth import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, USERNAME_PATTERN, create_first_admin, hash_password
from backend.db import connect, get_db_path, initialize_database


def prompt_password():
    with catch_warnings():
        simplefilter("error", GetPassWarning)
        password = getpass("New password: ")
        if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
            raise ValueError(f"Use {MIN_PASSWORD_LENGTH} to {MAX_PASSWORD_LENGTH} characters.")
        if password != getpass("Confirm password: "):
            raise ValueError("Passwords do not match.")
    return hash_password(password)


def run_admin(args):
    if args.command == "init":
        if not re.fullmatch(USERNAME_PATTERN, args.username):
            raise ValueError("Use 3 to 64 letters, digits, dots, underscores, or hyphens for the username.")
        password_hash = prompt_password()
        initialize_database()
        if create_first_admin(args.username, password_hash) is None:
            raise ValueError("An administrator already exists. Use admin reset-password to recover access.")
        print(f"Created administrator {args.username}.")
        return

    if not get_db_path().is_file():
        raise ValueError("Database does not exist. Check the database path or use admin init for a new installation.")
    with closing(connect()) as db:
        if args.command == "list":
            users = db.execute("SELECT username FROM users ORDER BY username").fetchall()
            for user in users:
                print(user["username"])
            if not users:
                print("No administrator exists. Run admin init to create one.")
            return

        if args.username is None:
            users = db.execute("SELECT id, username FROM users LIMIT 2").fetchall()
            if len(users) != 1:
                raise ValueError("Specify a username from admin list, or run admin init if the list is empty.")
            user = users[0]
        else:
            user = db.execute("SELECT id, username FROM users WHERE username=?", (args.username,)).fetchone()
            if user is None:
                raise ValueError("Administrator not found. Run admin list to see available usernames.")
        print(f"Resetting password for {user['username']}.")
        password_hash = prompt_password()
        with db:
            db.execute("UPDATE users SET password_hash=? WHERE id=?", (password_hash, user["id"]))
            db.execute("DELETE FROM sessions WHERE user_id=?", (user["id"],))
        print(f"Password reset for {user['username']}. Sign in again with the new password.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pinpilot")
    parser.add_argument("--db", type=Path, help="Path to the service's SQLite database")
    groups = parser.add_subparsers(required=True)
    admin = groups.add_parser("admin", help="Manage the local administrator")
    commands = admin.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List administrator usernames")
    init = commands.add_parser("init", help="Create the first administrator")
    init.add_argument("username", nargs="?", default="admin")
    reset = commands.add_parser("reset-password", help="Set a new password and revoke sessions")
    reset.add_argument("username", nargs="?", help="Defaults to the sole administrator")
    args = parser.parse_args(argv)

    if args.db is not None:
        os.environ["PINPILOT_DB_PATH"] = str(args.db)
    try:
        run_admin(args)
    except GetPassWarning:
        print("Password entry requires an interactive terminal.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 1
    except (ValueError, OSError, sqlite3.Error) as error:
        print(f"PinPilot ({get_db_path()}): {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
