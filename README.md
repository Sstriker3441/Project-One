# Project One – Personal Assistant Starter

This repo now includes a first feature for your assistant: **email monitoring**.

## What it does
- Connects to your email provider over IMAP.
- Checks for unread emails on a schedule.
- Prints a digest whenever it sees new unread messages.

## Setup
Use an app-specific password where possible (recommended).

```bash
export EMAIL_IMAP_HOST="imap.gmail.com"
export EMAIL_IMAP_PORT="993"
export EMAIL_USERNAME="you@example.com"
export EMAIL_PASSWORD="your-app-password"
export EMAIL_FOLDER="INBOX"
export EMAIL_POLL_SECONDS="60"
```

## Run
```bash
python3 email_monitor.py
```

## Notes
- For Gmail, enable IMAP in Gmail settings and use an app password.
- For Outlook/Office365, host is typically `outlook.office365.com`.
- The script only reads headers for unread messages (From + Subject).
