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

# Ensure Python can find main.py, scraper.py, etc. (all in same folder)
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT_DIR)

# Change working directory to the project root so relative paths
# like "digests/" always resolve correctly regardless of where
# the user launches the script from.
os.chdir(ROOT_DIR)

# Flask: index.html lives in the same folder as web_app.py
app = Flask(__name__, static_folder=ROOT_DIR, template_folder=ROOT_DIR)
CORS(app)

# In-memory history of generated digests
digests_history = []

# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------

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

# ---------------------------------------------------------------
# Routes
# ---------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_digest():
    try:
        print("Starting digest generation...")

        # Import pipeline from root main.py
        from main import run_pipeline
        success = run_pipeline()

        if success:
            latest = _latest_pdf()
            if latest:
                pdf_path = os.path.join(_get_digests_dir(), latest)
                entry = {
                    'filename': latest,
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'size': f"{os.path.getsize(pdf_path) / 1024:.1f} KB",
                    'download_url': f'/api/download/{latest}',
                    'preview_url': '/api/preview'
                }
                digests_history.append(entry)

                return jsonify({
                    'success': True,
                    'message': 'Digest generated successfully!',
                    'pdf_url': f'/api/download/{latest}',
                    'preview_url': '/api/preview',
                    'history': digests_history[-5:]
                })

        return jsonify({'success': False, 'message': 'Pipeline ran but no PDF was created.'}), 500

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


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
    # Also scan digests folder so history survives restarts
    d = _get_digests_dir()
    if os.path.exists(d) and not digests_history:
        for f in sorted(os.listdir(d)):
            if f.endswith('.pdf'):
                fp = os.path.join(d, f)
                digests_history.append({
                    'filename': f,
                    'date': datetime.fromtimestamp(os.path.getctime(fp)).strftime("%Y-%m-%d %H:%M:%S"),
                    'size': f"{os.path.getsize(fp) / 1024:.1f} KB",
                    'download_url': f'/api/download/{f}',
                    'preview_url': '/api/preview'
                })
    return jsonify({'history': digests_history})


@app.route('/api/status')
def get_status():
    d = _get_digests_dir()
    total = len([f for f in os.listdir(d) if f.endswith('.pdf')]) if os.path.exists(d) else 0
    return jsonify({
        'status': 'running',
        'total_digests': total,
        'last_generated': digests_history[-1]['date'] if digests_history else 'Never'
    })


# ---------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------

if __name__ == '__main__':
    os.makedirs(_get_digests_dir(), exist_ok=True)

    def open_browser():
        webbrowser.open_new('http://localhost:5000')

    threading.Timer(1.5, open_browser).start()
    print("Server starting at http://localhost:5000")
    print("Make sure you are running this from c:\\dummybaba\\")
    app.run(debug=False, port=5000)