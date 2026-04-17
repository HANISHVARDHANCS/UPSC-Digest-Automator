from flask import Flask, render_template, send_file, jsonify, request
from flask_cors import CORS
import os
import json
from datetime import datetime
import threading
import webbrowser
import sys

# ---------------------------------------------------------------
# CRITICAL: Always run this file from c:\dummybaba\
# Command:  cd c:\dummybaba  &&  python web_app.py
# ---------------------------------------------------------------

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT_DIR)
os.chdir(ROOT_DIR)

app = Flask(__name__, static_folder=ROOT_DIR, template_folder=ROOT_DIR)
CORS(app)

digests_history = []

# ── Stub functions used if scheduler import fails ────────────────
def _stub_register(name, email):
    return {"success": False, "message": "email_scheduler not loaded. Check setup."}

def _stub_unsubscribe(email):
    return {"success": False, "message": "email_scheduler not loaded."}

def _stub_subscribers():
    return []

register_user     = _stub_register
unsubscribe_user  = _stub_unsubscribe
get_all_subscribers = _stub_subscribers
_scheduler_loaded = False

# ── Start email scheduler on boot ────────────────────────────────
# The file on disk is Email_scheduler.py (capital E).
# We try both casings so it works regardless of how it was saved.
for _mod_name in ("email_scheduler", "Email_scheduler"):
    try:
        import importlib
        _mod = importlib.import_module(_mod_name)
        register_user        = _mod.register_user
        unsubscribe_user     = _mod.unsubscribe_user
        get_all_subscribers  = _mod.get_all_subscribers
        _mod.start_scheduler()
        _scheduler_loaded = True
        print(f"[web_app] Email scheduler loaded from '{_mod_name}' — daily send at 08:00 IST")
        break
    except ModuleNotFoundError as _e:
        print(f"[web_app] Could not import '{_mod_name}': {_e}")
    except Exception as _e:
        print(f"[web_app] Scheduler error with '{_mod_name}': {_e}")
        break

if not _scheduler_loaded:
    print("[web_app] WARNING: email_scheduler not loaded.")
    print("          Make sure 'email_scheduler.py' (lowercase) is in:", ROOT_DIR)
    print("          Run:  pip install schedule pytz")


# ── Helpers ──────────────────────────────────────────────────────

def _get_digests_dir():
    return os.path.join(ROOT_DIR, "digests")

def _latest_pdf():
    d = _get_digests_dir()
    if not os.path.exists(d):
        return None
    pdfs = [f for f in os.listdir(d) if f.endswith('.pdf')]
    if not pdfs:
        return None
    return max(pdfs, key=lambda f: os.path.getctime(os.path.join(d, f)))


# ── Routes ───────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ── Auth / Registration ──────────────────────────────────────────

@app.route('/api/register', methods=['POST'])
def api_register():
    data  = request.get_json(silent=True) or {}
    name  = data.get('name', '')
    email = data.get('email', '')
    if not email:
        return jsonify({'success': False, 'message': 'Email is required.'}), 400
    result = register_user(name, email)
    return jsonify(result)


@app.route('/api/login', methods=['POST'])
def api_login():
    data  = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()

    users_file = os.path.join(ROOT_DIR, 'users.json')
    users = {}
    if os.path.exists(users_file):
        with open(users_file) as f:
            users = json.load(f)

    if email in users:
        user = users[email]
        return jsonify({
            'success': True,
            'user': {
                'name':  user['name'],
                'email': user['email'],
                'subscribed': user.get('subscribed', True),
            }
        })

    # Unknown email – auto-register
    name   = data.get('name', email.split('@')[0].title())
    result = register_user(name, email)
    return jsonify({
        'success': result['success'],
        'message': result['message'],
        'user': {'name': name, 'email': email, 'subscribed': True},
    })


@app.route('/api/unsubscribe')
def api_unsubscribe_get():
    email  = request.args.get('email', '')
    result = unsubscribe_user(email)
    msg    = result['message']
    return (
        f"<html><body style='font-family:sans-serif;text-align:center;padding:60px'>"
        f"<h2>{msg}</h2><p><a href='/'>Go to Dashboard</a></p></body></html>"
    )


@app.route('/api/unsubscribe', methods=['POST'])
def api_unsubscribe_post():
    data  = request.get_json(silent=True) or {}
    email = data.get('email', '')
    return jsonify(unsubscribe_user(email))


