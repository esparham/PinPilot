"""Clear application-owned storage while the runtime is stopped."""

import re
import shutil
from contextlib import closing

from backend.plugins import package_directory, bundled
from backend.sql import statement
from backend.storage.db import connect, get_db_path


def clear_instance_data():
    database = get_db_path().resolve()
    directories = (package_directory(), bundled.state_directory(), database.parent / "databases")
    if any(database.is_relative_to(path.resolve()) for path in directories):
        raise ValueError("The PinPilot database is inside a managed plugin data directory")

    with closing(connect()) as db:
        db.execute(statement("factory_reset.disable_foreign_keys"))
        db.execute(statement("factory_reset.secure_delete"))
        with db:
            db.execute(statement("factory_reset.begin"))
            for row in db.execute(statement("factory_reset.tables")).fetchall():
                identifier = '"' + row["name"].replace('"', '""') + '"'
                db.execute(statement("factory_reset.clear_table").format(table=identifier))
            db.execute(statement("factory_reset.reset_sequence"))
            for directory in directories:
                if directory.is_symlink():
                    directory.unlink()
                elif directory.exists():
                    shutil.rmtree(directory)
            logs = get_db_path().parent / "logs"
            if not logs.is_symlink() and logs.is_dir():
                for path in logs.glob("pinpilot.log*"):
                    if re.fullmatch(r"pinpilot\.log(?:\.\d+)?", path.name):
                        path.unlink(missing_ok=True)
        db.execute(statement("factory_reset.checkpoint"))
