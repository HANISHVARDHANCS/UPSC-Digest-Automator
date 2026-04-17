"""
email_scheduler.py
──────────────────
Handles:
  1. Sending the daily UPSC digest PDF to a user's email
  2. Scheduling daily delivery at 8:00 AM (IST)
  3. A simple user store (users.json) to persist email addresses

Usage (standalone test):
    python email_scheduler.py

Integrated via web_app.py – do NOT run separately when Flask is running.
"""

import smtplib
import os
import json
import threading
import time
import schedule
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import pytz

# ── Config ──────────────────────────────────────────────────────
# Fill these in / set as environment variables
SMTP_HOST     = os.getenv("SMTP_HOST",     "smtp.gmail.com")
SMTP_PORT     = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL  = os.getenv("SENDER_EMAIL",  "hanishvardhancs2005@gmail.com")
SENDER_PASS   = os.getenv("SENDER_PASS",   "lrha drts lmus frhk")   # Gmail App Password
SENDER_NAME   = "UPSC Daily Digest"

USERS_FILE    = "users.json"
DIGESTS_DIR   = "digests"
IST           = pytz.timezone("Asia/Kolkata")
SEND_TIME     = "11:15"   # 24-hr format IST – change freely


# ── User store ───────────────────────────────────────────────────

def _load_users() -> dict:
    """Load users dict  { email: {name, email, subscribed, created_at} }"""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}


def _save_users(users: dict):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def register_user(name: str, email: str) -> dict:
    """
    Add / update a user.
    Returns { success, message }
    """
    email = email.strip().lower()
    if not email or "@" not in email:
        return {"success": False, "message": "Invalid email address."}

    users = _load_users()
    if email in users:
        # Already registered – just make sure subscribed = True
        users[email]["subscribed"] = True
        users[email]["name"] = name or users[email]["name"]
        _save_users(users)
        return {"success": True, "message": f"Welcome back! {email} is already subscribed."}

    users[email] = {
        "name": name.strip() if name else email.split("@")[0].title(),
        "email": email,
        "subscribed": True,
        "created_at": datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S"),
    }
    _save_users(users)
    return {"success": True, "message": f"Subscribed! You'll get the digest daily at {SEND_TIME} IST."}


def unsubscribe_user(email: str) -> dict:
    email = email.strip().lower()
    users = _load_users()
    if email in users:
        users[email]["subscribed"] = False
        _save_users(users)
        return {"success": True, "message": f"{email} unsubscribed successfully."}
    return {"success": False, "message": "Email not found."}


def get_all_subscribers() -> list:
    """Return list of subscribed user dicts."""
    users = _load_users()
    return [u for u in users.values() if u.get("subscribed")]


# ── Email helpers ────────────────────────────────────────────────

def _latest_pdf() -> str | None:
    """Return full path to the most recently created digest PDF, or None."""
    if not os.path.exists(DIGESTS_DIR):
        return None
    pdfs = [f for f in os.listdir(DIGESTS_DIR) if f.endswith(".pdf")]
    if not pdfs:
        return None
    pdfs.sort(key=lambda f: os.path.getctime(os.path.join(DIGESTS_DIR, f)), reverse=True)
    return os.path.join(DIGESTS_DIR, pdfs[0])


def _build_html_body(name: str, date_str: str) -> str:
    return f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#F4F6FB;font-family:'Segoe UI',Arial,sans-serif">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#F4F6FB;padding:40px 0">
    <tr><td align="center">
      <table width="580" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(13,27,62,0.10)">
        
        <!-- Header -->
        <tr>
          <td style="background:#0D1B3E;padding:36px 40px;text-align:center">
            <div style="display:inline-block;background:#FF9933;border-radius:10px;width:44px;height:44px;line-height:44px;text-align:center;font-family:'Georgia',serif;font-weight:900;font-size:20px;color:#0D1B3E;margin-bottom:14px">U</div>
            <h1 style="margin:0;color:#ffffff;font-family:'Georgia',serif;font-size:26px;font-weight:700;letter-spacing:-0.5px">UPSC Daily Digest</h1>
            <p style="margin:8px 0 0;color:rgba(255,255,255,0.55);font-size:13px;letter-spacing:2px;text-transform:uppercase">{date_str}</p>
          </td>
        </tr>
        
        <!-- Body -->
        <tr>
          <td style="padding:36px 40px">
            <p style="margin:0 0 16px;font-size:16px;color:#0D1B3E;font-weight:600">Good morning, {name}! 🌅</p>
            <p style="margin:0 0 20px;font-size:14px;color:#6B7B99;line-height:1.7">
              Your <strong style="color:#0D1B3E">UPSC Daily Digest</strong> for today is ready!
              We've curated the top 10 most relevant articles across Polity, Economy,
              Environment, Science &amp; Technology, and more — scored and ranked just for you.
            </p>
            
            <!-- Highlights box -->
            <div style="background:#F4F6FB;border-left:4px solid #FF9933;border-radius:0 8px 8px 0;padding:16px 20px;margin:0 0 24px">
              <p style="margin:0 0 8px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#FF9933">Today's Highlights</p>
              <p style="margin:0;font-size:13px;color:#0D1B3E;line-height:1.8">
                ✦ Top 10 articles selected from 8+ sources<br>
                ✦ Tagged by UPSC subject for easy revision<br>
                ✦ Key takeaways marked for Prelims &amp; Mains<br>
                ✦ Professional PDF — print or read on phone
              </p>
            </div>
            
            <p style="margin:0 0 24px;font-size:13px;color:#6B7B99;line-height:1.6">
              The PDF is attached to this email. Open it directly or download
              it to your UPSC study folder.
            </p>
            
            <!-- CTA -->
            <div style="text-align:center;margin:28px 0">
              <a href="http://localhost:5000" 
                 style="display:inline-block;background:#0D1B3E;color:#ffffff;text-decoration:none;padding:14px 36px;border-radius:8px;font-size:14px;font-weight:600;letter-spacing:0.3px">
                Open Dashboard →
              </a>
            </div>
          </td>
        </tr>
        
        <!-- Footer -->
        <tr>
          <td style="background:#F4F6FB;padding:20px 40px;border-top:1px solid #E8ECF4;text-align:center">
            <p style="margin:0;font-size:11px;color:#B0B8CC;line-height:1.7">
              You're receiving this because you subscribed to UPSC Daily Digest.<br>
              <a href="http://localhost:5000/api/unsubscribe?email={name}" 
                 style="color:#6B7B99;text-decoration:underline">Unsubscribe</a>
            </p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>