@app.route('/api/subscribers')
def api_subscribers():
    return jsonify({'subscribers': get_all_subscribers()})


@app.route('/api/scheduler-status')
def scheduler_status():
    return jsonify({
        'loaded': _scheduler_loaded,
        'message': 'Scheduler running' if _scheduler_loaded else 'Scheduler NOT loaded — check terminal for errors'
    })


# ── Digest pipeline ──────────────────────────────────────────────

@app.route('/api/generate', methods=['POST'])
def generate_digest():
    try:
        print("Starting digest generation...")
        from main import run_pipeline
        success = run_pipeline()

        if success:
            latest = _latest_pdf()
            if latest:
                pdf_path = os.path.join(_get_digests_dir(), latest)
                entry = {
                    'filename':     latest,
                    'date':         datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'size':         f"{os.path.getsize(pdf_path) / 1024:.1f} KB",
                    'download_url': f'/api/download/{latest}',
                    'preview_url':  '/api/preview',
                }
                digests_history.append(entry)
                return jsonify({
                    'success':     True,
                    'message':     'Digest generated successfully!',
                    'pdf_url':     f'/api/download/{latest}',
                    'preview_url': '/api/preview',
                    'history':     digests_history[-5:],
                })

        return jsonify({'success': False, 'message': 'Pipeline ran but no PDF was created.'}), 500

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


@app.route('/api/send-now', methods=['POST'])
def api_send_now():
    if not _scheduler_loaded:
        return jsonify({
            'success': False,
            'message': (
                'email_scheduler not loaded. '
                'Make sure email_scheduler.py is in the same folder as web_app.py, '
                'then restart Flask.'
            )
        }), 500

    # Re-import to get the private helper
    import importlib
    _mod = importlib.import_module("email_scheduler")
    pdf_path = _mod._latest_pdf()
    if not pdf_path:
        return jsonify({'success': False, 'message': 'No PDF found. Generate a digest first.'}), 404

    subscribers = get_all_subscribers()
    if not subscribers:
        return jsonify({'success': False, 'message': 'No subscribers yet. Sign up first.'}), 400

    ok = fail = 0
    for user in subscribers:
        if _mod.send_digest_to_user(user, pdf_path):
            ok += 1
        else:
            fail += 1

    return jsonify({'success': True, 'message': f'Sent to {ok} subscriber(s). Failed: {fail}.'})


@app.route('/api/download/<filename>')
def download_pdf(filename):
    filepath = os.path.join(_get_digests_dir(), filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404


@app.route('/api/preview')
def preview_latest():
    latest = _latest_pdf()
    if latest:
        return send_file(os.path.join(_get_digests_dir(), latest))
    return jsonify({'error': 'No digest found'}), 404


@app.route('/api/history')
def get_history():
    d = _get_digests_dir()
    if os.path.exists(d) and not digests_history:
        for f in sorted(os.listdir(d)):
            if f.endswith('.pdf'):
                fp = os.path.join(d, f)
                digests_history.append({
                    'filename':     f,
                    'date':         datetime.fromtimestamp(os.path.getctime(fp)).strftime("%Y-%m-%d %H:%M:%S"),
                    'size':         f"{os.path.getsize(fp) / 1024:.1f} KB",
                    'download_url': f'/api/download/{f}',
                    'preview_url':  '/api/preview',
                })
    return jsonify({'history': digests_history})


@app.route('/api/status')
def get_status():
    d     = _get_digests_dir()
    total = len([f for f in os.listdir(d) if f.endswith('.pdf')]) if os.path.exists(d) else 0
    return jsonify({
        'status':         'running',
        'total_digests':  total,
        'last_generated': digests_history[-1]['date'] if digests_history else 'Never',
        'scheduler':      'loaded' if _scheduler_loaded else 'NOT loaded',
    })


# ── Entry point ──────────────────────────────────────────────────

if __name__ == '__main__':
    os.makedirs(_get_digests_dir(), exist_ok=True)

    def open_browser():
        webbrowser.open_new('http://localhost:5000')

    threading.Timer(1.5, open_browser).start()
    print("=" * 55)
    print("  UPSC Digest — Flask server starting")
    print("  URL: http://localhost:5000")
    print(f"  Root dir: {ROOT_DIR}")
    print("=" * 55)
    app.run(debug=False, port=5000)