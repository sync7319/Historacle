"""
HistOracle one-click launcher.

Cross-platform (macOS / Linux / Windows). Run with:
    python3 run-this-to-open-dashboard.py

What it does:
  1. Creates a virtual environment in site/.venv (if missing)
  2. Installs dependencies from site/requirements.txt
  3. Creates site/.env from .env.example (if missing)
  4. Starts the FastAPI server
  5. Opens http://127.0.0.1:8000 in your default browser

The site is the main hub — landing page links to all character chatbots
and the embedded marketing dashboard.

Note: chatbot replies need an NVIDIA API key in site/.env. The site itself
(homepage, dashboard, character pages) loads fine without one.
"""

import os
import shutil
import subprocess
import sys
import threading
import time
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
VENV = SITE / ".venv"
PORT = int(os.environ.get("PORT", "8000"))
URL = f"http://127.0.0.1:{PORT}"


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def ensure_venv():
    if venv_python().exists():
        return
    print("→ Creating virtual environment in site/.venv ...")
    venv.create(VENV, with_pip=True)


def install_deps():
    py = venv_python()
    print("→ Installing dependencies (first run takes ~1 min) ...")
    subprocess.check_call([str(py), "-m", "pip", "install", "-q", "-U", "pip"])
    subprocess.check_call(
        [str(py), "-m", "pip", "install", "-q", "-r", str(SITE / "requirements.txt")]
    )


def ensure_env():
    env_file = SITE / ".env"
    example = SITE / ".env.example"
    if not env_file.exists() and example.exists():
        shutil.copy(example, env_file)
        print(f"→ Created {env_file}")
        print("  ⚠ Add your NVIDIA_API_KEY there if you want chatbots to work.")
        print("  The rest of the site (dashboard, navigation) works without it.")


def open_browser_when_ready():
    for _ in range(40):
        time.sleep(0.5)
        try:
            import urllib.request
            urllib.request.urlopen(URL, timeout=1)
            break
        except Exception:
            continue
    print(f"→ Opening {URL}")
    webbrowser.open(URL)


def run_server():
    py = venv_python()
    print(f"→ Starting server at {URL}  (Ctrl+C to stop)")
    threading.Thread(target=open_browser_when_ready, daemon=True).start()
    subprocess.check_call(
        [str(py), "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(SITE),
    )


def main():
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9+ required.")
    if not SITE.exists():
        sys.exit(f"site/ folder not found at {SITE}")
    ensure_venv()
    install_deps()
    ensure_env()
    try:
        run_server()
    except KeyboardInterrupt:
        print("\n→ Stopped.")


if __name__ == "__main__":
    main()
