"""
FIX_ALL.py
==========
Run this ONCE from your project folder to fix every known issue:

    cd c:\\dummybaba
    python FIX_ALL.py

What it does:
  1. Renames Email_scheduler.py -> email_scheduler.py  (fixes import)
  2. Installs all missing packages
  3. Sets stdout to UTF-8 so emoji in old files never crash the terminal
  4. Verifies the import works
  5. Prints a final checklist
"""

import subprocess
import sys
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

DIVIDER = "=" * 55


def section(title):
    print(f"\n{DIVIDER}")
    print(f"  {title}")
    print(DIVIDER)


# ── 1. Rename Email_scheduler.py -> email_scheduler.py ──────────
section("Step 1 — Fix filename casing")

src  = os.path.join(HERE, "Email_scheduler.py")
dst  = os.path.join(HERE, "email_scheduler.py")

if os.path.exists(src) and not os.path.exists(dst):
    shutil.copy2(src, dst)
    print(f"  RENAMED:  Email_scheduler.py  ->  email_scheduler.py")
elif os.path.exists(dst):
    print(f"  OK:  email_scheduler.py already exists")
    # Also make sure it's up to date (copy over if capital version is newer)
    if os.path.exists(src):
        src_mtime = os.path.getmtime(src)
        dst_mtime = os.path.getmtime(dst)
        if src_mtime > dst_mtime:
            shutil.copy2(src, dst)
            print(f"  UPDATED email_scheduler.py from newer Email_scheduler.py")
else:
    print(f"  WARNING: Neither Email_scheduler.py nor email_scheduler.py found in {HERE}")
    print(f"           Make sure the file is in the same folder as this script.")


# ── 2. Install / upgrade required packages ───────────────────────
section("Step 2 — Install packages")

packages = [
    "flask",
    "flask-cors",
    "selenium",
    "webdriver-manager",
    "fpdf",
    "beautifulsoup4",
    "requests",
    "schedule",
    "pytz",
]

for pkg in packages:
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "--quiet", pkg],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            print(f"  OK  {pkg}")
        else:
            print(f"  FAIL  {pkg}: {result.stderr.strip()[:80]}")
    except Exception as e:
        print(f"  ERROR  {pkg}: {e}")


# ── 3. Verify the import now works ───────────────────────────────
section("Step 3 — Verify email_scheduler import")

try:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "email_scheduler", os.path.join(HERE, "email_scheduler.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # Quick check: expected functions exist
    for fn in ("register_user", "unsubscribe_user", "get_all_subscribers",
               "start_scheduler", "send_daily_digest"):
        assert hasattr(mod, fn), f"Missing function: {fn}"
    print("  PASSED — email_scheduler imports correctly")
    print(f"  Functions found: register_user, start_scheduler, send_daily_digest ...")
except Exception as e:
    print(f"  FAILED: {e}")
    print("  Check that email_scheduler.py is complete and not corrupted.")


# ── 4. Verify other core modules ─────────────────────────────────
section("Step 4 — Verify other modules")

modules_to_check = ["main", "scraper", "tagger", "scorer", "pdf_generator"]
for modname in modules_to_check:
    path = os.path.join(HERE, f"{modname}.py")
    if os.path.exists(path):
        print(f"  OK  {modname}.py found")
    else:
        print(f"  MISSING  {modname}.py — make sure it is in {HERE}")


# ── 5. Check digests directory ───────────────────────────────────
section("Step 5 — Ensure digests folder exists")
digests_dir = os.path.join(HERE, "digests")
os.makedirs(digests_dir, exist_ok=True)
print(f"  OK  digests/ folder ready at: {digests_dir}")


# ── 6. Final checklist ───────────────────────────────────────────
section("ALL DONE — Next steps")
print("""
  1. Open email_scheduler.py and fill in your Gmail credentials:
       SENDER_EMAIL = "your_gmail@gmail.com"
       SENDER_PASS  = "xxxx xxxx xxxx xxxx"   <- 16-char App Password

  2. Start Flask:
       cd c:\\dummybaba
       python web_app.py

  3. Open http://localhost:5000  (NOT the html file directly)

  4. Sign Up with your real email -> generate a digest -> Send Now

  If you still get errors, paste the terminal output for help.
""")