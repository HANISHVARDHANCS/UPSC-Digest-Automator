# EMAIL DELIVERY SETUP GUIDE
## UPSC Daily Digest — Daily PDF at 08:00 AM IST

---

## FILES YOU RECEIVED

| File | What it does |
|------|-------------|
| `email_scheduler.py` | Core email engine — sends PDF, manages subscribers, runs the 8 AM scheduler |
| `web_app.py` | Updated Flask app — registers email on login/signup, exposes `/api/register` |
| `email_patch.html` | Exact code changes to paste into your `index.html` |
| `requirements.txt` | Updated — adds `schedule` and `pytz` |

---

## STEP 1 — Install new packages

```bash
cd c:\dummybaba
pip install schedule pytz
```

---

## STEP 2 — Configure your Gmail (one-time)

You need a **Gmail App Password** (not your normal password).

1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification** if not already on
3. Search "App passwords" → Create one for "Mail" / "Windows Computer"
4. Copy the 16-character password

Now open `email_scheduler.py` and fill in lines 22-24:

```python
SENDER_EMAIL  = "your_actual_gmail@gmail.com"   # your Gmail
SENDER_PASS   = "xxxx xxxx xxxx xxxx"            # the 16-char App Password
```

You can also use environment variables (safer):

```bash
# Windows PowerShell
$env:SENDER_EMAIL = "your_gmail@gmail.com"
$env:SENDER_PASS  = "xxxx xxxx xxxx xxxx"
python web_app.py
```

---

## STEP 3 — Copy new files to c:\dummybaba\

Copy these into `c:\dummybaba\` (replace existing where prompted):
- `email_scheduler.py`  ← NEW file
- `web_app.py`          ← replaces old one
- `requirements.txt`    ← replaces old one

---

## STEP 4 — Patch index.html (4 small changes)

Open `email_patch.html` and `index.html` side by side.
Make these 4 changes in `index.html`:

### Change 1 — Replace handleLogin / handleRegister (~line 2012)
Find:
```javascript
function handleLogin() {
  const email = document.getElementById('login-email').value;
  ...
  loginUser({ name: capitalise(name), email, avatar: name[0].toUpperCase() });
}

function handleRegister() {
  const fname = ...
  loginUser({ name: fname, email, avatar: fname[0].toUpperCase() });
}
```
Replace with the `<script id="patch-auth">` block from `email_patch.html`.

### Change 2 — Replace saveSettings (~line 2473)
Find:
```javascript
function saveSettings() {
  const name = document.getElementById('s-name').value;
  ...
  toast('Settings saved!', 'success');
}
```
Replace with the `<script id="patch-settings">` block from `email_patch.html`.

### Change 3 — Add Email Delivery card in Settings section (~line 1895)
Find the last `</div>` closing the Account card inside `.settings-grid`.
After it, paste the `<!-- Email Delivery Card -->` block from `email_patch.html`.

### Change 4 — Add toggleEmailSub function
At the end of the `<script>` block (just before `</script>`),
paste the `<script id="patch-email-toggle">` block from `email_patch.html`.

---

## STEP 5 — Run and test

```bash
cd c:\dummybaba
python web_app.py
```

1. Open http://localhost:5000
2. **Sign Up** with your real email → it saves to `users.json`
3. Generate a digest (click "Generate Now")
4. Go to **Settings → Email Delivery → "Send Now (Test)"**
   → You should receive the PDF in your inbox within 30 seconds

---

## HOW IT WORKS (flow)

```
User signs up / logs in
        ↓
Frontend calls /api/register  (or /api/login)
        ↓
email_scheduler.py saves email to users.json
        ↓
Background thread wakes at 08:00 AM IST every day
        ↓
Runs run_pipeline() → generates fresh PDF
        ↓
Emails PDF to all subscribers via Gmail SMTP
```

---

## TROUBLESHOOTING

| Problem | Fix |
|---------|-----|
| "SMTPAuthenticationError" | Wrong App Password — regenerate at myaccount.google.com |
| "No PDF found" on Send Now | Generate a digest first |
| Email not arriving | Check Gmail Spam folder |
| "schedule not found" | Run `pip install schedule pytz` |
| Users not saving | Make sure `web_app.py` (new version) is in `c:\dummybaba\` |

---

## UNSUBSCRIBE

Users can unsubscribe two ways:
- Click unsubscribe link at the bottom of the email
- Dashboard → Settings → Email Delivery → toggle off