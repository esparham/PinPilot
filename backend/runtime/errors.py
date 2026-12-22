"""Readable errors for device and plugin boundaries."""


def error_message(exc: Exception) -> str:
    # Some hardware libraries raise exceptions without a message.
    return str(exc).strip() or type(exc).__name__
