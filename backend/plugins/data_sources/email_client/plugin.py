"""IMAP and SMTP email client data source plugin."""

from __future__ import annotations

from base64 import b64encode
from contextlib import contextmanager
from datetime import datetime, timezone
from email import policy
from email.header import decode_header
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import formataddr, formatdate, make_msgid, parseaddr, parsedate_to_datetime
import imaplib
import re
import smtplib
import ssl
from threading import Lock
import time
from urllib.parse import urljoin
from uuid import uuid4
import xml.etree.ElementTree as ET

import httpx

PROVIDER_PRESETS = {
    "gmail": {
        "imap_host": "imap.gmail.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.gmail.com",
        "smtp_port": 465,
        "smtp_security": "ssl",
        "caldav_url": "",
        "carddav_url": "",
    },
    "outlook": {
        "imap_host": "outlook.office365.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.office365.com",
        "smtp_port": 587,
        "smtp_security": "starttls",
        "caldav_url": "",
        "carddav_url": "",
    },
    "yahoo": {
        "imap_host": "imap.mail.yahoo.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.mail.yahoo.com",
        "smtp_port": 465,
        "smtp_security": "ssl",
        "caldav_url": "https://caldav.calendar.yahoo.com/",
        "carddav_url": "https://carddav.address.yahoo.com/",
    },
    "icloud": {
        "imap_host": "imap.mail.me.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.mail.me.com",
        "smtp_port": 587,
        "smtp_security": "starttls",
        "caldav_url": "https://caldav.icloud.com/",
        "carddav_url": "https://contacts.icloud.com/",
    },
    "fastmail": {
        "imap_host": "imap.fastmail.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.fastmail.com",
        "smtp_port": 465,
        "smtp_security": "ssl",
        "caldav_url": "https://caldav.fastmail.com/dav/calendars/",
        "carddav_url": "https://carddav.fastmail.com/dav/addressbooks/",
    },
    "zoho": {
        "imap_host": "imap.zoho.com",
        "imap_port": 993,
        "imap_security": "ssl",
        "smtp_host": "smtp.zoho.com",
        "smtp_port": 465,
        "smtp_security": "ssl",
        "caldav_url": "https://calendar.zoho.com/caldav/",
        "carddav_url": "https://contacts.zoho.com/carddav/",
    },
}

MAX_BODY_CHARS = 250_000
LIST_LINE = re.compile(r'^\((?P<flags>[^)]*)\)\s+"?(?P<delim>[^"\s]+|NIL)"?\s+(?P<name>.+)$')
FLAGS_PATTERN = re.compile(r'FLAGS\s+\(([^)]*)\)')
UID_PATTERN = re.compile(r'UID\s+(\d+)')
FOLDER_PRIORITY = {
    "inbox": 0,
    "sent": 1,
    "sent mail": 1,
    "sent messages": 1,
    "drafts": 2,
    "archive": 3,
    "all mail": 3,
    "junk": 4,
    "spam": 4,
    "trash": 5,
    "deleted": 5,
    "deleted items": 5,
}


def resolve_server_settings(options):
    provider = (options.get("provider") or "gmail").strip().lower()
    email_address = (options.get("email_address") or "").strip()
    if not email_address or "@" not in email_address:
        raise ValueError("Enter a valid email address.")
    if provider == "custom":
        imap_host = (options.get("imap_host") or "").strip()
        smtp_host = (options.get("smtp_host") or "").strip()
        if not imap_host:
            raise ValueError("IMAP host is required for custom settings.")
        if not smtp_host:
            raise ValueError("SMTP host is required for custom settings.")
        return {
            "provider": provider,
            "email_address": email_address,
            "display_name": (options.get("display_name") or "").strip(),
            "username": (options.get("username") or "").strip() or email_address,
            "password": options.get("password") or "",
            "imap_host": imap_host,
            "imap_port": int(options.get("imap_port") or 993),
            "imap_security": (options.get("imap_security") or "ssl").strip().lower(),
            "smtp_host": smtp_host,
            "smtp_port": int(options.get("smtp_port") or 465),
            "smtp_security": (options.get("smtp_security") or "ssl").strip().lower(),
            "default_folder": (options.get("default_folder") or "INBOX").strip() or "INBOX",
            "notes_folder": (options.get("notes_folder") or "Notes").strip() or "Notes",
            "caldav_url": (options.get("caldav_url") or "").strip(),
            "carddav_url": (options.get("carddav_url") or "").strip(),
        }
    preset = PROVIDER_PRESETS.get(provider)
    if preset is None:
        raise ValueError(f"Unsupported email provider: {provider}")
    return {
        "provider": provider,
        "email_address": email_address,
        "display_name": (options.get("display_name") or "").strip(),
        "username": (options.get("username") or "").strip() or email_address,
        "password": options.get("password") or "",
        "default_folder": (options.get("default_folder") or "INBOX").strip() or "INBOX",
        "notes_folder": (options.get("notes_folder") or "Notes").strip() or "Notes",
        **preset,
    }


