# Gmail Personalized Sender

Sends one personalized plain-text Gmail email per CSV row.

## 1. Create venv

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Configure

Copy `.env.example` to `.env` and fill in:

```env
GMAIL_ADDRESS=your_email@gmail.com
GMAIL_APP_PASSWORD=your_16_character_app_password
SENDER_NAME=NoBudget Studios
DRY_RUN=true
DELAY_SECONDS=45
MAX_EMAILS_PER_RUN=25
```

For Gmail, use an App Password from your Google Account security settings.

## 3. Add contacts

`contacts.csv` must have:

```csv
id,name,mail
1,Brad,brad@example.com
```

## 4. Edit template

`template.json` supports CSV placeholders such as `{{name}}`.

## 5. Test first

```bash
python send_emails.py
```

Keep `DRY_RUN=true` until the previews look correct.

Then set:

```env
DRY_RUN=false
```

and run again.

## Important deliverability notes

No script can guarantee avoiding spam. The safest approach is real, small-batch, personal outreach:

- Send slowly: keep `DELAY_SECONDS` high.
- Keep batches small: `MAX_EMAILS_PER_RUN=10–25`.
- Avoid spammy words, ALL CAPS, fake urgency, and too many links.
- Use plain text.
- Personalize the first line.
- Email only people for whom the message is genuinely relevant.
- Make sure your Gmail account has a profile photo/name and normal sending history.
- Do not send hundreds of cold emails from a fresh Gmail account.
