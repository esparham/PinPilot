"""Local administrator commands for a PinPilot installation."""

from backend.sql import statement

import argparse
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from getpass import GetPassWarning, getpass
from pathlib import Path
from urllib.parse import quote, urlsplit
from warnings import catch_warnings, simplefilter

import httpx

from backend.security.auth import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, USERNAME_PATTERN, create_first_admin, hash_password
from backend.storage.db import connect, get_db_path, initialize_database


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
            users = db.execute(statement("cli.run_admin_select")).fetchall()
            for user in users:
                print(user["username"])
            if not users:
                print("No administrator exists. Run admin init to create one.")
            return

        if args.username is None:
            users = db.execute(statement("cli.run_admin_select_2")).fetchall()
            if len(users) != 1:
                raise ValueError("Specify a username from admin list, or run admin init if the list is empty.")
            user = users[0]
        else:
            user = db.execute(statement("cli.user_select"), (args.username,)).fetchone()
            if user is None:
                raise ValueError("Administrator not found. Run admin list to see available usernames.")
        if args.command == "reset-2fa":
            if not args.yes:
                raise ValueError("Pass --yes to remove the authenticator and recovery codes and revoke all sessions.")
            with db:
                db.execute(statement("two_factor.disable"), (user["id"],))
                db.execute(statement("two_factor.revoke_sessions"), (user["id"],))
            print(f"Two-factor authentication removed for {user['username']}. Sign in and enroll a new authenticator.")
            return
        print(f"Resetting password for {user['username']}.")
        password_hash = prompt_password()
        with db:
            db.execute(statement("cli.run_admin_update"), (password_hash, user["id"]))
            db.execute(statement("cli.run_admin_delete"), (user["id"],))
            db.execute(statement("two_factor.cancel_pending"), (user["id"],))
        print(f"Password reset for {user['username']}. Sign in again with the new password.")


def api_request(client, method, path, **kwargs):
    response = client.request(method, path, **kwargs)
    if response.is_error:
        raise ValueError(f"Service returned HTTP {response.status_code}. Check the URL, credentials, and command inputs.")
    return response.json()


