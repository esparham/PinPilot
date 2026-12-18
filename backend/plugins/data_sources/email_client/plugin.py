"""Email client plugin entry points and serialized action dispatch."""

from __future__ import annotations
from threading import Lock
from backend.plugins.data_sources.email_client.settings import resolve_server_settings
from backend.plugins.data_sources.email_client.mail import MailActions
from backend.plugins.data_sources.email_client.dav import DavActions


def resolve(kind, options):
    resolve_server_settings(options)


def open_device(kind, options, context):
    return EmailClient(resolve_server_settings(options), context)


class EmailClient(MailActions, DavActions):
    def __init__(self, settings, context):
        self.settings = settings
        self.context = context
        self._lock = Lock()
        self._last_seen_uid = None

    def run(self, name, parameters):
        with self._lock:
            if name == "test_connection":
                return self._test_connection()
            if name == "check_inbox":
                return self._check_inbox()
            if name == "list_folders":
                return self._list_folders()
            if name == "list_messages":
                return self._list_messages(parameters)
            if name == "read_message":
                return self._read_message(parameters)
            if name == "send_email":
                return self._send_email(parameters)
            if name == "update_flags":
                return self._update_flags(parameters)
            if name == "delete_message":
                return self._delete_message(parameters)
            if name == "list_notes":
                return self._list_notes()
            if name == "save_note":
                return self._save_note(parameters)
            if name == "delete_note":
                return self._delete_note(parameters)
            if name == "list_events":
                return self._list_events()
            if name == "create_event":
                return self._create_event(parameters)
            if name == "delete_event":
                return self._delete_event(parameters)
            if name == "list_contacts":
                return self._list_contacts()
            if name == "save_contact":
                return self._save_contact(parameters)
            if name == "delete_contact":
                return self._delete_contact(parameters)
        raise ValueError(f"Unsupported action: {name}")
