#!/usr/bin/env python3
"""Simple IMAP email monitor for a personal assistant.

This script connects to an IMAP inbox and prints a digest of unread emails.
Configuration is provided through environment variables:

- EMAIL_IMAP_HOST (required)
- EMAIL_IMAP_PORT (optional, defaults to 993)
- EMAIL_USERNAME (required)
- EMAIL_PASSWORD (required)
- EMAIL_FOLDER (optional, defaults to INBOX)
- EMAIL_POLL_SECONDS (optional, defaults to 60)
"""

from __future__ import annotations

import email
import imaplib
import os
import time
from dataclasses import dataclass
from email.header import decode_header, make_header
from typing import Iterable


@dataclass
class EmailConfig:
    host: str
    port: int
    username: str
    password: str
    folder: str = "INBOX"
    poll_seconds: int = 60


@dataclass
class EmailPreview:
    uid: str
    sender: str
    subject: str


def _read_env() -> EmailConfig:
    host = os.getenv("EMAIL_IMAP_HOST", "").strip()
    username = os.getenv("EMAIL_USERNAME", "").strip()
    password = os.getenv("EMAIL_PASSWORD", "").strip()

    if not host or not username or not password:
        missing = [
            name
            for name, value in {
                "EMAIL_IMAP_HOST": host,
                "EMAIL_USERNAME": username,
                "EMAIL_PASSWORD": password,
            }.items()
            if not value
        ]
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    return EmailConfig(
        host=host,
        port=int(os.getenv("EMAIL_IMAP_PORT", "993")),
        username=username,
        password=password,
        folder=os.getenv("EMAIL_FOLDER", "INBOX"),
        poll_seconds=int(os.getenv("EMAIL_POLL_SECONDS", "60")),
    )


def _decode_header(value: str | None) -> str:
    if not value:
        return "(no subject)"
    return str(make_header(decode_header(value)))


def _fetch_unread_previews(mail: imaplib.IMAP4_SSL, folder: str) -> list[EmailPreview]:
    status, _ = mail.select(folder)
    if status != "OK":
        raise RuntimeError(f"Unable to open mailbox folder '{folder}'")

    status, data = mail.search(None, "UNSEEN")
    if status != "OK" or not data:
        return []

    ids = data[0].split()
    previews: list[EmailPreview] = []
    for raw_id in ids:
        msg_id = raw_id.decode("utf-8")
        fetch_status, fetched = mail.fetch(raw_id, "(RFC822.HEADER)")
        if fetch_status != "OK" or not fetched:
            continue

        for part in fetched:
            if not isinstance(part, tuple) or len(part) < 2:
                continue
            msg = email.message_from_bytes(part[1])
            previews.append(
                EmailPreview(
                    uid=msg_id,
                    sender=_decode_header(msg.get("From")),
                    subject=_decode_header(msg.get("Subject")),
                )
            )
    return previews


def _print_digest(previews: Iterable[EmailPreview]) -> None:
    previews = list(previews)
    if not previews:
        print("No unread emails right now.")
        return

    print(f"Unread emails: {len(previews)}")
    for idx, item in enumerate(previews, start=1):
        print(f"{idx}. From: {item.sender}")
        print(f"   Subject: {item.subject}")


def main() -> None:
    config = _read_env()
    print(
        f"Monitoring {config.folder} on {config.host}:{config.port} "
        f"every {config.poll_seconds}s..."
    )

    seen: set[str] = set()
    while True:
        try:
            with imaplib.IMAP4_SSL(config.host, config.port) as mail:
                mail.login(config.username, config.password)
                previews = _fetch_unread_previews(mail, config.folder)
                new_unread = [preview for preview in previews if preview.uid not in seen]

                if new_unread:
                    print("\nNew unread email detected:")
                    _print_digest(new_unread)
                    seen.update(item.uid for item in new_unread)
                else:
                    print("No new unread emails.")

        except Exception as exc:  # keep monitor alive and retry
            print(f"Monitor error: {exc}")

        time.sleep(config.poll_seconds)


if __name__ == "__main__":
    main()