def run_service(args):
    url = urlsplit(args.url)
    if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("Use an HTTP(S) service URL without credentials, query, or fragment.")
    with httpx.Client(base_url=args.url.rstrip("/") + "/", timeout=args.timeout, follow_redirects=False) as client:
        if args.group == "status":
            print(json.dumps(api_request(client, "GET", "api/health"), indent=2))
            return 0
        if not args.username:
            raise ValueError("Pass --username for commands that require sign-in.")
        if args.password_stdin:
            password = sys.stdin.readline().rstrip("\r\n")
        else:
            with catch_warnings():
                simplefilter("error", GetPassWarning)
                password = getpass("Password: ")
        login = {"username": args.username, "password": password}
        result = api_request(client, "POST", "api/auth/login", json=login)
        if result.get("two_factor_required"):
            if args.code_stdin:
                code = sys.stdin.readline().rstrip("\r\n")
            else:
                with catch_warnings():
                    simplefilter("error", GetPassWarning)
                    code = getpass("Authenticator or recovery code: ")
            if not code:
                raise ValueError("A verification code is required.")
            api_request(client, "POST", "api/auth/login", json={**login, "code": code})
        try:
            if args.group == "doctor":
                health = api_request(client, "GET", "api/health")
                board = api_request(client, "GET", "api/board")
                mqtt = api_request(client, "GET", "api/diagnostics/mqtt")
                devices = api_request(client, "GET", "api/devices")
                unavailable = [item["id"] for item in devices if not item.get("available", True) or item.get("sensor_error")]
                # Only expose diagnostic summaries, not device configuration or broker errors.
                result = {"health": health, "board": board.get("model"), "mqtt": mqtt["status"],
                          "devices": len(devices), "unavailable_devices": unavailable}
                print(json.dumps(result, indent=2))
                return 0 if health.get("status") == "ok" and mqtt["status"] in {"disabled", "connected"} and not unavailable else 1
            if args.group == "workflow":
                if args.command == "list":
                    workflows = api_request(client, "GET", "api/workflows")
                    result = [{"id": item["id"], "name": item["draft"]["name"],
                               "enabled": item["enabled"]} for item in workflows]
                else:
                    result = api_request(client, "POST", f"api/workflows/{quote(args.workflow_id, safe='')}/run")
                print(json.dumps(result, indent=2))
                return 0 if args.command == "list" or result.get("status") == "succeeded" else 1
            if args.command == "export":
                result = api_request(client, "GET", "api/project/export")
                content = json.dumps(result, indent=2) + "\n"
                if args.file == "-":
                    sys.stdout.write(content)
                else:
                    descriptor = os.open(args.file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                        handle.write(content)
                return 0
            with open(args.file, encoding="utf-8") as handle:
                project = json.load(handle)
            body = {"project": project}
            if args.mapping:
                with open(args.mapping, encoding="utf-8") as handle:
                    body["mapping"] = json.load(handle)
            preview = api_request(client, "POST", "api/project/preview", json=body)
            if args.dry_run:
                print(json.dumps(preview, indent=2))
                return 1 if preview["errors"] or preview["missing_plugins"] else 0
            if not args.yes:
                raise ValueError("Import changes the running workspace. Review --dry-run, then pass --yes.")
            if preview["errors"] or preview["missing_plugins"]:
                print(json.dumps(preview, indent=2))
                return 1
            print(json.dumps(api_request(client, "POST", "api/project/import", json=body), indent=2))
            return 0
        finally:
            try:
                client.post("api/auth/logout").raise_for_status()
            except httpx.HTTPError:
                print("Could not revoke the temporary CLI session.", file=sys.stderr)


def positive_timeout(value):
    value = float(value)
    if not 0 < value < float("inf"):
        raise argparse.ArgumentTypeError("Timeout must be a positive finite number.")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pinpilot", allow_abbrev=False)
    parser.add_argument("--db", type=Path, help="Path to the service's SQLite database")
    parser.add_argument("--url", default=os.getenv("PINPILOT_URL", "http://127.0.0.1:8000"), help="Running service URL (or PINPILOT_URL)")
    parser.add_argument("--username", help="Administrator username for service commands")
    parser.add_argument("--password-stdin", action="store_true", help="Read the login password from the first stdin line")
    parser.add_argument("--code-stdin", action="store_true", help="Read the 2FA code from stdin after the password, if needed")
    parser.add_argument("--timeout", type=positive_timeout, default=60, help="Request timeout in seconds (default: 60)")
    groups = parser.add_subparsers(dest="group", required=True)
    groups.add_parser("status", help="Show public service health and GPIO mode")
    groups.add_parser("doctor", help="Check service, board access, device listing, and MQTT")
    project = groups.add_parser("project", help="Transfer project configuration")
    transfer = project.add_subparsers(dest="command", required=True)
    export = transfer.add_parser("export", help="Export configuration without saved credentials")
    export.add_argument("file", nargs="?", default="-", help="New output file, or - for stdout")
    load = transfer.add_parser("import", help="Import into the running workspace")
    load.add_argument("file", help="Project JSON file")
    load.add_argument("--mapping", help="JSON file mapping exported device IDs to existing device IDs")
    load.add_argument("--dry-run", action="store_true", help="Preview without importing")
    load.add_argument("--yes", action="store_true", help="Confirm import")
    workflow = groups.add_parser("workflow", help="List workflows or run a published manual workflow")
    actions = workflow.add_subparsers(dest="command", required=True)
    actions.add_parser("list")
    run = actions.add_parser("run")
    run.add_argument("workflow_id")
    admin = groups.add_parser("admin", help="Manage the local administrator")
    commands = admin.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List administrator usernames")
    init = commands.add_parser("init", help="Create the first administrator")
    init.add_argument("username", nargs="?", default="admin")
    reset = commands.add_parser("reset-password", help="Set a new password and revoke sessions")
    reset.add_argument("username", nargs="?", help="Defaults to the sole administrator")
    reset_factor = commands.add_parser("reset-2fa", help="Remove a lost authenticator and revoke sessions")
    reset_factor.add_argument("username", nargs="?", help="Defaults to the sole administrator")
    reset_factor.add_argument("--yes", action="store_true", help="Confirm removal of two-factor authentication")
    args = parser.parse_args(argv)

    if args.db is not None and args.group != "admin":
        parser.error("--db applies only to local admin commands; use --url for service commands")

    if args.db is not None:
        os.environ["PINPILOT_DB_PATH"] = str(args.db)
    try:
        if args.group != "admin":
            return run_service(args)
        run_admin(args)
    except GetPassWarning:
        print("Password entry requires an interactive terminal.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 1
    except (ValueError, OSError, sqlite3.Error) as error:
        label = f"PinPilot ({get_db_path()})" if args.group == "admin" else "PinPilot"
        print(f"{label}: {error}", file=sys.stderr)
        return 1
    except (httpx.HTTPError, httpx.InvalidURL):
        print("Could not reach the service. Check --url, TLS configuration, and --timeout. A timed-out operation may still finish; check the workspace before retrying.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