def resolve(kind, options):
    resolve_server_settings(options)


def open_device(kind, options, context):
    return EmailClient(resolve_server_settings(options), context)


def _decode_header_value(raw):
    if not raw:
        return ""
    parts = []
    for chunk, charset in decode_header(str(raw)):
        if isinstance(chunk, bytes):
            encoding = charset or "utf-8"
            try:
                parts.append(chunk.decode(encoding, errors="replace"))
            except LookupError:
                parts.append(chunk.decode("utf-8", errors="replace"))
        else:
            parts.append(chunk)
    return "".join(parts).strip()


def _format_iso_date(raw):
    if not raw:
        return ""
    try:
        return parsedate_to_datetime(raw).isoformat()
    except (TypeError, ValueError, IndexError):
        return str(raw).strip()


def _quote_mailbox(name):
    escaped = str(name).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _parse_folder_line(line):
    text = line.decode("utf-8", errors="replace") if isinstance(line, bytes) else str(line)
    match = LIST_LINE.match(text.strip())
    if not match:
        return None
    flags = [flag.strip() for flag in match.group("flags").split() if flag.strip()]
    name = match.group("name").strip()
    if name.startswith('"') and name.endswith('"') and len(name) >= 2:
        name = name[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return {"name": name, "flags": flags}


def _extract_flags(meta_bytes):
    text = meta_bytes.decode("utf-8", errors="replace") if isinstance(meta_bytes, bytes) else str(meta_bytes)
    match = FLAGS_PATTERN.search(text)
    if not match:
        return set()
    return {flag.strip() for flag in match.group(1).split() if flag.strip()}


def _extract_uid(meta_bytes):
    text = meta_bytes.decode("utf-8", errors="replace") if isinstance(meta_bytes, bytes) else str(meta_bytes)
    match = UID_PATTERN.search(text)
    return match.group(1) if match else ""


def _decode_payload(part):
    payload = part.get_payload(decode=True)
    if payload is None:
        raw = part.get_payload()
        return raw if isinstance(raw, str) else ""
    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except LookupError:
        return payload.decode("utf-8", errors="replace")


def _parse_addresses(value):
    if not value:
        return []
    items = []
    for part in str(value).split(","):
        _, addr = parseaddr(part.strip())
        if addr:
            items.append(addr)
    return items


def _unfold_dav_lines(text):
    return re.sub(r"\r?\n[ \t]", "", text or "")


def _unescape_dav_value(value):
    return (
        value.replace("\\n", "\n")
        .replace("\\N", "\n")
        .replace("\\,", ",")
        .replace("\\;", ";")
        .replace("\\\\", "\\")
    )


def _escape_dav_value(value):
    return (
        str(value or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def _parse_ics_events(ics_text, href=""):
    lines = _unfold_dav_lines(ics_text).splitlines()
    events = []
    current = None
    for line in lines:
        if line == "BEGIN:VEVENT":
            current = {"href": href, "uid": "", "summary": "", "start": "", "end": "", "location": "", "description": ""}
        elif line == "END:VEVENT" and current is not None:
            if current["summary"] or current["uid"]:
                events.append(current)
            current = None
        elif current is not None and ":" in line:
            key_part, val = line.split(":", 1)
            prop = key_part.split(";", 1)[0].upper()
            val = _unescape_dav_value(val.strip())
            if prop == "UID":
                current["uid"] = val
            elif prop == "SUMMARY":
                current["summary"] = val
            elif prop == "DTSTART":
                current["start"] = val
            elif prop == "DTEND":
                current["end"] = val
            elif prop == "LOCATION":
                current["location"] = val
            elif prop == "DESCRIPTION":
                current["description"] = val
    return events


def _parse_vcard(vcf_text, href=""):
    lines = _unfold_dav_lines(vcf_text).splitlines()
    contacts = []
    current = None
    for line in lines:
        if line == "BEGIN:VCARD":
            current = {"href": href, "uid": "", "name": "", "email": "", "phone": "", "org": "", "note": ""}
        elif line == "END:VCARD" and current is not None:
            if current["name"] or current["email"] or current["phone"]:
                contacts.append(current)
            current = None
        elif current is not None and ":" in line:
            key_part, val = line.split(":", 1)
            prop = key_part.split(";", 1)[0].upper()
            val = _unescape_dav_value(val.strip())
            if prop == "UID":
                current["uid"] = val
            elif prop == "FN":
                current["name"] = val
            elif prop == "EMAIL" and not current["email"]:
                current["email"] = val
            elif prop == "TEL" and not current["phone"]:
                current["phone"] = val
            elif prop == "ORG":
                current["org"] = val.rstrip(";")
            elif prop == "NOTE":
                current["note"] = val
    return contacts


def _format_ics_dt(iso_str):
    raw = str(iso_str or "").strip()
    if not raw:
        raise ValueError("Start date/time is required.")
    if re.fullmatch(r"\d{8}(T\d{6}Z?)?", raw):
        return raw
    dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return dt.strftime("%Y%m%dT%H%M%S")


class EmailClient:
    def __init__(self, settings, context):
        self.settings = settings
        self.context = context
        self._lock = Lock()
        self._last_seen_uid = None

    def _require_password(self):
        if not self.settings["password"]:
            raise ValueError("Password or app password is required to connect.")

    @contextmanager
    def _imap(self):
        self._require_password()
        host = self.settings["imap_host"]
        port = self.settings["imap_port"]
        security = self.settings["imap_security"]
        client = None
        try:
            if security == "ssl":
                client = imaplib.IMAP4_SSL(host, port, timeout=12, ssl_context=ssl.create_default_context())
            elif security == "starttls":
                client = imaplib.IMAP4(host, port, timeout=12)
                client.starttls(ssl_context=ssl.create_default_context())
            else:
                client = imaplib.IMAP4(host, port, timeout=12)
            status, _ = client.login(self.settings["username"], self.settings["password"])
            if status != "OK":
                raise RuntimeError("IMAP login failed.")
            yield client
        finally:
            if client is not None:
                try:
                    client.logout()
                except Exception:
                    pass

    @contextmanager
    def _smtp(self):
        self._require_password()
        host = self.settings["smtp_host"]
        port = self.settings["smtp_port"]
        security = self.settings["smtp_security"]
        client = None
        try:
            if security == "ssl":
                client = smtplib.SMTP_SSL(host, port, timeout=15, context=ssl.create_default_context())
            elif security == "starttls":
                client = smtplib.SMTP(host, port, timeout=15)
                client.ehlo()
                client.starttls(context=ssl.create_default_context())
                client.ehlo()
            else:
                client = smtplib.SMTP(host, port, timeout=15)
            client.login(self.settings["username"], self.settings["password"])
            yield client
        finally:
            if client is not None:
                try:
                    client.quit()
                except Exception:
                    pass

    def _select(self, client, folder, *, readonly=True):
        target = folder or self.settings["default_folder"]
        status, data = client.select(_quote_mailbox(target), readonly=readonly)
        if status != "OK":
            detail = data[0].decode("utf-8", errors="replace") if data and isinstance(data[0], bytes) else ""
            raise ValueError(f"Could not open folder '{target}': {detail or status}")
        return target

    def _uid_search(self, client, *criteria):
        status, data = client.uid("SEARCH", None, *criteria)
        if status != "OK":
            return []
        raw = data[0].decode("utf-8", errors="replace") if data and data[0] else ""
        return [token for token in raw.split() if token.isdigit()]

    def _fetch_headers(self, client, uids):
        if not uids:
            return []
        uid_set = ",".join(uids)
        status, data = client.uid(
            "FETCH",
            uid_set,
            "(FLAGS BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE MESSAGE-ID CONTENT-TYPE)])",
        )
        if status != "OK" or not data:
            return []
        items = []
        for entry in data:
            if not isinstance(entry, tuple) or len(entry) < 2:
                continue
            meta, raw_headers = entry[0], entry[1]
            uid = _extract_uid(meta)
            if not uid:
                continue
            flags = _extract_flags(meta)
            msg = BytesParser(policy=policy.default).parsebytes(raw_headers)
            content_type = (msg.get("Content-Type") or "").lower()
            items.append({
                "uid": uid,
                "from": _decode_header_value(msg.get("From")),
                "to": _decode_header_value(msg.get("To")),
                "subject": _decode_header_value(msg.get("Subject")) or "(No subject)",
                "date": _format_iso_date(msg.get("Date")),
                "message_id": (msg.get("Message-ID") or "").strip(),
                "seen": "\\Seen" in flags,
                "flagged": "\\Flagged" in flags,
                "has_attachments": "multipart/mixed" in content_type,
            })
        order = {uid: index for index, uid in enumerate(uids)}
        items.sort(key=lambda item: order.get(item["uid"], 0))
        return items

    def _publish_inbox_summary(self, folder, unread_count, latest):
        self.context.publish({
            "unread_count": unread_count,
            "latest_from": latest["from"] if latest else "",
            "latest_subject": latest["subject"] if latest else "",
            "latest_date": latest["date"] if latest else "",
            "folder": folder,
        })

    def _list_folders(self):
        with self._imap() as client:
            status, data = client.list()
            if status != "OK":
                raise RuntimeError("Could not list mail folders.")
        folders = []
        for line in data or []:
            parsed = _parse_folder_line(line)
            if parsed and "\\Noselect" not in parsed["flags"]:
                folders.append(parsed)
        folders.sort(key=lambda item: (FOLDER_PRIORITY.get(item["name"].lower().split("/")[-1], 99), item["name"].lower()))
        return {"folders": folders}

    def _list_messages(self, parameters):
        folder = (parameters.get("folder") or self.settings["default_folder"]).strip() or "INBOX"
        search = (parameters.get("search") or "").strip()
        unread_only = bool(parameters.get("unread_only", False))
        limit = max(1, min(100, int(parameters.get("limit") or 25)))
        page = max(1, int(parameters.get("page") or 1))

        with self._imap() as client:
            selected = self._select(client, folder, readonly=True)
            unseen_uids = self._uid_search(client, "UNSEEN")
            unread_count = len(unseen_uids)

            criteria = []
            if unread_only:
                criteria.append("UNSEEN")
            if search:
                safe_term = search.replace('"', "")
                criteria.extend(["TEXT", f'"{safe_term}"'])
            if not criteria:
                criteria.append("ALL")

            all_uids = self._uid_search(client, *criteria)
            all_uids.reverse()
            total = len(all_uids)
            start = (page - 1) * limit
            page_uids = all_uids[start:start + limit]
            messages = self._fetch_headers(client, page_uids)

        if selected.upper() == "INBOX" and not search and not unread_only and page == 1:
            self._publish_inbox_summary(selected, unread_count, messages[0] if messages else None)

        return {
            "messages": messages,
            "total": total,
            "unread_count": unread_count,
            "folder": selected,
            "page": page,
            "has_more": start + limit < total,
        }

    def _read_message(self, parameters):
        folder = (parameters.get("folder") or self.settings["default_folder"]).strip() or "INBOX"
        uid = str(parameters.get("uid") or "").strip()
        if not uid.isdigit():
            raise ValueError("Enter a numeric message UID.")
        mark_read = bool(parameters.get("mark_read", True))

        with self._imap() as client:
            self._select(client, folder, readonly=not mark_read)
            status, data = client.uid("FETCH", uid, "(FLAGS BODY.PEEK[])")
            if status != "OK" or not data or not isinstance(data[0], tuple):
                raise ValueError(f"Message {uid} was not found in '{folder}'.")
            meta, raw_bytes = data[0][0], data[0][1]
            flags = _extract_flags(meta)
            if mark_read and "\\Seen" not in flags:
                client.uid("STORE", uid, "+FLAGS", "(\\Seen)")
                flags.add("\\Seen")

        msg = BytesParser(policy=policy.default).parsebytes(raw_bytes)
        text_parts = []
        html_parts = []
        attachments = []

        if msg.is_multipart():
            for part in msg.walk():
                if part.is_multipart():
                    continue
                disposition = (part.get_content_disposition() or "").lower()
                filename = part.get_filename()
                ctype = (part.get_content_type() or "application/octet-stream").lower()
                if disposition == "attachment" or filename:
                    payload = part.get_payload(decode=True) or b""
                    attachments.append({
                        "filename": _decode_header_value(filename) or "attachment",
                        "content_type": ctype,
                        "size": len(payload),
                    })
                elif ctype == "text/plain":
                    text_parts.append(_decode_payload(part))
                elif ctype == "text/html":
                    html_parts.append(_decode_payload(part))
        else:
            ctype = (msg.get_content_type() or "text/plain").lower()
            if ctype == "text/html":
                html_parts.append(_decode_payload(msg))
            else:
                text_parts.append(_decode_payload(msg))

        text_body = "\n".join(text_parts)[:MAX_BODY_CHARS]
        html_body = "\n".join(html_parts)[:MAX_BODY_CHARS]
        message = {
            "uid": uid,
            "folder": folder,
            "from": _decode_header_value(msg.get("From")),
            "to": _decode_header_value(msg.get("To")),
            "cc": _decode_header_value(msg.get("Cc")),
            "subject": _decode_header_value(msg.get("Subject")) or "(No subject)",
            "date": _format_iso_date(msg.get("Date")),
            "message_id": (msg.get("Message-ID") or "").strip(),
            "in_reply_to": (msg.get("In-Reply-To") or "").strip(),
            "references": (msg.get("References") or "").strip(),
            "seen": "\\Seen" in flags,
            "flagged": "\\Flagged" in flags,
            "text_body": text_body,
            "html_body": html_body,
            "attachments": attachments,
        }
        return {
            "message": message,
            "uid": uid,
            "from": message["from"],
            "subject": message["subject"],
            "date": message["date"],
        }

    def _send_email(self, parameters):
        to_raw = (parameters.get("to") or "").strip()
        cc_raw = (parameters.get("cc") or "").strip()
        bcc_raw = (parameters.get("bcc") or "").strip()
        subject = (parameters.get("subject") or "").strip()
        body = parameters.get("body") or ""
        is_html = bool(parameters.get("is_html", False))
        in_reply_to = (parameters.get("in_reply_to") or "").strip()
        references = (parameters.get("references") or "").strip()

        to_list = _parse_addresses(to_raw)
        if not to_list:
            raise ValueError("Enter at least one valid recipient email address.")
        if not subject:
            raise ValueError("Subject is required.")

        msg = EmailMessage()
        sender = formataddr((self.settings["display_name"], self.settings["email_address"])) if self.settings["display_name"] else self.settings["email_address"]
        message_id = make_msgid(domain=self.settings["email_address"].split("@")[-1])
        msg["From"] = sender
        msg["To"] = to_raw
        if cc_raw:
            msg["Cc"] = cc_raw
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = message_id
        if in_reply_to:
            msg["In-Reply-To"] = in_reply_to
        if references:
            msg["References"] = references
        msg.set_content(str(body), subtype="html" if is_html else "plain", charset="utf-8")

        recipients = to_list + _parse_addresses(cc_raw) + _parse_addresses(bcc_raw)
        with self._smtp() as client:
            client.send_message(msg, from_addr=self.settings["email_address"], to_addrs=recipients)

        self.context.emit("email_sent", {"to": to_raw, "subject": subject, "message_id": message_id})
        return {"sent": True, "message_id": message_id, "to": to_raw, "subject": subject}

    def _update_flags(self, parameters):
        folder = (parameters.get("folder") or self.settings["default_folder"]).strip() or "INBOX"
        uid = str(parameters.get("uid") or "").strip()
        if not uid.isdigit():
            raise ValueError("Enter a numeric message UID.")
        seen = parameters.get("seen")
        flagged = parameters.get("flagged")

        with self._imap() as client:
            self._select(client, folder, readonly=False)
            if seen is True:
                client.uid("STORE", uid, "+FLAGS", "(\\Seen)")
            elif seen is False:
                client.uid("STORE", uid, "-FLAGS", "(\\Seen)")
            if flagged is True:
                client.uid("STORE", uid, "+FLAGS", "(\\Flagged)")
            elif flagged is False:
                client.uid("STORE", uid, "-FLAGS", "(\\Flagged)")
            status, data = client.uid("FETCH", uid, "(FLAGS)")
            if status != "OK" or not data or not data[0]:
                raise ValueError(f"Message {uid} was not found in '{folder}'.")
            meta = data[0][0] if isinstance(data[0], tuple) else data[0]
            flags = _extract_flags(meta)

        return {"uid": uid, "seen": "\\Seen" in flags, "flagged": "\\Flagged" in flags}

    def _delete_message(self, parameters):
        folder = (parameters.get("folder") or self.settings["default_folder"]).strip() or "INBOX"
        uid = str(parameters.get("uid") or "").strip()
        if not uid.isdigit():
            raise ValueError("Enter a numeric message UID.")
        permanent = bool(parameters.get("permanent", False))

        with self._imap() as client:
            selected = self._select(client, folder, readonly=False)
            trash_folder = None
            if not permanent and selected.lower().split("/")[-1] not in {"trash", "deleted", "deleted items"}:
                _, folder_data = client.list()
                for line in folder_data or []:
                    parsed = _parse_folder_line(line)
                    if not parsed:
                        continue
                    if "\\Trash" in parsed["flags"] or parsed["name"].lower().split("/")[-1] in {"trash", "deleted", "deleted items"}:
                        trash_folder = parsed["name"]
                        break
            if trash_folder and trash_folder != selected:
                status, _ = client.uid("COPY", uid, _quote_mailbox(trash_folder))
                if status != "OK":
                    raise RuntimeError(f"Could not move message {uid} to {trash_folder}.")
            client.uid("STORE", uid, "+FLAGS", "(\\Deleted)")
            client.expunge()

        return {"deleted": True, "uid": uid}

    def _check_inbox(self):
        folder = self.settings["default_folder"]
        with self._imap() as client:
            selected = self._select(client, folder, readonly=True)
            unseen_uids = self._uid_search(client, "UNSEEN")
            all_uids = self._uid_search(client, "ALL")
            unread_count = len(unseen_uids)
            latest_uid = all_uids[-1] if all_uids else ""
            latest = self._fetch_headers(client, [latest_uid])[0] if latest_uid else None

        self._publish_inbox_summary(selected, unread_count, latest)
        new_email = bool(latest_uid and self._last_seen_uid is not None and latest_uid != self._last_seen_uid)
        if latest_uid:
            self._last_seen_uid = latest_uid
        if new_email and latest:
            self.context.emit("email_received", {
                "uid": latest["uid"],
                "from": latest["from"],
                "subject": latest["subject"],
                "date": latest["date"],
                "snippet": "",
                "folder": selected,
            })

        return {
            "unread_count": unread_count,
            "latest_from": latest["from"] if latest else "",
            "latest_subject": latest["subject"] if latest else "",
            "latest_date": latest["date"] if latest else "",
            "folder": selected,
            "new_email": new_email,
        }

    def _test_connection(self):
        with self._imap() as imap:
            imap.noop()
        with self._smtp() as smtp:
            smtp.noop()
        return {
            "imap_ok": True,
            "smtp_ok": True,
            "provider": self.settings["provider"],
            "email_address": self.settings["email_address"],
            "imap_host": self.settings["imap_host"],
            "smtp_host": self.settings["smtp_host"],
        }

    def _dav_request(self, method, url, *, body=None, depth=None, content_type="application/xml; charset=utf-8"):
        self._require_password()
        headers = {}
        if depth is not None:
            headers["Depth"] = str(depth)
        if body is not None:
            headers["Content-Type"] = content_type
        with httpx.Client(
            auth=(self.settings["username"], self.settings["password"]),
            timeout=15.0,
            follow_redirects=True,
        ) as client:
            resp = client.request(method, url, content=body, headers=headers)
        if resp.status_code in (401, 403):
            raise ValueError("Calendar/Contacts authentication failed. Check your credentials or app password.")
        if resp.status_code >= 400:
            detail = resp.text.strip()[:200] or f"{method} {resp.url}"
            raise RuntimeError(f"DAV request failed ({resp.status_code}): {detail}")
        return resp

    def _discover_dav_collection(self, base_url, kind):
        if not base_url:
            raise ValueError(f"No {kind} URL configured for this provider. Use Custom IMAP / SMTP server to set a {kind} URL.")
        home_prop = "calendar-home-set" if kind == "CalDAV" else "addressbook-home-set"
        home_ns = "urn:ietf:params:xml:ns:caldav" if kind == "CalDAV" else "urn:ietf:params:xml:ns:carddav"
        target_tag = "calendar" if kind == "CalDAV" else "addressbook"

        candidates = [base_url]
        well_known = urljoin(base_url, "/.well-known/caldav" if kind == "CalDAV" else "/.well-known/carddav")
        if well_known not in candidates:
            candidates.append(well_known)
        if kind == "CardDAV" and "yahoo.com" in base_url.lower():
            user = self.settings["username"]
            for suffix in (f"/dav/{user}/Contacts/", f"/dav/{user}/"):
                candidate = urljoin(base_url, suffix)
                if candidate not in candidates:
                    candidates.append(candidate)

        propfind_principal = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:" xmlns:c="' + home_ns + '">'
            f'<d:prop><d:current-user-principal/><d:resourcetype/><c:{home_prop}/></d:prop>'
            '</d:propfind>'
        )
        resp = None
        last_err = None
        for candidate in candidates:
            try:
                resp = self._dav_request("PROPFIND", candidate, body=propfind_principal, depth=0)
                break
            except RuntimeError as exc:
                last_err = exc
        if resp is None:
            raise last_err
        root = ET.fromstring(resp.text)

        def find_href(element, tag_suffix):
            for node in element.iter():
                if node.tag.endswith("}" + tag_suffix) or node.tag == tag_suffix:
                    for child in node.iter():
                        if (child.tag.endswith("}href") or child.tag == "href") and child.text:
                            return urljoin(str(resp.url), child.text.strip())
            return ""

        def has_resourcetype(element, wanted):
            for rt in element.iter():
                if rt.tag.endswith("}resourcetype") or rt.tag == "resourcetype":
                    for child in rt:
                        if child.tag.endswith("}" + wanted) or child.tag == wanted:
                            return True
            return False

        if has_resourcetype(root, target_tag):
            return str(resp.url)

        home_url = find_href(root, home_prop)
        if not home_url:
            principal_url = find_href(root, "current-user-principal")
            if principal_url:
                p_body = (
                    '<?xml version="1.0" encoding="utf-8"?>'
                    '<d:propfind xmlns:d="DAV:" xmlns:c="' + home_ns + '">'
                    f'<d:prop><c:{home_prop}/></d:prop>'
                    '</d:propfind>'
                )
                p_resp = self._dav_request("PROPFIND", principal_url, body=p_body, depth=0)
                home_url = find_href(ET.fromstring(p_resp.text), home_prop)

        list_url = home_url or base_url
        list_body = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<d:propfind xmlns:d="DAV:"><d:prop><d:resourcetype/><d:displayname/></d:prop></d:propfind>'
        )
        l_resp = self._dav_request("PROPFIND", list_url, body=list_body, depth=1)
        l_root = ET.fromstring(l_resp.text)
        for response_el in l_root.iter():
            if not (response_el.tag.endswith("}response") or response_el.tag == "response"):
                continue
            if has_resourcetype(response_el, target_tag):
                for child in response_el:
                    if (child.tag.endswith("}href") or child.tag == "href") and child.text:
                        return urljoin(str(l_resp.url), child.text.strip())
        return list_url

    def _list_notes(self):
        folder = self.settings["notes_folder"]
        with self._imap() as client:
            status, _ = client.select(_quote_mailbox(folder), readonly=True)
            if status != "OK":
                return {"notes": [], "folder": folder}
            uids = self._uid_search(client, "ALL")
            uids.reverse()
            uids = uids[:100]
            if not uids:
                return {"notes": [], "folder": folder}
            status, data = client.uid("FETCH", ",".join(uids), "(FLAGS BODY.PEEK[])")
            if status != "OK" or not data:
                return {"notes": [], "folder": folder}
            notes = []
            for entry in data:
                if not isinstance(entry, tuple) or len(entry) < 2:
                    continue
                uid = _extract_uid(entry[0])
                if not uid:
                    continue
                msg = BytesParser(policy=policy.default).parsebytes(entry[1])
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if not part.is_multipart() and (part.get_content_type() or "").lower() == "text/plain":
                            body = _decode_payload(part)
                            break
                else:
                    body = _decode_payload(msg)
                notes.append({
                    "uid": uid,
                    "title": _decode_header_value(msg.get("Subject")) or "(Untitled note)",
                    "date": _format_iso_date(msg.get("Date")),
                    "body": body[:MAX_BODY_CHARS],
                })
            order = {uid: idx for idx, uid in enumerate(uids)}
            notes.sort(key=lambda item: order.get(item["uid"], 0))
            return {"notes": notes, "folder": folder}

    def _save_note(self, parameters):
        folder = self.settings["notes_folder"]
        title = (parameters.get("title") or "").strip()
        body = str(parameters.get("body") or "")
        old_uid = str(parameters.get("uid") or "").strip()
        if not title:
            raise ValueError("Note title is required.")

        msg = EmailMessage()
        msg["From"] = self.settings["email_address"]
        msg["Subject"] = title
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain=self.settings["email_address"].split("@")[-1])
        msg["X-Uniform-Type-Identifier"] = "com.apple.mail-note"
        msg.set_content(body, subtype="plain", charset="utf-8")

        with self._imap() as client:
            status, _ = client.select(_quote_mailbox(folder), readonly=False)
            if status != "OK":
                client.create(_quote_mailbox(folder))
                status, _ = client.select(_quote_mailbox(folder), readonly=False)
                if status != "OK":
                    raise RuntimeError(f"Could not open or create notes folder '{folder}'.")
            app_status, _ = client.append(_quote_mailbox(folder), "(\\Seen)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
            if app_status != "OK":
                raise RuntimeError("Could not save note to IMAP folder.")
            if old_uid.isdigit():
                client.uid("STORE", old_uid, "+FLAGS", "(\\Deleted)")
                client.expunge()
        return {"saved": True, "title": title}

    def _delete_note(self, parameters):
        folder = self.settings["notes_folder"]
        uid = str(parameters.get("uid") or "").strip()
        if not uid.isdigit():
            raise ValueError("Enter a numeric note UID.")
        with self._imap() as client:
            self._select(client, folder, readonly=False)
            client.uid("STORE", uid, "+FLAGS", "(\\Deleted)")
            client.expunge()
        return {"deleted": True, "uid": uid}

    def _list_events(self):
        cal_url = self._discover_dav_collection(self.settings.get("caldav_url", ""), "CalDAV")
        report_body = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<c:calendar-query xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">'
            '<d:prop><d:getetag/><c:calendar-data/></d:prop>'
            '<c:filter><c:comp-filter name="VCALENDAR"><c:comp-filter name="VEVENT"/></c:comp-filter></c:filter>'
            '</c:calendar-query>'
        )
        resp = self._dav_request("REPORT", cal_url, body=report_body, depth=1)
        root = ET.fromstring(resp.text)
        events = []
        for response_el in root.iter():
            if not (response_el.tag.endswith("}response") or response_el.tag == "response"):
                continue
            href = ""
            cal_data = ""
            for child in response_el.iter():
                if (child.tag.endswith("}href") or child.tag == "href") and child.text and not href:
                    href = urljoin(str(resp.url), child.text.strip())
                elif (child.tag.endswith("}calendar-data") or child.tag == "calendar-data") and child.text:
                    cal_data = child.text
            if cal_data:
                events.extend(_parse_ics_events(cal_data, href))
        events.sort(key=lambda item: item.get("start") or "")
        today_compact = datetime.now().strftime("%Y%m%d")
        today_count = sum(
            1 for ev in events
            if re.sub(r"[-:]", "", ev.get("start") or "").startswith(today_compact)
        )
        self.context.publish({"today_events_count": today_count})
        return {"events": events, "today_events_count": today_count, "calendar_url": cal_url}

    def _create_event(self, parameters):
        cal_url = self._discover_dav_collection(self.settings.get("caldav_url", ""), "CalDAV")
        summary = (parameters.get("summary") or "").strip()
        if not summary:
            raise ValueError("Event title is required.")
        dtstart = _format_ics_dt(parameters.get("start"))
        dtend_raw = (parameters.get("end") or "").strip()
        dtend = _format_ics_dt(dtend_raw) if dtend_raw else dtstart
        location = (parameters.get("location") or "").strip()
        description = (parameters.get("description") or "").strip()
        uid = str(uuid4())
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//PinPilot//EmailClient//EN",
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{dtstart}",
            f"DTEND:{dtend}",
            f"SUMMARY:{_escape_dav_value(summary)}",
        ]
        if location:
            lines.append(f"LOCATION:{_escape_dav_value(location)}")
        if description:
            lines.append(f"DESCRIPTION:{_escape_dav_value(description)}")
        lines.extend(["END:VEVENT", "END:VCALENDAR", ""])
        href = cal_url.rstrip("/") + f"/{uid}.ics"
        self._dav_request("PUT", href, body="\r\n".join(lines), content_type="text/calendar; charset=utf-8")
        return {"created": True, "uid": uid, "href": href}

    def _delete_event(self, parameters):
        href = (parameters.get("href") or "").strip()
        if not href:
            raise ValueError("Event URL is required.")
        self._dav_request("DELETE", href)
        return {"deleted": True}

    def _list_contacts(self):
        book_url = self._discover_dav_collection(self.settings.get("carddav_url", ""), "CardDAV")
        report_body = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<c:addressbook-query xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:carddav">'
            '<d:prop><d:getetag/><c:address-data/></d:prop>'
            '<c:filter/>'
            '</c:addressbook-query>'
        )
        contacts = []
        try:
            resp = self._dav_request("REPORT", book_url, body=report_body, depth=1)
            root = ET.fromstring(resp.text)
            for response_el in root.iter():
                if not (response_el.tag.endswith("}response") or response_el.tag == "response"):
                    continue
                href = ""
                addr_data = ""
                for child in response_el.iter():
                    if (child.tag.endswith("}href") or child.tag == "href") and child.text and not href:
                        href = urljoin(str(resp.url), child.text.strip())
                    elif (child.tag.endswith("}address-data") or child.tag == "address-data") and child.text:
                        addr_data = child.text
                if addr_data:
                    contacts.extend(_parse_vcard(addr_data, href))
        except RuntimeError as exc:
            if not any(code in str(exc) for code in ("(400)", "(405)", "(501)")):
                raise
            prop_body = (
                '<?xml version="1.0" encoding="utf-8"?>'
                '<d:propfind xmlns:d="DAV:"><d:prop><d:getcontenttype/><d:resourcetype/></d:prop></d:propfind>'
            )
            p_resp = self._dav_request("PROPFIND", book_url, body=prop_body, depth=1)
            p_root = ET.fromstring(p_resp.text)
            base_path = str(p_resp.url).rstrip("/")
            for response_el in p_root.iter():
                if not (response_el.tag.endswith("}response") or response_el.tag == "response"):
                    continue
                href = ""
                ctype = ""
                for child in response_el.iter():
                    if (child.tag.endswith("}href") or child.tag == "href") and child.text and not href:
                        href = urljoin(str(p_resp.url), child.text.strip())
                    elif (child.tag.endswith("}getcontenttype") or child.tag == "getcontenttype") and child.text:
                        ctype = child.text.strip().lower()
                if not href or href.rstrip("/") == base_path:
                    continue
                if not (href.lower().endswith(".vcf") or "vcard" in ctype):
                    continue
                vcard_resp = self._dav_request("GET", href, content_type="text/vcard; charset=utf-8")
                contacts.extend(_parse_vcard(vcard_resp.text, href))
        contacts.sort(key=lambda item: (item.get("name") or item.get("email") or "").lower())
        return {"contacts": contacts, "addressbook_url": book_url}

    def _save_contact(self, parameters):
        book_url = self._discover_dav_collection(self.settings.get("carddav_url", ""), "CardDAV")
        name = (parameters.get("name") or "").strip()
        if not name:
            raise ValueError("Contact name is required.")
        email_addr = (parameters.get("email") or "").strip()
        phone = (parameters.get("phone") or "").strip()
        org = (parameters.get("org") or "").strip()
        note = (parameters.get("note") or "").strip()
        uid = str(uuid4())
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"UID:{uid}",
            f"FN:{_escape_dav_value(name)}",
        ]
        if email_addr:
            lines.append(f"EMAIL;TYPE=INTERNET:{_escape_dav_value(email_addr)}")
        if phone:
            lines.append(f"TEL;TYPE=CELL:{_escape_dav_value(phone)}")
        if org:
            lines.append(f"ORG:{_escape_dav_value(org)}")
        if note:
            lines.append(f"NOTE:{_escape_dav_value(note)}")
        lines.extend(["END:VCARD", ""])
        href = book_url.rstrip("/") + f"/{uid}.vcf"
        self._dav_request("PUT", href, body="\r\n".join(lines), content_type="text/vcard; charset=utf-8")
        return {"saved": True, "uid": uid, "href": href}

    def _delete_contact(self, parameters):
        href = (parameters.get("href") or "").strip()
        if not href:
            raise ValueError("Contact URL is required.")
        self._dav_request("DELETE", href)
        return {"deleted": True}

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