"""


def send_digest_to_user(user: dict, pdf_path: str) -> bool:
    """
    Send the PDF to a single user.
    Returns True on success.
    """
    name  = user.get("name", "Aspirant")
    email = user["email"]

    try:
        msg = MIMEMultipart("mixed")
        msg["From"]    = f"{SENDER_NAME} <{SENDER_EMAIL}>"
        msg["To"]      = email
        msg["Subject"] = f"UPSC Daily Digest – {datetime.now(IST).strftime('%d %B %Y')}"

        # HTML body
        date_str = datetime.now(IST).strftime("%d %B %Y")
        html_part = MIMEText(_build_html_body(name, date_str), "html")
        msg.attach(html_part)

        # PDF attachment
        with open(pdf_path, "rb") as f:
            pdf_part = MIMEBase("application", "octet-stream")
            pdf_part.set_payload(f.read())
        encoders.encode_base64(pdf_part)
        pdf_filename = os.path.basename(pdf_path)
        pdf_part.add_header("Content-Disposition", f'attachment; filename="{pdf_filename}"')
        msg.attach(pdf_part)

        # Send
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASS)
            server.sendmail(SENDER_EMAIL, email, msg.as_string())

        print(f"  [email] Sent to {email}")
        return True

    except Exception as e:
        print(f"  [email] FAILED for {email}: {e}")
        return False


def send_daily_digest():
    """
    Called by the scheduler every day at SEND_TIME.
    Generates a fresh PDF then mails all subscribers.
    """
    print(f"\n[scheduler] Daily job triggered at {datetime.now(IST).strftime('%Y-%m-%d %H:%M:%S')} IST")

    # 1. Generate fresh PDF
    try:
        from main import run_pipeline
        run_pipeline()
    except Exception as e:
        print(f"[scheduler] Pipeline error: {e}")

    # 2. Get latest PDF
    pdf_path = _latest_pdf()
    if not pdf_path:
        print("[scheduler] No PDF found — skipping email send.")
        return

    # 3. Mail all subscribers
    subscribers = get_all_subscribers()
    if not subscribers:
        print("[scheduler] No subscribers yet.")
        return

    print(f"[scheduler] Sending to {len(subscribers)} subscriber(s)...")
    ok = fail = 0
    for user in subscribers:
        if send_digest_to_user(user, pdf_path):
            ok += 1
        else:
            fail += 1

    print(f"[scheduler] Done. Sent: {ok}, Failed: {fail}")


# ── Scheduler thread ─────────────────────────────────────────────

def _run_scheduler():
    """Runs in a background daemon thread."""
    schedule.every().day.at(SEND_TIME).do(send_daily_digest)
    print(f"[scheduler] Scheduled daily digest at {SEND_TIME} IST")
    while True:
        schedule.run_pending()
        time.sleep(30)


def start_scheduler():
    """Launch the scheduler in a background thread (call from web_app.py)."""
    t = threading.Thread(target=_run_scheduler, daemon=True)
    t.start()
    return t


# ── Standalone test ──────────────────────────────────────────────
if __name__ == "__main__":
    # Quick smoke-test: register a user and (optionally) send now
    result = register_user("Test User", "test@example.com")
    print(result)

    print("\nSubscribers:", get_all_subscribers())

    # Uncomment to fire an immediate send (requires SMTP creds):
    # send_daily_digest()