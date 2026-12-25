"""Shared plugin registries, trace contexts, and protocol limits."""

from __future__ import annotations
from contextvars import ContextVar
from pathlib import Path

LIMIT = 2_000_000
ACTION_TRACE = ContextVar("plugin_action_trace", default=(None, ()))
DRAFT_ACTION = ContextVar("plugin_draft_action", default=False)
PROJECT = Path(__file__).resolve().parents[3]
PACKAGES = {}
KINDS = {}
READ_STATE = "__read_state"
