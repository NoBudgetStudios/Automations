import csv
import json
import os
import random
import smtplib
import time
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

from dotenv import load_dotenv


def render_template(text: str, row: dict) -> str:
    """Replace {{column_name}} placeholders with CSV row values."""
    for key, value in row.items():
        text = text.replace("{{" + key + "}}", str(value or "").strip())
    return text


def load_contacts(csv_path: str) -> list[dict]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"id", "name", "mail"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV missing columns: {', '.join(sorted(missing))}")

        contacts = []
        for row in reader:
            email = (row.get("mail") or "").strip()
            name = (row.get("name") or "").strip()
            if not email or "@" not in email:
                print(f"SKIP invalid email: id={row.get('id')} name={name} mail={email}")
                continue
            contacts.append(row)
        return contacts


def load_template(template_path: str) -> dict:
    with open(template_path, encoding="utf-8") as f:
        template = json.load(f)

    if "subject" not in template or "body" not in template:
        raise ValueError("template.json must contain 'subject' and 'body'")
    return template


def make_message(sender_email: str, sender_name: str, to_email: str, subject: str, body: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = formataddr((sender_name, sender_email)) if sender_name else sender_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg["Reply-To"] = sender_email

    # Plain text is usually safer for personal outreach than heavy HTML.
    msg.set_content(body)
    return msg


def main():
    load_dotenv()

    sender_email = os.getenv("GMAIL_ADDRESS", "").strip()
    app_password = os.getenv("GMAIL_APP_PASSWORD", "").strip()
    sender_name = os.getenv("SENDER_NAME", "").strip()

    dry_run = os.getenv("DRY_RUN", "true").lower() == "true"
    delay_seconds = int(os.getenv("DELAY_SECONDS", "45"))
    max_emails = int(os.getenv("MAX_EMAILS_PER_RUN", "25"))

    csv_path = os.getenv("CSV_PATH", "contacts.csv")
    template_path = os.getenv("TEMPLATE_PATH", "template.json")

    contacts = load_contacts(csv_path)[:max_emails]
    template = load_template(template_path)

    if not dry_run and (not sender_email or not app_password):
        raise RuntimeError("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")

    print(f"Loaded {len(contacts)} contact(s). DRY_RUN={dry_run}")

    smtp = None
    try:
        if not dry_run:
            smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            smtp.login(sender_email, app_password)

        for i, row in enumerate(contacts, start=1):
            to_email = row["mail"].strip()
            subject = render_template(template["subject"], row)
            body = render_template(template["body"], row)

            msg = make_message(sender_email, sender_name, to_email, subject, body)

            print(f"\n[{i}/{len(contacts)}] To: {to_email}")
            print(f"Subject: {subject}")

            if dry_run:
                preview = body[:500].replace("\n", " ")
                print(f"DRY RUN preview: {preview}...")
            else:
                smtp.send_message(msg)
                print("Sent.")

                # Do not blast emails. Add jitter so sending is not robotic.
                sleep_for = delay_seconds + random.randint(0, 20)
                if i < len(contacts):
                    print(f"Waiting {sleep_for}s...")
                    time.sleep(sleep_for)

    finally:
        if smtp:
            smtp.quit()


if __name__ == "__main__":
    main()
