"""Named SQLite statements stored in adjacent SQL files.

Only trusted SQL syntax belongs in format placeholders; bind values with ?.
"""

from functools import cache
from pathlib import Path


@cache
def _statements(group: str) -> dict[str, str]:
    source = Path(__file__).with_name(group + ".sql").read_text(encoding="utf-8")
    statements = {}
    for block in source.split("-- name: ")[1:]:
        name, sql = block.split("\n", 1)
        statements[name.strip()] = sql.strip()
    return statements


def statement(name: str) -> str:
    group, key = name.split(".", 1)
    return _statements(group)[key]
